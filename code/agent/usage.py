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

from .config import work_root


class UsageLedger:
    def __init__(self, run_id: str, root: Path | None = None):
        self.run_id = run_id
        root = root if root is not None else work_root() / "runs"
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


def render_markdown(records: list[dict[str, Any]], n_requests: int,
                    prices: dict[str, tuple[float, float]] | None = None,
                    title: str = "Token usage and cost") -> str:
    """Usage report: per-model breakdown and overall totals, per-request averages.

    prices: "provider/model" -> (USD per 1M input tokens, USD per 1M output tokens).
    Without a price the cost rows say so instead of guessing.
    """
    prices = prices or {}
    per = summarize(records)
    runs = sorted({r.get("run_id") for r in records})
    lines = [f"# {title}", "",
             f"Run(s): {', '.join(runs)}. Requests in the run: {n_requests}.",
             "Tokens are provider-reported counts for calls that reached the API; cached replays",
             "cost nothing and are listed separately with the tokens of the call they replay.", "",
             "| Provider / model | API calls | Cached replays | Errors | Input tokens | "
             "Output tokens | Total tokens | Est. cost (USD) |",
             "|---|---:|---:|---:|---:|---:|---:|---:|"]
    tot = {"api_calls": 0, "cached_calls": 0, "errors": 0, "input_tokens": 0, "output_tokens": 0}
    total_cost: float | None = 0.0
    for name, m in sorted(per.items()):
        cost = None
        if name in prices:
            pin, pout = prices[name]
            cost = m["input_tokens"] / 1e6 * pin + m["output_tokens"] / 1e6 * pout
        total_cost = None if cost is None or total_cost is None else total_cost + cost
        for k in tot:
            tot[k] += m[k]
        lines.append(f"| {name} | {m['api_calls']} | {m['cached_calls']} | {m['errors']} | "
                     f"{m['input_tokens']:,} | {m['output_tokens']:,} | "
                     f"{m['input_tokens'] + m['output_tokens']:,} | "
                     f"{'not priced' if cost is None else f'{cost:.4f}'} |")
    total_tokens = tot["input_tokens"] + tot["output_tokens"]
    lines.append(f"| **All models** | {tot['api_calls']} | {tot['cached_calls']} | "
                 f"{tot['errors']} | "
                 f"{tot['input_tokens']:,} | {tot['output_tokens']:,} | {total_tokens:,} | "
                 f"{'not priced' if total_cost is None else f'{total_cost:.4f}'} |")
    n = max(n_requests, 1)
    lines += ["", f"- Total tokens: {total_tokens:,}",
              f"- Average tokens per request: {total_tokens / n:,.1f} "
              f"({tot['input_tokens'] / n:,.1f} input, {tot['output_tokens'] / n:,.1f} output)",
              f"- Estimated total cost: "
              f"{'not priced' if total_cost is None else f'${total_cost:.4f}'}",
              f"- Estimated cost per request: "
              f"{'not priced' if total_cost is None else f'${total_cost / n:.6f}'}"]
    rin = sum(m["input_tokens"] + m["replayed_input_tokens"] for m in per.values())
    rout = sum(m["output_tokens"] + m["replayed_output_tokens"] for m in per.values())
    full_cost: float | None = 0.0
    for name, m in per.items():
        if name not in prices:
            full_cost = None
            break
        pin, pout = prices[name]
        full_cost += ((m["input_tokens"] + m["replayed_input_tokens"]) / 1e6 * pin
                      + (m["output_tokens"] + m["replayed_output_tokens"]) / 1e6 * pout)
    if tot["cached_calls"]:
        lines += ["", f"Tokens to produce this output, counting the original calls behind "
                      f"{tot['cached_calls']} cached replays: {rin + rout:,} "
                      f"({rin:,} input, {rout:,} output), "
                      f"{(rin + rout) / n:,.1f} per request; estimated cost "
                      f"{'not priced' if full_cost is None else f'${full_cost:.4f}'}."]
    if prices:
        lines += ["", "Prices used (USD per 1M tokens, input / output): "
                  + "; ".join(f"{k} {a} / {b}" for k, (a, b) in prices.items())]
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    import argparse

    ap = argparse.ArgumentParser(description="Summarize a usage ledger.")
    ap.add_argument("ledger", type=Path, help="runs/<run_id>/usage.jsonl")
    ap.add_argument("--requests", type=int, required=True, help="number of requests in the run")
    ap.add_argument("--price", action="append", default=[],
                    help="provider/model=IN,OUT in USD per 1M tokens (repeatable)")
    ap.add_argument("--out", type=Path, help="write markdown here instead of stdout")
    args = ap.parse_args(argv)
    prices = {}
    for p in args.price:
        name, _, vals = p.partition("=")
        pin, pout = (float(v) for v in vals.split(","))
        prices[name] = (pin, pout)
    md = render_markdown(load_records(args.ledger), args.requests, prices)
    if args.out:
        args.out.write_text(md, encoding="utf-8", newline="\n")
    else:
        print(md)
    return 0


if __name__ == "__main__":
    import sys

    sys.exit(main())
