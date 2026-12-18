"""Write output.csv for every scored request.

    python code/main.py                       # 500 scored requests -> <repo>/output.csv
    python code/main.py --requests dataset/sample_marketing_requests.csv --out runs/sample.csv
    python code/main.py --no-llm              # deterministic baseline, no model calls
    python code/main.py --no-vision           # skip describing uncached images

Per case: gather evidence; if find_ambiguities() is non-empty, the LLM adjudicator decides
the ambiguous records (validated, with fallback to defaults); otherwise default decisions.
The engine then computes every number. Output is UTF-8 with LF line endings and compact
single-line JSON cells.

Each run writes, under runs/<run_id>/:
  decisions.jsonl   one line per case: ambiguity kinds, decision source, flags, changes
  usage.jsonl       one line per model call (see agent/usage.py)
  usage_report.md   token and cost summary for the run
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import sys
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

CODE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(CODE_DIR))

from agent.adjudicate import adjudicate, diff_from_defaults, make_client  # noqa: E402
from agent.adjudicator import default_decisions, find_ambiguities  # noqa: E402
from agent.baseline import OUTPUT_COLUMNS, build_row  # noqa: E402
from agent.data import (  # noqa: E402
    DatasetNotFoundError, dataset_dir, set_dataset_dir, work_root,
)
from agent.engine import Case, gather_candidates, get_db  # noqa: E402
from agent.usage import render_markdown  # noqa: E402
from agent.validate_output import validate  # noqa: E402
from agent.vision import VisionClient, cached, image_paths, load_descriptions  # noqa: E402
from agent.writer import write_fields  # noqa: E402

# Cerebras prices, USD per 1M tokens (input, output), as given by the user.
DEFAULT_PRICES = ["cerebras/gpt-oss-120b=0.35,0.75", "cerebras/inkling-2-small=0.19,1.50"]


def read_requests(path: Path) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def parse_prices(values: list[str]) -> dict[str, tuple[float, float]]:
    prices = {}
    for p in values:
        name, _, vals = p.partition("=")
        pin, pout = (float(v) for v in vals.split(","))
        prices[name] = (pin, pout)
    return prices


def describe_missing_images(usage) -> None:
    """Describe images not yet in .cache/vision (one call each, then cached for good)."""
    todo = [p for p in image_paths() if not cached(p)]
    if not todo:
        return
    if not os.environ.get("VISION_MODEL"):
        print(f"vision: {len(todo)} images undescribed and VISION_MODEL unset; skipping")
        return
    vc = VisionClient(usage=usage)
    print(f"vision: describing {len(todo)} images with {vc.model}", flush=True)
    for p in todo:
        try:
            vc.describe(p)
        except Exception as exc:  # a missing description only weakens the creative checks
            print(f"  vision: {p}: {type(exc).__name__}: {str(exc)[:120]}")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--requests", type=Path, default=None,
                    help="request CSV (default: <dataset>/marketing_requests.csv)")
    ap.add_argument("--out", type=Path, default=None,
                    help="output CSV (default: output.csv beside dataset/)")
    ap.add_argument("--data-dir", type=Path, default=None,
                    help="dataset folder (default: $DATA_DIR, then dataset/ next to main.py, "
                         "then dataset/ next to code/)")
    ap.add_argument("--limit", type=int, default=None, help="only the first N requests")
    ap.add_argument("--no-llm", action="store_true", help="default decisions only, no model calls")
    ap.add_argument("--no-writer", action="store_true",
                    help="adjudicate with the model but keep the template text")
    ap.add_argument("--no-vision", action="store_true",
                    help="do not describe uncached images (use the cache as it is)")
    ap.add_argument("--price", action="append", default=None,
                    help="provider/model=IN,OUT in USD per 1M tokens (repeatable); "
                         f"default {DEFAULT_PRICES[0]}")
    args = ap.parse_args(argv)

    try:
        set_dataset_dir(args.data_dir)
    except DatasetNotFoundError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    root = work_root()
    args.requests = args.requests or dataset_dir() / "marketing_requests.csv"
    args.out = args.out or root / "output.csv"

    header_file = dataset_dir() / "output.csv"
    with open(header_file, encoding="utf-8", newline="") as fh:
        header = next(csv.reader(fh))
    if header != OUTPUT_COLUMNS:
        raise SystemExit(f"published header {header} differs from {OUTPUT_COLUMNS}")

    requests = read_requests(args.requests)[: args.limit]
    db = get_db()
    client = usage = None
    if not args.no_llm:
        client, usage, log = make_client()
        run_dir = usage.path.parent
        print(f"run {log.run_id}: model {client.s.model}, rpm {client.s.rpm}, "
              f"workers {client.s.workers}", flush=True)
    else:
        run_dir = root / "runs" / time.strftime("%Y%m%d-%H%M%S-nollm")
        run_dir.mkdir(parents=True, exist_ok=True)

    if client is not None and not args.no_vision:
        describe_missing_images(usage)
    media_notes = load_descriptions()  # cached image descriptions
    use_writer = client is not None and not args.no_writer

    def process(ev, amb) -> dict:
        """Model calls and engine for one case. Thread-safe: no database access here."""
        if amb and client is not None:
            dec = adjudicate(ev, amb, client)
        else:
            dec = default_decisions(ev)
        row, plan = build_row(ev, dec)
        writer_flags: list[str] = []
        written = False
        if use_writer:
            fields, writer_flags = write_fields(ev, plan, dec, client, row, media_notes)
            row.update(fields)
            written = bool(fields)
        trace = {
            "case_id": ev.case.case_id, "ambiguities": sorted({a.kind for a in amb}),
            "source": dec.source, "flags": dec.flags, "writer_flags": writer_flags,
            "changes": diff_from_defaults(ev, dec) if dec.source == "adjudicator" else [],
            "allocations": row["allocations_json"],
            "unallocated_budget_usd": row["unallocated_budget_usd"],
        }
        return {"row": row, "trace": trace, "written": written,
                "adjudicated": bool(amb and client is not None),
                "fallback": any(f.startswith("fallback") for f in dec.flags)}

    def safe_process(ev, amb) -> dict:
        try:
            return process(ev, amb)
        except Exception as exc:  # never lose a row: deterministic baseline instead
            dec = default_decisions(ev)
            row, _ = build_row(ev, dec)
            flag = f"error: {type(exc).__name__}: {str(exc)[:200]}; baseline row kept"
            return {"row": row, "written": False, "adjudicated": False, "fallback": True,
                    "trace": {"case_id": ev.case.case_id,
                              "ambiguities": sorted({a.kind for a in amb}),
                              "source": "default", "flags": [flag], "writer_flags": [],
                              "changes": [], "allocations": row["allocations_json"],
                              "unallocated_budget_usd": row["unallocated_budget_usd"]}}

    # Evidence is gathered on this thread (the SQLite connection is shared); model calls
    # run in a pool of WORKERS threads under the client's rate limiter.
    cases = []
    for req in requests:
        ev = gather_candidates(Case.from_row(req), db)
        cases.append((ev, find_ambiguities(ev)))
    t0 = time.time()
    workers = max(1, client.s.workers) if client is not None else 1
    results: list[dict | None] = [None] * len(cases)
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = {pool.submit(safe_process, ev, amb): i for i, (ev, amb) in enumerate(cases)}
        for done, fut in enumerate(as_completed(futures), 1):
            results[futures[fut]] = fut.result()
            if client is not None and done % 25 == 0:
                fb = sum(r["fallback"] for r in results if r)
                print(f"  {done}/{len(cases)} cases, {fb} fallbacks, "
                      f"{time.time() - t0:.0f}s", flush=True)
    rows = [r["row"] for r in results]
    adjudicated = sum(r["adjudicated"] for r in results)
    fallbacks = sum(r["fallback"] for r in results)
    written = sum(r["written"] for r in results)
    with open(run_dir / "decisions.jsonl", "w", encoding="utf-8", newline="\n") as trace:
        for r in results:
            trace.write(json.dumps(r["trace"], ensure_ascii=False) + "\n")

    if usage is not None:  # written whatever the validation result: the calls were made
        md = render_markdown(usage.records, len(requests),
                             parse_prices(args.price or DEFAULT_PRICES))
        (run_dir / "usage_report.md").write_text(md, encoding="utf-8", newline="\n")
        print(f"usage report: {run_dir / 'usage_report.md'}")

    # Enforced final validation: the rows go to a temporary file, which replaces the output
    # only if the validator finds no errors. A failing run keeps any previous output.csv,
    # saves its rows as <name>.invalid.csv for inspection and exits non-zero.
    args.out.parent.mkdir(parents=True, exist_ok=True)
    tmp = args.out.with_name(args.out.name + ".tmp")
    invalid = args.out.with_name(args.out.stem + ".invalid.csv")
    with open(tmp, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=header, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    rep = validate(tmp, db=db, requests=requests)
    print(f"decision trace: {run_dir / 'decisions.jsonl'}")
    if rep.errors:
        os.replace(tmp, invalid)
        kinds = Counter(m.split("]")[0][1:] for m in rep.errors)
        print(f"VALIDATION FAILED: {len(rep.errors)} error(s) in {len(rows)} rows "
              f"({', '.join(f'{k} {n}' for k, n in kinds.most_common())}).\n"
              f"{args.out} was NOT written; the rejected rows are in {invalid}.",
              file=sys.stderr)
        for m in rep.errors[:10]:
            print(f"  {m}", file=sys.stderr)
        return 1
    os.replace(tmp, args.out)
    if invalid.exists():
        invalid.unlink()  # stale rejects from an earlier failed run
    print(f"validation: PASS ({sum(rep.checks.values())} checks, "
          f"{len(rep.warnings)} warning(s))")
    print(f"wrote {len(rows)} rows to {args.out} in {time.time() - t0:.1f}s "
          f"({adjudicated} adjudicated, {fallbacks} fallbacks, {written} written by the model)")

    return 0


if __name__ == "__main__":
    sys.exit(main())
