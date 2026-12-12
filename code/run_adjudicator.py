"""Run the LLM adjudicator on sample or scored cases and report for review.

    python code/run_adjudicator.py --samples          # all 37; must stay 37/37
    python code/run_adjudicator.py --scored 10        # 10 ambiguous scored cases, kinds mixed

Only cases with ambiguities call the model. For each case this prints the ambiguity
kinds, the decisions that differ from the default rules (with reasons), any flags,
and the allocation change. It ends with tokens per API call (avg, max).
"""
from __future__ import annotations

import argparse
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from agent.adjudicate import adjudicate, diff_from_defaults, make_client  # noqa: E402
from agent.adjudicator import find_ambiguities  # noqa: E402
from agent.engine import Case, compute_plan, gather_candidates, get_db  # noqa: E402
from repro import check_case  # noqa: E402

KIND_ORDER = ["test_terms", "ad_limit_choice", "revised_outcome", "outcome_label",
              "secondary_metric_mismatch", "missing_unit_value", "pooled_deliveries"]


def pick_scored(db, n: int) -> list:
    """First cases in id order, taking kinds round-robin so every kind is represented."""
    rows = db.execute("select * from req").fetchall()
    by_kind: dict[str, list] = {k: [] for k in KIND_ORDER}
    for r in rows:
        kinds = {a.kind for a in find_ambiguities(gather_candidates(Case.from_row(r), db))}
        for k in kinds:
            by_kind[k].append(r)
    picked, seen = [], set()
    while len(picked) < n and any(by_kind.values()):
        for k in KIND_ORDER:
            while by_kind[k] and by_kind[k][0]["case_id"] in seen:
                by_kind[k].pop(0)
            if by_kind[k] and len(picked) < n:
                r = by_kind[k].pop(0)
                seen.add(r["case_id"])
                picked.append(r)
    return picked


def _alloc(plan) -> str:
    return ", ".join(f"{a.ad_id}/{a.scope_id} ${a.allocation_usd:g}" for a in plan.allocations) \
        or "nothing"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--samples", action="store_true")
    g.add_argument("--scored", type=int)
    args = ap.parse_args(argv)

    db = get_db()
    client, usage, log = make_client()
    rows = (db.execute("select * from sreq").fetchall() if args.samples
            else pick_scored(db, args.scored))
    print(f"run {log.run_id}: {len(rows)} cases, model {client.s.model}, rpm {client.s.rpm}")

    matched = called = fallbacks = 0
    for req in rows:
        ev = gather_candidates(Case.from_row(req), db)
        amb = find_ambiguities(ev)
        if not amb:
            if args.samples:
                matched += check_case(db, req)["ok"]
            continue
        called += 1
        n_before = len(usage.records)
        dec = adjudicate(ev, amb, client)
        calls = [r for r in usage.records[n_before:] if not r.get("error")]
        toks = ", ".join(f"{r.get('input_tokens', r.get('replayed_input_tokens'))}/"
                         f"{r.get('output_tokens', r.get('replayed_output_tokens'))}"
                         f"{' cached' if r.get('cached') else ''}" for r in calls)
        kinds = sorted({a.kind for a in amb})
        fallbacks += any(f.startswith("fallback") for f in dec.flags)
        print(f"\n== {ev.case.case_id} ({ev.case.objective}) kinds={kinds} source={dec.source} "
              f"tokens in/out per call: {toks or '-'}")
        for line in diff_from_defaults(ev, dec):
            print(f"   DIFF {line}")
        for f in dec.flags:
            print(f"   FLAG {f}")
        default_plan, plan = compute_plan(ev), compute_plan(ev, dec)
        if _alloc(default_plan) != _alloc(plan) or \
                default_plan.unallocated_budget_usd != plan.unallocated_budget_usd:
            print(f"   ALLOC default: {_alloc(default_plan)} (unalloc "
                  f"${default_plan.unallocated_budget_usd:g})")
            print(f"   ALLOC adjud.:  {_alloc(plan)} (unalloc ${plan.unallocated_budget_usd:g})")
        if plan.test:
            t = plan.test
            ready = (f", ready {t.result_ready_on} vs {t.result_needed_by}"
                     if t.result_ready_on else "")
            print(f"   TEST cost ${t.estimated_cost_usd:g} vs ${t.available_for_test_usd:g} left "
                  f"-> fits_budget={t.fits_budget}{ready}")
        if args.samples:
            res = check_case(db, req, dec)
            matched += res["ok"]
            print(f"   SAMPLE {'OK' if res['ok'] else 'DIFF'}"
                  f"{'' if res['ok'] else ' ' + str(res['expected']) + ' vs ' + str(res['got'])}")

    api = [r for r in usage.records if not r.get("cached") and not r.get("error")]
    errors = [r for r in usage.records if r.get("error")]
    print(f"\ncases adjudicated: {called}; fallbacks: {fallbacks}; API calls: {len(api)}; "
          f"cached replays: {sum(1 for r in usage.records if r.get('cached'))}; "
          f"errors/retries: {len(errors)}")
    if api:
        ins = [r["input_tokens"] for r in api]
        outs = [r["output_tokens"] for r in api]
        print(f"tokens per API call: input avg {statistics.mean(ins):.0f} max {max(ins)}; "
              f"output avg {statistics.mean(outs):.0f} max {max(outs)}; "
              f"total {sum(ins)} in / {sum(outs)} out")
    if args.samples:
        print(f"samples matched: {matched} / {len(rows)}")
    print(f"usage ledger: {usage.path}")
    return 0 if (not args.samples or matched == len(rows)) else 1


if __name__ == "__main__":
    sys.exit(main())
