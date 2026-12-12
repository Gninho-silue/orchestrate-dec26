"""Structured run log: one JSONL line per event under runs/<run_id>/events.jsonl.

Every LLM call, rule firing, tool call and fallback is an event, so any output row
can be traced back to why it was produced.
"""
from __future__ import annotations

import json
import sys
import threading
import time
import uuid
from pathlib import Path
from typing import Any

from .safety import redact_secrets


class RunLog:
    def __init__(self, root: str | Path = "runs", run_id: str | None = None, echo: bool = True):
        self.run_id = run_id or time.strftime("%Y%m%d-%H%M%S-") + uuid.uuid4().hex[:6]
        self.dir = Path(root) / self.run_id
        self.dir.mkdir(parents=True, exist_ok=True)
        self.path = self.dir / "events.jsonl"
        self.echo = echo
        self._lock = threading.Lock()

    def event(self, kind: str, **fields: Any) -> None:
        record = {"ts": round(time.time(), 3), "run": self.run_id, "kind": kind, **fields}
        line = redact_secrets(json.dumps(record, ensure_ascii=False, default=str))
        with self._lock, self.path.open("a", encoding="utf-8") as f:
            f.write(line + "\n")
        if self.echo and kind in {"row_done", "fallback", "llm_retry", "run_done", "rule"}:
            short = {k: v for k, v in fields.items() if k not in {"prompt", "raw"}}
            print(f"[{kind}] {json.dumps(short, default=str)[:300]}", file=sys.stderr)


class NullLog(RunLog):
    """For tests: records events in memory."""

    def __init__(self):
        self.run_id = "test"
        self.events: list[dict[str, Any]] = []
        self._lock = threading.Lock()

    def event(self, kind: str, **fields: Any) -> None:
        with self._lock:
            self.events.append({"kind": kind, **fields})
