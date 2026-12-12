"""Read-only access to the participant dataset.

Every *.sqlite table and the request/output CSVs are copied into one in-memory
SQLite DB, so the files under dataset/ are never written.
"""
from __future__ import annotations

import csv
import re
import sqlite3
from functools import lru_cache
from pathlib import Path

DATASET_DIR = Path(__file__).resolve().parents[2] / "dataset"
CSV_TABLES = {
    "sreq": "sample_marketing_requests.csv",
    "req": "marketing_requests.csv",
    "sout": "sample_output.csv",
}


def load_db(dataset_dir: Path = DATASET_DIR) -> sqlite3.Connection:
    """All dataset tables in one in-memory DB, rows returned as sqlite3.Row."""
    db = sqlite3.connect(":memory:", check_same_thread=False)
    for path in sorted(Path(dataset_dir).glob("*.sqlite")):
        src = sqlite3.connect(f"file:{path.as_posix()}?mode=ro", uri=True)
        for name, ddl in src.execute("select name, sql from sqlite_master where type='table'"):
            db.execute(ddl)
            rows = src.execute(f'select * from "{name}"').fetchall()
            if rows:
                marks = ",".join("?" * len(rows[0]))
                db.executemany(f'insert into "{name}" values ({marks})', rows)
        src.close()
    for name, fname in CSV_TABLES.items():
        with open(Path(dataset_dir) / fname, encoding="utf-8", newline="") as fh:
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
def brief_index(dataset_dir: Path = DATASET_DIR) -> dict[str, Path]:
    """campaign_id -> brief path, read from each brief's 'Campaign ID' line."""
    index: dict[str, Path] = {}
    for path in sorted((Path(dataset_dir) / "campaign_briefs").glob("*.md")):
        m = _CAMPAIGN_ID.search(path.read_text(encoding="utf-8"))
        if m:
            index[m.group(1)] = path
    return index
