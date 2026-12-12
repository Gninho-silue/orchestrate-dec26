"""Stage and zip the submission: python code/package.py [--run RUN_ID]

Builds <repo>/submission-stage/ from scratch, then a fresh <repo>/code.zip from its contents
(an existing code.zip is moved aside to code.prev.zip first). Staged:
  - code/ (agent, evaluator, tools, prompts, tests, pyproject.toml, .env.example, README.md),
    without caches, .env or bytecode;
  - evaluation/evaluation.md and evaluation/usage_report.md (generated, kept out of git):
    packaging stops if either is missing or empty;
  - traces/<run>/: decisions.jsonl, events.jsonl, usage.jsonl, usage_report.md of the scored
    run (default: the newest run with one trace line per scored request), and
    traces/vision/<run>/usage.jsonl for the image-description runs.
Every staged text file is scanned for key-shaped strings (sk-, sk-ant-, Cerebras c-s-k-, gsk_, a long
value assigned to an *_API_KEY/TOKEN/PASSWORD name) and for the literal secret values of the
repo-root .env (compared, never printed); any hit stops packaging.
The dataset, output.csv, log.txt, .cache/ and the virtual environment are never staged.
"""
from __future__ import annotations

import argparse
import csv
import json
import shutil
import sys
import zipfile
from pathlib import Path

CODE_DIR = Path(__file__).resolve().parent
REPO_ROOT = CODE_DIR.parent
sys.path.insert(0, str(CODE_DIR))

import re  # noqa: E402

KEY_SHAPES = [
    re.compile(r"\b(?:sk-ant-|sk-|c[s]k-|gsk_)[A-Za-z0-9_\-]{16,}"),
    re.compile(r"(?i)\b\w*(?:api_?key|token|password|secret)\w*\s*[:=]\s*['\"]?"
               r"[A-Za-z0-9_\-]{20,}"),
]


def env_secrets() -> list[str]:
    """Values of secret-named variables in the repo-root .env (16+ chars)."""
    p = REPO_ROOT / ".env"
    if not p.exists():
        return []
    out = []
    for line in p.read_text(encoding="utf-8").splitlines():
        k, _, v = line.partition("=")
        v = v.strip().strip("'\"")
        if re.search(r"(?i)key|token|secret|password", k) and len(v) >= 16:
            out.append(v)
    return out

STAGE = REPO_ROOT / "submission-stage"
SKIP_DIRS = {"__pycache__", ".pytest_cache", ".ruff_cache", ".cache", ".venv", "runs"}
SKIP_FILES = {".env"}
TEXT_EXT = {".py", ".md", ".txt", ".toml", ".json", ".jsonl", ".csv", ".example", ".cfg",
            ".ini", ".yaml", ".yml"}


def scored_run(requests: Path) -> Path:
    with open(requests, encoding="utf-8", newline="") as fh:
        ids = {r["case_id"] for r in csv.DictReader(fh)}
    for p in sorted((REPO_ROOT / "runs").glob("*/decisions.jsonl"), reverse=True):
        with open(p, encoding="utf-8") as fh:
            if {json.loads(line)["case_id"] for line in fh if line.strip()} == ids:
                return p.parent
    raise SystemExit("no run with a trace for every scored request; run code/main.py first")


def copy_code(dst: Path) -> None:
    for src in CODE_DIR.rglob("*"):
        rel = src.relative_to(CODE_DIR)
        if any(part in SKIP_DIRS for part in rel.parts) or src.name in SKIP_FILES \
                or src.suffix == ".pyc":
            continue
        if src.is_file():
            out = dst / rel
            out.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, out)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--run", default=None, help="run id under runs/ (default: newest full run)")
    ap.add_argument("--requests", type=Path,
                    default=REPO_ROOT / "dataset" / "marketing_requests.csv")
    args = ap.parse_args(argv)

    for name in ("evaluation.md", "usage_report.md"):
        p = CODE_DIR / "evaluation" / name
        if not p.exists() or not p.read_text(encoding="utf-8").strip():
            raise SystemExit(f"{p} is missing or empty: run the evaluator / usage report first")
    run = REPO_ROOT / "runs" / args.run if args.run else scored_run(args.requests)

    if STAGE.exists():
        shutil.rmtree(STAGE)
    STAGE.mkdir()
    copy_code(STAGE)
    tdir = STAGE / "traces" / run.name
    tdir.mkdir(parents=True)
    for name in ("decisions.jsonl", "events.jsonl", "usage.jsonl", "usage_report.md"):
        if (run / name).exists():
            shutil.copy2(run / name, tdir / name)
    for v in sorted((REPO_ROOT / "runs").glob("*-vision/usage.jsonl")):
        out = STAGE / "traces" / "vision" / v.parent.name / "usage.jsonl"
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(v, out)

    files = sorted(p for p in STAGE.rglob("*") if p.is_file())
    leaks, secrets = [], env_secrets()
    for p in files:
        if p.suffix in TEXT_EXT or p.name.startswith(".env"):
            text = p.read_text(encoding="utf-8", errors="replace")
            if any(k.search(text) for k in KEY_SHAPES) or any(s in text for s in secrets):
                leaks.append(p.relative_to(STAGE).as_posix())
    if leaks:
        raise SystemExit(f"secret-like text found, not packaging: {leaks}")
    if not (STAGE / "README.md").exists():
        print("warning: README.md is missing from code/ (setup, run command, costs)")

    zpath = REPO_ROOT / "code.zip"
    if zpath.exists():
        zpath.replace(REPO_ROOT / "code.prev.zip")
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for p in files:
            z.write(p, p.relative_to(STAGE).as_posix())
    with zipfile.ZipFile(zpath) as z:
        names = z.namelist()
    must = ["evaluation/evaluation.md", "evaluation/usage_report.md", "main.py",
            "pyproject.toml", f"traces/{run.name}/decisions.jsonl"]
    missing = [m for m in must if m not in names]
    if missing:
        raise SystemExit(f"code.zip is missing {missing}")
    print(f"staged {len(files)} files from code/ and run {run.name}; wrote {zpath} "
          f"({zpath.stat().st_size // 1024} KiB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
