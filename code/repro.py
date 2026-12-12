"""Deterministic reproducer of the sample worked plans (rules in DATA_NOTES.md).

Loads every dataset table read-only into one in-memory SQLite DB, recomputes
decision metrics and allocations for each sample request, and diffs them against
dataset/sample_output.csv.

    python repro.py            # prints one line per sample case, then the match count
"""
from __future__ import annotations

import csv
import json
import sqlite3
import sys
from pathlib import Path

DATASET_DIR = Path(__file__).resolve().parent.parent / "dataset"
CSV_TABLES = {
    "sreq": "sample_marketing_requests.csv",
    "req": "marketing_requests.csv",
    "sout": "sample_output.csv",
}


def load_db(dataset_dir: Path = DATASET_DIR) -> sqlite3.Connection:
    """All *.sqlite tables plus the request/output CSVs in one in-memory DB."""
    db = sqlite3.connect(":memory:")
    for path in sorted(dataset_dir.glob("*.sqlite")):
        src = sqlite3.connect(f"file:{path.as_posix()}?mode=ro", uri=True)
        for name, ddl in src.execute("select name, sql from sqlite_master where type='table'"):
            db.execute(ddl)
            rows = src.execute(f'select * from "{name}"').fetchall()
            if rows:
                db.executemany(f'insert into "{name}" values ({",".join("?" * len(rows[0]))})', rows)
        src.close()
    for name, fname in CSV_TABLES.items():
        with open(dataset_dir / fname, encoding="utf-8", newline="") as fh:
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


def f(x):
    return float(x) if x not in ("", None) else None


def metrics(db, req):
    cid, asof = req["case_id"], req["as_of"]
    rows = []
    for sc in db.execute("select * from case_scopes where case_id=?", (cid,)):
        for d in db.execute(
            """select d.*, a.ad_source, a.campaign_id from delivery_report d join ads a using(ad_id)
               where d.scope_id=? and d.delivery_date<=? and a.ad_source='campaign'""",
            (sc["scope_id"], asof),
        ):
            o = db.execute(
                """select * from outcome_reports where delivery_id=? and event=? and stage='outcome'
                   and reported_on<=? order by reported_on desc limit 1""",
                (d["delivery_id"], req["success_event"], asof),
            ).fetchone()
            s = db.execute(
                """select * from secondary_reports where delivery_id=? and reported_on<=?
                   order by reported_on desc limit 1""",
                (d["delivery_id"], asof),
            ).fetchone()
            out = o["count"] if o and o["settles_on"] is None else None
            pst = "confirmed" if out is not None else ("pending" if o else "unavailable")
            sp = d["spend_usd"]
            obj = req["objective"]
            if out is None:
                pv = None
            elif obj == "cost_per_outcome":
                pv = round(sp / out, 2) if out else None
            elif obj == "net_value":
                pv = round(out * f(req["outcome_value_usd"]) - sp
                           - out * (f(req["incentive_cost_usd"]) or 0), 2)
            else:
                pv = out
            if s and s["numerator"] is not None and s["denominator"]:
                sv = round(100 * s["numerator"] / s["denominator"], 2)
                sst = "confirmed"
            else:
                sv = None
                sst = "pending" if s and s["settles_on"] else "unavailable"
            lim = f(req["secondary_limit_pct"])
            op = req["secondary_operator"]
            ml = None if sv is None else (sv <= lim if op == "<=" else sv >= lim)
            rows.append(dict(scope=sc["scope_id"], eligible=sc["eligible"], cap=sc["max_spend_usd"],
                             ad=d["ad_id"], deliv=d["delivery_id"], spend=sp, out=out, pv=pv,
                             pst=pst, sv=sv, sst=sst, ml=ml))
    return rows


def adcap(db, scope, ad, asof):
    return db.execute(
        """select * from ad_limits where scope_id=? and ad_id=? and effective_on<=? and reported_on<=?
           order by effective_on desc, reported_on desc limit 1""",
        (scope, ad, asof, asof),
    ).fetchone()


def plan(db, req):
    rows = metrics(db, req)
    budget = f(req["budget_usd"])
    obj = req["objective"]
    cands = []
    for r in rows:
        if not r["eligible"] or r["pst"] != "confirmed" or r["ml"] is not True or r["pv"] is None:
            continue
        if obj == "cost_per_outcome":
            key = r["pv"]
        elif obj == "net_value":
            key = -(r["pv"] / r["spend"])
        else:
            key = -r["out"]
        cands.append((key, r))
    allocs, rem, scope_left = [], budget, {}
    for _key, r in sorted(cands, key=lambda t: t[0]):
        left = scope_left.setdefault(r["scope"], r["cap"] if r["cap"] is not None else float("inf"))
        cap = left
        al = adcap(db, r["scope"], r["ad"], req["as_of"])
        if al is not None and al["max_spend_usd"] is not None:
            cap = min(cap, al["max_spend_usd"])
        amt = min(cap, rem)
        if amt > 0:
            allocs.append((r["ad"], r["scope"], amt))
            rem -= amt
            scope_left[r["scope"]] -= amt
    return allocs, rem, rows


def check_case(db, req) -> dict:
    """Compare one sample request against its worked plan."""
    so = db.execute("select * from sout where case_id=?", (req["case_id"],)).fetchone()
    exp = sorted((a["ad_variant_id"], a["scope"]["scope_id"], float(a["allocation_usd"]))
                 for a in json.loads(so["allocations_json"]))
    allocs, rem, rows = plan(db, req)
    alloc_ok = sorted(allocs) == exp and abs(rem - float(so["unallocated_budget_usd"])) < 0.01
    dm = {(m["ad_variant_id"], m["scope"]["scope_id"]): m for m in json.loads(so["decision_metrics_json"])}
    diffs = []
    for r in rows:
        m = dm.get((r["ad"], r["scope"]))
        if not m:
            continue
        expv = (m["primary"].get("value"), m["primary"].get("status"), m["secondary"].get("value"),
                m["secondary"].get("status"), m["secondary"].get("meets_limit"))
        gotv = (r["pv"], r["pst"], r["sv"], r["sst"], r["ml"])
        if expv != gotv:
            diffs.append((r["ad"], r["scope"], expv, gotv))
    missing = sorted(set(dm) - {(r["ad"], r["scope"]) for r in rows})
    return dict(case_id=req["case_id"], objective=req["objective"], alloc_ok=alloc_ok,
                expected=(exp, so["unallocated_budget_usd"]), got=(sorted(allocs), rem),
                metric_diffs=diffs, missing=missing,
                ok=alloc_ok and not diffs and not missing)


def check_samples(db=None) -> list[dict]:
    db = db or load_db()
    return [check_case(db, req) for req in db.execute("select * from sreq").fetchall()]


def main() -> int:
    results = check_samples()
    for r in results:
        print(r["case_id"], r["objective"], "OK" if r["ok"] else "DIFF")
        if not r["alloc_ok"]:
            print("   exp", r["expected"], "\n   got", r["got"])
        for d in r["metric_diffs"][:6]:
            print("   ", d)
        if r["missing"]:
            print("   missing", r["missing"])
    n = sum(r["ok"] for r in results)
    print(f"fully matched {n} / {len(results)}")
    return 0 if n == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
