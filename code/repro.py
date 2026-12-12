"""Check the engine against the sample worked plans (rules in DATA_NOTES.md).

For each sample request: gather evidence, compute the plan with the default rules,
and diff allocations, unallocated budget and every decision metric against
dataset/sample_output.csv.

    python repro.py            # one line per sample case, then the match count
"""
from __future__ import annotations

import json
import sys

from agent.data import load_db  # noqa: F401  (re-exported for ablate.py)
from agent.engine import Case, compute_plan, gather_candidates


def f(x):
    return float(x) if x not in ("", None) else None


def check_case(db, req, decisions=None) -> dict:
    """Compare one sample request against its worked plan."""
    so = db.execute("select * from sout where case_id=?", (req["case_id"],)).fetchone()
    exp = sorted((a["ad_variant_id"], a["scope"]["scope_id"], float(a["allocation_usd"]))
                 for a in json.loads(so["allocations_json"]))
    ev = gather_candidates(Case.from_row(req), db)
    plan = compute_plan(ev) if decisions is None else compute_plan(ev, decisions)
    got = sorted((a.ad_id, a.scope_id, a.allocation_usd) for a in plan.allocations)
    rem = plan.unallocated_budget_usd
    alloc_ok = got == exp and abs(rem - float(so["unallocated_budget_usd"])) < 0.01

    dm = {(m["ad_variant_id"], m["scope"]["scope_id"]): m
          for m in json.loads(so["decision_metrics_json"])}
    ours = {(m["ad_variant_id"], m["scope"]["scope_id"]): m for m in plan.decision_metrics_json()}
    diffs = []
    for key, m in dm.items():
        o = ours.get(key)
        if o is None:
            continue
        expv = (m["primary"].get("value"), m["primary"].get("status"), m["secondary"].get("value"),
                m["secondary"].get("status"), m["secondary"].get("meets_limit"))
        gotv = (o["primary"]["value"], o["primary"]["status"], o["secondary"]["value"],
                o["secondary"]["status"], o["secondary"]["meets_limit"])
        if expv != gotv:
            diffs.append((*key, expv, gotv))
    missing = sorted(set(dm) - set(ours))
    extra = sorted(set(ours) - set(dm))
    return dict(case_id=req["case_id"], objective=req["objective"], alloc_ok=alloc_ok,
                expected=(exp, so["unallocated_budget_usd"]), got=(got, rem),
                metric_diffs=diffs, missing=missing, extra=extra,
                ok=alloc_ok and not diffs and not missing and not extra)


def check_samples(db=None, decisions_for=None) -> list[dict]:
    """decisions_for: optional callable(evidence) -> decisions, else the default rules."""
    db = db or load_db()
    out = []
    for req in db.execute("select * from sreq").fetchall():
        dec = None
        if decisions_for is not None:
            dec = decisions_for(gather_candidates(Case.from_row(req), db))
        out.append(check_case(db, req, dec))
    return out


def main() -> int:
    results = check_samples()
    for r in results:
        print(r["case_id"], r["objective"], "OK" if r["ok"] else "DIFF")
        if not r["alloc_ok"]:
            print("   exp", r["expected"], "\n   got", r["got"])
        for d in r["metric_diffs"][:6]:
            print("   ", d)
        for k in ("missing", "extra"):
            if r[k]:
                print("  ", k, r[k])
    n = sum(r["ok"] for r in results)
    print(f"fully matched {n} / {len(results)}")
    return 0 if n == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
