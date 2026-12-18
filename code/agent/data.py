"""Read-only access to the participant dataset.

Every *.sqlite table and the request/output CSVs are copied into one in-memory
SQLite DB, so the files under dataset/ are never written.
"""
from __future__ import annotations

import csv
import os
import re
import sqlite3
from functools import lru_cache
from pathlib import Path

# The folder holding main.py: <repo>/code in the repository, or the folder code.zip was
# unpacked into.
CODE_DIR = Path(__file__).resolve().parents[1]
MARKER = "marketing_requests.csv"   # a folder is the dataset if it holds this file


class DatasetNotFoundError(FileNotFoundError):
    """No dataset/ folder was found; the message lists every place that was tried."""


_selected: Path | None = None


def _looks_like_dataset(p: Path) -> bool:
    return (p / MARKER).is_file()


def find_dataset_dir(explicit: str | Path | None = None) -> Path:
    """Locate the dataset folder.

    Order: an explicit path (--data-dir), then the DATA_DIR environment variable, then
    dataset/ in the script folder (code.zip unpacked as-is), then dataset/ in its parent
    (the repository). An explicit path or DATA_DIR that is not a dataset is an error, not
    a reason to look elsewhere.
    """
    for label, given in (("--data-dir", explicit), ("DATA_DIR", os.environ.get("DATA_DIR"))):
        if given:
            p = Path(given).expanduser().resolve()
            if _looks_like_dataset(p):
                return p
            raise DatasetNotFoundError(
                f"{label} points to {p}, which has no {MARKER}. Pass the folder that holds "
                f"the challenge dataset (marketing_requests.csv, the *.sqlite files, ...).")
    tried = [CODE_DIR / "dataset", CODE_DIR.parent / "dataset"]
    for p in tried:
        if _looks_like_dataset(p):
            return p.resolve()
    looked = "\n".join(f"  - {p}" for p in tried)
    raise DatasetNotFoundError(
        f"dataset/ not found. Looked for {MARKER} in:\n{looked}\n"
        f"Put dataset/ next to main.py (unpacked code.zip) or next to code/ (repository), "
        f"or pass --data-dir PATH, or set DATA_DIR.")


def set_dataset_dir(explicit: str | Path | None = None) -> Path:
    """Resolve the dataset folder once for this process (call early, e.g. from main)."""
    global _selected
    _selected = find_dataset_dir(explicit)
    return _selected


def dataset_dir() -> Path:
    """The dataset folder in use; resolved on first use if main did not set it."""
    return _selected if _selected is not None else set_dataset_dir()


def work_root_for(ds: Path) -> Path:
    """Where output.csv, runs/, .cache/ and .env live for a given dataset folder.

    dataset/ beside main.py (unpacked zip) -> the script folder; otherwise the repository
    root, the parent of code/, as before.
    """
    if Path(ds).resolve() == (CODE_DIR / "dataset").resolve():
        return CODE_DIR
    return CODE_DIR.parent


def work_root() -> Path:
    return work_root_for(dataset_dir())


def __getattr__(name: str):
    # Backwards compatibility: DATASET_DIR is resolved lazily, never at import time.
    if name == "DATASET_DIR":
        return dataset_dir()
    raise AttributeError(name)
CSV_TABLES = {
    "sreq": "sample_marketing_requests.csv",
    "req": "marketing_requests.csv",
    "sout": "sample_output.csv",
}


def load_db(folder: Path | None = None) -> sqlite3.Connection:
    """All dataset tables in one in-memory DB, rows returned as sqlite3.Row."""
    folder = Path(folder) if folder else dataset_dir()
    db = sqlite3.connect(":memory:", check_same_thread=False)
    for path in sorted(folder.glob("*.sqlite")):
        src = sqlite3.connect(f"file:{path.as_posix()}?mode=ro", uri=True)
        for name, ddl in src.execute("select name, sql from sqlite_master where type='table'"):
            db.execute(ddl)
            rows = src.execute(f'select * from "{name}"').fetchall()
            if rows:
                marks = ",".join("?" * len(rows[0]))
                db.executemany(f'insert into "{name}" values ({marks})', rows)
        src.close()
    for name, fname in CSV_TABLES.items():
        with open(folder / fname, encoding="utf-8", newline="") as fh:
            rows = list(csv.DictReader(fh))
        cols = list(rows[0].keys())
        db.execute(f'create table {name} ({",".join(chr(34) + c + chr(34) for c in cols)})')
        db.executemany(
            f'insert into {name} values ({",".join("?" * len(cols))})',
            [tuple(r[c] for c in cols) for r in rows],
        )
    db.commit()
    db.row_factory = sqlite3.Row
    return db


_CAMPAIGN_ID = re.compile(r"\*\*Campaign ID\*\*\s*`(campaign_\d+)`")


@lru_cache(maxsize=1)
def brief_index(folder: Path | None = None) -> dict[str, Path]:
    """campaign_id -> brief path, read from each brief's 'Campaign ID' line."""
    folder = Path(folder) if folder else dataset_dir()
    index: dict[str, Path] = {}
    for path in sorted((folder / "campaign_briefs").glob("*.md")):
        m = _CAMPAIGN_ID.search(path.read_text(encoding="utf-8"))
        if m:
            index[m.group(1)] = path
    return index
