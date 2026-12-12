"""Write output.csv for every scored request.

    python code/main.py                       # 500 scored requests -> <repo>/output.csv
    python code/main.py --requests dataset/sample_marketing_requests.csv --out runs/sample.csv

Current mode is the no-LLM safety-net baseline: default decisions (DATA_NOTES.md
rules) and factual text built from engine data. Output is UTF-8 with LF line
endings and compact single-line JSON cells.
"""
from __future__ import annotations

import argparse
import csv
import sys
import time
from pathlib import Path

CODE_DIR = Path(__file__).resolve().parent
REPO_ROOT = CODE_DIR.parent
sys.path.insert(0, str(CODE_DIR))

from agent.baseline import OUTPUT_COLUMNS, build_row  # noqa: E402
from agent.engine import Case, gather_candidates, get_db  # noqa: E402


def read_requests(path: Path) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--requests", type=Path,
                    default=REPO_ROOT / "dataset" / "marketing_requests.csv")
    ap.add_argument("--out", type=Path, default=REPO_ROOT / "output.csv")
    ap.add_argument("--limit", type=int, default=None, help="only the first N requests")
    args = ap.parse_args(argv)

    header_file = REPO_ROOT / "dataset" / "output.csv"
    with open(header_file, encoding="utf-8", newline="") as fh:
        header = next(csv.reader(fh))
    if header != OUTPUT_COLUMNS:
        raise SystemExit(f"published header {header} differs from {OUTPUT_COLUMNS}")

    requests = read_requests(args.requests)[: args.limit]
    db = get_db()
    t0 = time.time()
    rows = []
    for req in requests:
        ev = gather_candidates(Case.from_row(req), db)
        row, _plan = build_row(ev)
        rows.append(row)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    with open(args.out, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=header, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {len(rows)} rows to {args.out} in {time.time() - t0:.1f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
