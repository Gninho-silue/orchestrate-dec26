"""Check an output CSV against the published contract and the case constraints.

    python -m agent.validate_output ../output.csv
    python -m agent.validate_output ../dataset/sample_output.csv \
        --requests ../dataset/sample_marketing_requests.csv

Errors (exit code 1) break the contract or a client constraint: header, row and
case_id coverage, JSON shapes, eligibility, scope caps, ad caps, budget,
unallocated arithmetic, funded pairs without a passing metric, and evidence cited
from after the cutoff. Warnings are worth a look but can be legitimate.

The ad-cap check applies the default limit rule (latest row reported and in effect
by as_of). A plan that relies on an adjudicated limit choice will need that choice
passed in later.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path

from .data import DatasetNotFoundError, dataset_dir, load_db, set_dataset_dir
from .engine import Case, gather_candidates, select_ad_limit

JSON_COLUMNS = ["allocations_json", "decision_metrics_json", "creative_recommendations_json",
                "comparisons_json", "evidence_refs_json"]
STATUSES = {"confirmed", "pending", "unavailable", "partial_window", "projected"}
EPS = 0.01


@dataclass
class Report:
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    checks: Counter = field(default_factory=Counter)

    def check(self, name: str, ok: bool, msg: str, warn: bool = False) -> bool:
        self.checks[name] += 1
        if not ok:
            (self.warnings if warn else self.errors).append(f"[{name}] {msg}")
        return ok


def _is_num(x) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def _str_list(x) -> bool:
    return isinstance(x, list) and all(isinstance(i, str) for i in x)


def validate(path: Path, requests_path: Path | None = None, db=None,
             requests: list[dict] | None = None) -> Report:
    """Check a CSV against the contract and the requests it answers.

    `requests` (rows as dicts) overrides `requests_path`, e.g. for a --limit run.
    """
    rep = Report()
    db = db or load_db()
    raw = path.read_bytes()
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as e:
        rep.check("encoding", False, f"not UTF-8: {e}")
        return rep
    rep.check("encoding", True, "")
    rep.check("line_endings", b"\r\n" not in raw, "file uses CRLF line endings, expected LF",
              warn=True)

    with open(dataset_dir() / "output.csv", encoding="utf-8", newline="") as fh:
        header = next(csv.reader(fh))
    reader = csv.DictReader(text.splitlines(keepends=True))
    rep.check("header", reader.fieldnames == header,
              f"header {reader.fieldnames} != published {header}")
    rows = list(reader)

    if requests is None:
        with open(requests_path or dataset_dir() / "marketing_requests.csv",
                  encoding="utf-8", newline="") as fh:
            requests = list(csv.DictReader(fh))
    requests = {r["case_id"]: r for r in requests}
    ids = [r.get("case_id") for r in rows]
    dup = [k for k, v in Counter(ids).items() if v > 1]
    rep.check("row_count", len(rows) == len(requests),
              f"{len(rows)} rows for {len(requests)} requests")
    rep.check("case_ids_unique", not dup, f"duplicate case_ids {dup[:10]}")
    rep.check("case_ids_covered", set(requests) <= set(ids),
              f"missing case_ids {sorted(set(requests) - set(ids))[:10]}")
    rep.check("case_ids_known", set(ids) <= set(requests),
              f"unknown case_ids {sorted(set(ids) - set(requests))[:10]}")

    for row in rows:
        cid = row.get("case_id")
        if cid in requests:
            _validate_row(rep, db, row, Case.from_row(requests[cid]))
    return rep


def _validate_row(rep: Report, db, row: dict, case: Case) -> None:
    cid = case.case_id
    cells = {}
    for col in JSON_COLUMNS:
        try:
            val = json.loads(row.get(col) or "")
        except json.JSONDecodeError as e:
            rep.check("json_parses", False, f"{cid} {col}: {e}")
            continue
        ok = isinstance(val, list) and all(isinstance(x, dict) for x in val)
        if rep.check("json_array_of_objects", ok, f"{cid} {col} is not an array of objects"):
            cells[col] = val
    rep.check("rationale_present", bool((row.get("rationale") or "").strip()),
              f"{cid} rationale is empty", warn=True)
    try:
        unallocated = float(row.get("unallocated_budget_usd"))
    except (TypeError, ValueError):
        rep.check("unallocated_numeric", False, f"{cid} unallocated_budget_usd not a number")
        unallocated = None

    ev = gather_candidates(case, db)
    scopes = {s.scope_id: s for s in ev.scopes if s.case_id == cid}
    in_window = {(d.scope_id, d.ad_id) for d in ev.deliveries if d.in_window}

    # ---------------------------------------------------------------- allocations
    allocs = cells.get("allocations_json", [])
    pair_total: dict[tuple[str, str], float] = defaultdict(float)
    scope_total: dict[str, float] = defaultdict(float)
    total = 0.0
    for a in allocs:
        ad, sid, amt = a.get("ad_variant_id"), (a.get("scope") or {}).get("scope_id"), \
            a.get("allocation_usd")
        if not rep.check("allocation_shape", isinstance(ad, str) and isinstance(sid, str)
                         and _is_num(amt), f"{cid} malformed allocation {a}"):
            continue
        rep.check("allocation_positive", amt > 0, f"{cid} {ad}/{sid} allocation {amt} <= 0",
                  warn=amt == 0)
        rep.check("allocation_scope_in_case", sid in scopes,
                  f"{cid} {sid} is not a scope of the case")
        if sid in scopes:
            rep.check("allocation_eligible", bool(scopes[sid].eligible),
                      f"{cid} {ad} funded in ineligible {sid}")
        ad_row = ev.ads.get(ad)
        rep.check("allocation_campaign_ad",
                  ad_row is not None and ad_row.ad_source == "campaign"
                  and ad_row.campaign_id == case.campaign_id,
                  f"{cid} {ad} is not a campaign ad of {case.campaign_id}")
        rep.check("allocation_has_delivery", (sid, ad) in in_window,
                  f"{cid} {ad}/{sid} has no delivery by as_of", warn=True)
        pair_total[(sid, ad)] += amt
        scope_total[sid] += amt
        total += amt

    for sid, amt in scope_total.items():
        cap = scopes[sid].max_spend_usd if sid in scopes else None
        if cap is not None:
            rep.check("scope_cap", amt <= cap + EPS, f"{cid} {sid} funded ${amt} over cap ${cap}")
    for (sid, ad), amt in pair_total.items():
        if sid not in scopes:
            continue
        lim = select_ad_limit(ev, sid, ad)
        if lim is not None and lim.max_spend_usd is not None:
            rep.check("ad_cap", amt <= lim.max_spend_usd + EPS,
                      f"{cid} {ad}/{sid} funded ${amt} over {lim.limit_id} ${lim.max_spend_usd}")
    rep.check("budget", total <= case.budget_usd + EPS,
              f"{cid} allocations ${total} exceed budget ${case.budget_usd}")
    if unallocated is not None:
        rep.check("unallocated_arithmetic", abs(case.budget_usd - total - unallocated) <= EPS,
                  f"{cid} unallocated {unallocated} != budget {case.budget_usd} - {total}")

    # ---------------------------------------------------------------- decision metrics
    dm_by_pair = {}
    for m in cells.get("decision_metrics_json", []):
        ad, sid = m.get("ad_variant_id"), (m.get("scope") or {}).get("scope_id")
        p, s = m.get("primary"), m.get("secondary")
        shape = (isinstance(ad, str) and isinstance(sid, str) and isinstance(p, dict)
                 and isinstance(s, dict)
                 and all(k in p for k in ("name", "value", "unit", "status"))
                 and all(k in s for k in ("name", "value", "unit", "status", "operator", "limit",
                                          "meets_limit")))
        if not rep.check("metric_shape", shape, f"{cid} malformed decision metric {str(m)[:120]}"):
            continue
        dm_by_pair[(sid, ad)] = m
        for part, v in (("primary", p), ("secondary", s)):
            rep.check("metric_status", v["status"] in STATUSES,
                      f"{cid} {ad}/{sid} {part} status {v['status']!r}")
            rep.check("metric_value_type", v["value"] is None or _is_num(v["value"]),
                      f"{cid} {ad}/{sid} {part} value {v['value']!r}")
            rep.check("metric_null_when_unsettled",
                      not (v["status"] in ("pending", "unavailable") and v["value"] is not None),
                      f"{cid} {ad}/{sid} {part} is {v['status']} but has value {v['value']}",
                      warn=True)
        if _is_num(s["value"]) and _is_num(s["limit"]) and s["operator"] in ("<=", ">="):
            expect = s["value"] <= s["limit"] if s["operator"] == "<=" else s["value"] >= s["limit"]
            rep.check("meets_limit_consistent", s["meets_limit"] is expect,
                      f"{cid} {ad}/{sid} meets_limit {s['meets_limit']} but "
                      f"{s['value']} {s['operator']} {s['limit']} is {expect}")
        elif s["value"] is None:
            rep.check("meets_limit_consistent", s["meets_limit"] is None,
                      f"{cid} {ad}/{sid} meets_limit {s['meets_limit']} without a value")
    for (sid, ad) in pair_total:
        m = dm_by_pair.get((sid, ad))
        ok = (m is not None and m["primary"]["status"] == "confirmed"
              and m["secondary"]["meets_limit"] is True)
        rep.check("funded_pair_passes", ok,
                  f"{cid} {ad}/{sid} is funded without a confirmed primary and passing secondary")

    # ---------------------------------------------------------------- creative, comparisons
    for c in cells.get("creative_recommendations_json", []):
        rep.check("creative_shape", isinstance(c.get("element"), str)
                  and isinstance(c.get("proposed_change"), str)
                  and (c.get("ad_variant_id") is None or c.get("ad_variant_id") in ev.ads),
                  f"{cid} malformed creative recommendation {str(c)[:120]}")
    comp_ids = {a.comparison_id for a in ev.ab_arms}
    for c in cells.get("comparisons_json", []):
        st = c.get("status")
        ok = (st in ("analyzed", "proposed") and _str_list(c.get("arms"))
              and _str_list(c.get("varied")) and _str_list(c.get("held_fixed")))
        if not rep.check("comparison_shape", ok, f"{cid} malformed comparison {str(c)[:120]}"):
            continue
        if st == "analyzed":
            rep.check("comparison_known", c.get("comparison_id") in comp_ids,
                      f"{cid} analyzed comparison {c.get('comparison_id')} not in case evidence")
        else:
            rep.check("proposed_shape", c.get("comparison_id") is None
                      and isinstance(c.get("decision_rule"), str),
                      f"{cid} proposed comparison needs null comparison_id and a decision_rule")
            for k in ("estimated_cost_usd", "available_for_test_usd"):
                if k in c:
                    rep.check("proposed_cost_numeric", _is_num(c[k]), f"{cid} {k} not numeric")

    # ---------------------------------------------------------------- evidence refs
    future = _future_ids(ev)
    for r in cells.get("evidence_refs_json", []):
        sid = r.get("source_id")
        ok = isinstance(sid, str) and isinstance(r.get("detail"), str)
        if not rep.check("evidence_shape", ok, f"{cid} malformed evidence ref {str(r)[:120]}"):
            continue
        rep.check("evidence_before_cutoff", sid not in future,
                  f"{cid} cites {sid}, reported after as_of {case.as_of}")


def _future_ids(ev) -> set[str]:
    ids = set()
    for d in ev.deliveries:
        ids |= {o.report_id for o in d.outcome_reports if not o.visible}
        ids |= {s.report_id for s in d.secondary_reports if not s.visible}
        ids |= {s.segment_report_id for s in d.video_segments if not s.visible}
    ids |= {lim.limit_id for lim in ev.ad_limits if not lim.visible}
    return ids


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Validate an output CSV.")
    ap.add_argument("csv", type=Path)
    ap.add_argument("--requests", type=Path, default=None,
                    help="request CSV (default: <dataset>/marketing_requests.csv)")
    ap.add_argument("--data-dir", type=Path, default=None,
                    help="dataset folder (default: DATA_DIR, then dataset/ beside or above code)")
    ap.add_argument("--max-lines", type=int, default=15, help="messages shown per kind")
    args = ap.parse_args(argv)
    try:
        set_dataset_dir(args.data_dir)
    except DatasetNotFoundError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    args.requests = args.requests or dataset_dir() / "marketing_requests.csv"
    rep = validate(args.csv, args.requests)
    print(f"{args.csv} against {args.requests.name}")
    print(f"checks run: {sum(rep.checks.values())} across {len(rep.checks)} kinds")
    print(f"errors: {len(rep.errors)}  warnings: {len(rep.warnings)}")
    for title, msgs in (("ERROR", rep.errors), ("WARN", rep.warnings)):
        by_kind = Counter(m.split("]")[0][1:] for m in msgs)
        for kind, n in by_kind.most_common():
            print(f"  {title} {kind}: {n}")
        for m in msgs[: args.max_lines]:
            print(f"    {m}")
    print("PASS" if not rep.errors else "FAIL")
    return 0 if not rep.errors else 1


if __name__ == "__main__":
    sys.exit(main())
