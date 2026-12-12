"""Usage ledger: one JSONL record per model call, for evaluation/usage_report.md.

Each record has the run id, provider, model, tag (usually the case id), input and
output tokens, whether the response was replayed from cache, attempt and latency.
A cached replay costs nothing, but it keeps the original call's token counts
(`replayed_*`) so a fully cached rerun can still report what the plan cost to make.

Records go to runs/<run_id>/usage.jsonl and are also appended to runs/usage_all.jsonl.
"""
from __future__ import annotations

import json
import threading
import time
from collections import defaultdict
from pathlib import Path
from typing import Any

from .config import REPO_ROOT

RUNS_DIR = REPO_ROOT / "runs"


class UsageLedger:
    def __init__(self, run_id: str, root: Path = RUNS_DIR):
        self.run_id = run_id
        self.path = Path(root) / run_id / "usage.jsonl"
        self.all_path = Path(root) / "usage_all.jsonl"
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        self.records: list[dict[str, Any]] = []

    def record(self, **fields: Any) -> dict[str, Any]:
        rec = {"ts": round(time.time(), 3), "run_id": self.run_id, **fields}
        line = json.dumps(rec, ensure_ascii=False)
        with self._lock:
            self.records.append(rec)
            for p in (self.path, self.all_path):
                with p.open("a", encoding="utf-8", newline="\n") as fh:
                    fh.write(line + "\n")
        return rec


def load_records(path: Path) -> list[dict[str, Any]]:
    with open(path, encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def summarize(records: list[dict[str, Any]]) -> dict[str, Any]:
    """Per-model totals: calls, cached calls, errors, input/output tokens."""
    per: dict[tuple[str, str], dict[str, Any]] = defaultdict(lambda: {
        "calls": 0, "api_calls": 0, "cached_calls": 0, "errors": 0,
        "input_tokens": 0, "output_tokens": 0,
        "replayed_input_tokens": 0, "replayed_output_tokens": 0, "tags": set()})
    for r in records:
        m = per[(r.get("provider", "?"), r.get("model", "?"))]
        m["calls"] += 1
        m["tags"].add(r.get("tag"))
        if r.get("error"):
            m["errors"] += 1
        elif r.get("cached"):
            m["cached_calls"] += 1
            m["replayed_input_tokens"] += r.get("replayed_input_tokens", 0)
            m["replayed_output_tokens"] += r.get("replayed_output_tokens", 0)
        else:
            m["api_calls"] += 1
            m["input_tokens"] += r.get("input_tokens", 0)
            m["output_tokens"] += r.get("output_tokens", 0)
    out = {}
    for (provider, model), m in per.items():
        m["tags"] = len(m["tags"] - {None, ""})
        out[f"{provider}/{model}"] = m
    return out
