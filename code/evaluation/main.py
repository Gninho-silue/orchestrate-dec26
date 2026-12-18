"""Evaluator: one verdict per scored case, on the three axes of the problem statement.

    python code/evaluation/main.py                         # output.csv -> evaluation/evaluation.md
    python code/evaluation/main.py --csv runs/sample.csv \\
        --requests dataset/sample_marketing_requests.csv \\
        --expected dataset/sample_output.csv --out runs/sample_evaluation.md

Axes (each case gets PASS / WARN / FAIL per axis; the verdict is the worst):
  evidence   every cited source_id is a record of this case, visible at as_of; funded pairs
             cite their outcome and secondary reports; the campaign brief was retrieved.
  reasoning  primary and secondary values recomputed from the cited records match the row;
             analyzed comparisons use real comparison ids with all their recorded arms;
             proposed tests have arms, varied, held_fixed and a decision rule, plus cost and
             timing when the request gives prices or a deadline; writer flags are warnings.
  decision   budget, eligibility, scope and ad caps, secondary limit on funded pairs, and the
             unallocated arithmetic (the per-row checks of agent.validate_output).

The evaluator reads the dataset through the engine's evidence loader but recomputes every
number from the raw records it cites. It makes no model calls.
"""
from __future__ import annotations

import argparse
import csv
import itertools
import json
import re
import sys
from collections import Counter
from pathlib import Path

CODE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CODE_DIR))

from agent.data import (  # noqa: E402
    DatasetNotFoundError, dataset_dir, set_dataset_dir, work_root,
)
from agent.engine import Case, CaseEvidence, gather_candidates, get_db  # noqa: E402
from agent.validate_output import JSON_COLUMNS, Report, _validate_row  # noqa: E402

RANK = {"PASS": 0, "WARN": 1, "FAIL": 2}
EPS = 0.011
EVIDENCE_CHECKS = {"evidence_shape", "evidence_before_cutoff"}
REASONING_CHECKS = {"comparison_shape", "comparison_known", "proposed_shape",
                    "proposed_cost_numeric", "creative_shape"}
MONEY = re.compile(r"\$\s?(\d+(?:,\d{3})*(?:\.\d+)?)")
# a dollar amount next to per-arm / fee wording: the request prices a test
TEST_PRICE = re.compile(r"\$\s?\d[\d,.]*[^.$]{0,60}?(?:per arm|each arm|per-arm|setup|fee|"
                        r"readout|per test arm)|(?:per arm|each arm|per-arm)[^.$]{0,40}?\$\s?\d",
                        re.I)
DEADLINE_WORDS = re.compile(r"result (?:is )?needed by|results? by|readout by|before the "
                            r"decision|in time for", re.I)


class Axis:
    def __init__(self, name: str):
        self.name, self.level, self.notes, self.steps = name, "PASS", [], []

    def fail(self, msg: str) -> None:
        self.level = "FAIL"
        self.notes.append(msg)

    def warn(self, msg: str) -> None:
        if self.level == "PASS":
            self.level = "WARN"
        self.notes.append(msg)

    def step(self, msg: str) -> None:
        self.steps.append(msg)


# --------------------------------------------------------------------------- helpers


def _known_ids(ev: CaseEvidence) -> dict[str, str]:
    """source_id -> kind, for every record of this case."""
    ids = {ev.case.case_id: "case"}
    ids.update({s.scope_id: "scope" for s in ev.scopes})
    ids.update({a: "ad" for a in ev.ads})
    ids.update({lim.limit_id: "ad-limit" for lim in ev.ad_limits})
    ids.update({a.comparison_id: "ab-test" for a in ev.ab_arms})
    for d in ev.deliveries:
        ids[d.delivery_id] = "delivery"
        ids.update({o.report_id: "outcome" for o in d.outcome_reports})
        ids.update({s.report_id: "secondary" for s in d.secondary_reports})
        ids.update({v.segment_report_id: "segment" for v in d.video_segments})
    return ids


def _hidden_ids(ev: CaseEvidence) -> set[str]:
    out = {lim.limit_id for lim in ev.ad_limits if not lim.visible}
    out |= {a.comparison_id for a in ev.ab_arms if not a.visible}
    for d in ev.deliveries:
        out |= {o.report_id for o in d.outcome_reports if not o.visible}
        out |= {s.report_id for s in d.secondary_reports if not s.visible}
        out |= {v.segment_report_id for v in d.video_segments if not v.visible}
    return out


def _pending(r, as_of: str) -> bool:
    count = getattr(r, "count", getattr(r, "numerator", None))
    return r.visible and count is None and bool(r.settles_on) and r.settles_on > as_of


def _close(a, b) -> bool:
    return a is not None and b is not None and abs(float(a) - float(b)) <= EPS


def _unit_values(ev: CaseEvidence) -> set[float]:
    c = ev.case
    vals = {float(v.replace(",", "")) for v in MONEY.findall(c.question or "")}
    for lim in ev.ad_limits:
        if lim.visible:
            vals |= {float(v.replace(",", "")) for v in MONEY.findall(lim.reason or "")}
    if c.outcome_value_usd is not None:
        vals.add(float(c.outcome_value_usd))
        if c.incentive_cost_usd:
            vals.add(float(c.outcome_value_usd) - float(c.incentive_cost_usd))
    for v in list(vals):
        if c.incentive_cost_usd:
            vals.add(v - float(c.incentive_cost_usd))
    return vals


# --------------------------------------------------------------------------- axes


def check_evidence(ax: Axis, ev: CaseEvidence, cells: dict, rep: Report) -> None:
    known, hidden = _known_ids(ev), _hidden_ids(ev)
    refs = cells.get("evidence_refs_json", [])
    cited = [r.get("source_id") for r in refs if isinstance(r, dict)]
    unknown = [s for s in cited if s not in known]
    late = [s for s in cited if s in hidden]
    if unknown:
        ax.fail(f"cites records that are not in this case: {unknown[:5]}")
    if late:
        ax.fail(f"cites records reported after as_of {ev.case.as_of}: {late[:5]}")
    ax.step(f"{len(cited)} refs: {len(cited) - len(unknown)} resolve to this case, "
            f"{len(late)} after the cutoff")
    for e in rep.errors:
        ax.fail(e)
    # funded pairs cite their outcome and secondary reports
    cset = set(cited)
    for a in cells.get("allocations_json", []):
        ad, sid = a.get("ad_variant_id"), (a.get("scope") or {}).get("scope_id")
        ds = [d for d in ev.deliveries if d.ad_id == ad and d.scope_id == sid]
        outs = {o.report_id for d in ds for o in d.outcome_reports}
        secs = {s.report_id for d in ds for s in d.secondary_reports}
        if not outs & cset or not secs & cset:
            ax.warn(f"funded {ad}/{sid} does not cite both its outcome and secondary reports")
    if ev.brief_path and ev.brief_text:
        ax.step(f"brief retrieved: {Path(ev.brief_path).name}")
    else:
        ax.warn(f"no campaign brief found for {ev.case.campaign_id}")


def check_metrics(ax: Axis, ev: CaseEvidence, cells: dict) -> None:
    cited = {r.get("source_id") for r in cells.get("evidence_refs_json", [])}
    as_of = ev.case.as_of
    units = _unit_values(ev)
    n_ok = n_checked = 0
    for m in cells.get("decision_metrics_json", []):
        ad, sid = m.get("ad_variant_id"), (m.get("scope") or {}).get("scope_id")
        tag = f"{ad}/{sid}"
        ds = [d for d in ev.deliveries if d.ad_id == ad and d.scope_id == sid]
        prim, sec = m.get("primary") or {}, m.get("secondary") or {}
        # deliveries whose cited outcome reports carry the result
        per_del = []
        for d in ds:
            counts = [o.count for o in d.outcome_reports
                      if o.report_id in cited and o.visible and o.count is not None]
            if not counts and d.delivery_id in cited:  # delivery cited, not its report
                counts = [o.count for o in d.outcome_reports
                          if o.visible and o.count is not None
                          and o.event == ev.case.success_event]
            if counts:
                per_del.append((d, counts))
        if prim.get("status") == "confirmed":
            n_checked += 1
            if not per_del:
                ax.fail(f"{tag} confirmed primary but no cited outcome report for its deliveries")
                continue
            ok = False
            for size in range(len(per_del), 0, -1):
                for subset in itertools.combinations(per_del, size):
                    spend = round(sum(d.spend_usd for d, _ in subset), 2)
                    for combo in itertools.product(*[c for _, c in subset]):
                        outs = sum(combo)
                        # spend_usd and qualifying_outcomes are optional in the contract
                        if m.get("spend_usd") is not None and not _close(spend,
                                                                         m["spend_usd"]):
                            continue
                        if m.get("qualifying_outcomes") is not None and \
                                outs != m["qualifying_outcomes"]:
                            continue
                        name, val = prim.get("name"), prim.get("value")
                        if name == "cost_per_outcome":
                            ok = outs > 0 and _close(val, round(spend / outs, 2))
                        elif name == "net_value":
                            ok = any(_close(val, round(outs * u - spend, 2)) for u in units)
                        else:  # outcome counts
                            ok = _close(val, outs)
                        if ok:
                            break
                    if ok:
                        break
                if ok:
                    break
            if ok:
                n_ok += 1
            else:
                ax.fail(f"{tag} primary {prim.get('name')}={prim.get('value')} "
                        f"(spend {m.get('spend_usd')}, outcomes {m.get('qualifying_outcomes')}) "
                        f"does not follow from the cited records")
        elif prim.get("status") == "pending":
            if prim.get("value") is not None:
                ax.fail(f"{tag} pending primary has a value")
            elif not any(_pending(o, as_of) for d in ds for o in d.outcome_reports):
                ax.warn(f"{tag} primary marked pending but no visible pending outcome report")
        # secondary
        if sec.get("status") == "confirmed":
            n_checked += 1
            reps = [s for d in ds for s in d.secondary_reports
                    if (s.report_id in cited or d.delivery_id in cited) and s.visible
                    and s.numerator is not None and s.denominator]
            vals = set()
            for size in range(1, len(reps) + 1):
                for sub in itertools.combinations(reps, size):
                    den = sum(s.denominator for s in sub)
                    vals.add(round(100 * sum(s.numerator for s in sub) / den, 2))
            if any(_close(sec.get("value"), v) for v in vals):
                n_ok += 1
            else:
                ax.fail(f"{tag} secondary {sec.get('value')} not recomputable from cited reports")
            op, lim, val = sec.get("operator"), sec.get("limit"), sec.get("value")
            if None not in (op, lim, val):
                want = val <= lim if op == "<=" else val >= lim
                if sec.get("meets_limit") is not want:
                    ax.fail(f"{tag} meets_limit {sec.get('meets_limit')} but {val} {op} {lim} "
                            f"is {want}")
        elif sec.get("status") == "pending" and sec.get("value") is not None:
            ax.fail(f"{tag} pending secondary has a value")
    ax.step(f"{n_ok}/{n_checked} confirmed metric values recomputed from cited records")


def check_comparisons(ax: Axis, ev: CaseEvidence, cells: dict, rep: Report) -> None:
    arms_by_id: dict[str, set[str]] = {}
    for a in ev.ab_arms:
        if a.visible:
            arms_by_id.setdefault(a.comparison_id, set()).add(a.arm_id)
    comps = cells.get("comparisons_json", [])
    analyzed = [c for c in comps if c.get("status") == "analyzed"]
    proposed = [c for c in comps if c.get("status") == "proposed"]
    for c in analyzed:
        cid = c.get("comparison_id")
        if cid not in arms_by_id:
            ax.fail(f"analyzed comparison {cid} is not a visible comparison of this case")
        elif set(c.get("arms") or []) != arms_by_id[cid] or len(arms_by_id[cid]) < 2:
            ax.fail(f"{cid} arms {c.get('arms')} != recorded arms {sorted(arms_by_id[cid])}")
        if not (c.get("finding") or "").strip():
            ax.fail(f"{cid} has no finding")
    missing = set(arms_by_id) - {c.get("comparison_id") for c in analyzed}
    if missing:
        ax.warn(f"visible comparisons not reported: {sorted(missing)}")
    q = ev.case.question or ""
    notes = " ".join(lim.reason or "" for lim in ev.ad_limits if lim.visible)
    priced = bool(TEST_PRICE.search(q + " " + notes))
    deadline = bool(DEADLINE_WORDS.search(q))
    for c in proposed:
        name = " vs ".join(c.get("arms") or [])
        if len(c.get("arms") or []) < 2:
            ax.fail(f"proposed test needs two arms: {c.get('arms')}")
        for k in ("varied", "held_fixed"):
            if not c.get(k):
                ax.fail(f"proposed test {name!r} has no {k}")
        if not (c.get("decision_rule") or "").strip():
            ax.fail(f"proposed test {name!r} has no decision_rule")
        if priced and not all(k in c for k in ("estimated_cost_usd", "available_for_test_usd",
                                                "fits_budget")):
            ax.warn(f"request gives test prices but {name!r} lacks cost/budget fields")
        if deadline and "fits_deadline" not in c:
            ax.warn(f"request gives a result deadline but {name!r} lacks fits_deadline")
    for e in rep.errors:
        ax.fail(e)
    ax.step(f"{len(analyzed)} analyzed comparison(s), {len(proposed)} proposed test(s)"
            f"{'; request prices a test' if priced else ''}"
            f"{'; request sets a result deadline' if deadline else ''}")


def check_decision(ax: Axis, ev: CaseEvidence, cells: dict, row: dict, rep: Report) -> None:
    for e in rep.errors:
        ax.fail(e)
    for w in rep.warnings:
        ax.warn(w)
    total = sum(a.get("allocation_usd", 0) for a in cells.get("allocations_json", []))
    ax.step(f"budget ${ev.case.budget_usd:g}: allocated ${total:g}, unallocated "
            f"${float(row.get('unallocated_budget_usd') or 0):g}; "
            f"{sum(rep.checks.values())} contract checks")


def _split_report(full: Report) -> dict[str, Report]:
    """Route the validator's per-row findings to the axis they belong to."""
    out = {k: Report() for k in ("evidence", "reasoning", "decision")}
    for kind, msgs in (("errors", full.errors), ("warnings", full.warnings)):
        for m in msgs:
            name = m[1:m.index("]")] if m.startswith("[") else ""
            axis = ("evidence" if name in EVIDENCE_CHECKS else
                    "reasoning" if name in REASONING_CHECKS else "decision")
            getattr(out[axis], kind).append(m)
    out["decision"].checks = full.checks
    return out


def evaluate_case(db, row: dict, case: Case, trace: dict | None) -> dict:
    ev = gather_candidates(case, db)
    cells = {}
    for col in JSON_COLUMNS:
        try:
            cells[col] = json.loads(row.get(col) or "[]")
        except json.JSONDecodeError:
            cells[col] = []
    full = Report()
    _validate_row(full, db, row, case)
    parts = _split_report(full)
    axes = {k: Axis(k) for k in ("evidence", "reasoning", "decision")}
    check_evidence(axes["evidence"], ev, cells, parts["evidence"])
    check_metrics(axes["reasoning"], ev, cells)
    check_comparisons(axes["reasoning"], ev, cells, parts["reasoning"])
    if trace:
        for f in trace.get("writer_flags", []):
            axes["reasoning"].warn(f)
        for f in trace.get("flags", []):
            if f.startswith(("fallback", "error")):
                axes["decision"].warn(f)
        if trace.get("changes"):
            axes["decision"].step(f"{len(trace['changes'])} adjudicated change(s) from the "
                                  f"default rules")
    check_decision(axes["decision"], ev, cells, row, parts["decision"])
    verdict = max((a.level for a in axes.values()), key=RANK.get)
    return {"case_id": case.case_id, "verdict": verdict, "axes": axes}


# --------------------------------------------------------------------------- agreement


def _alloc_key(cell: str) -> set:
    return {(a["ad_variant_id"], a["scope"]["scope_id"], round(float(a["allocation_usd"]), 2))
            for a in json.loads(cell or "[]")}


def _metric_key(cell: str) -> dict:
    out = {}
    for m in json.loads(cell or "[]"):
        p, s = m.get("primary") or {}, m.get("secondary") or {}
        out[(m["ad_variant_id"], m["scope"]["scope_id"])] = (
            p.get("status"), None if p.get("value") is None else round(float(p["value"]), 2),
            s.get("status"), None if s.get("value") is None else round(float(s["value"]), 2),
            s.get("meets_limit"))
    return out


def agreement(rows: dict[str, dict], expected_path: Path) -> tuple[dict, list[str]]:
    with open(expected_path, encoding="utf-8", newline="") as fh:
        exp = {r["case_id"]: r for r in csv.DictReader(fh)}
    tally, diffs = Counter(), []
    for cid, e in exp.items():
        r = rows.get(cid)
        if r is None:
            diffs.append(f"{cid}: missing from the evaluated CSV")
            continue
        tally["cases"] += 1
        same_alloc = _alloc_key(r["allocations_json"]) == _alloc_key(e["allocations_json"])
        same_un = _close(float(r["unallocated_budget_usd"] or 0),
                         float(e["unallocated_budget_usd"] or 0))
        same_met = _metric_key(r["decision_metrics_json"]) == _metric_key(
            e["decision_metrics_json"])
        exp_comp = {c.get("comparison_id") for c in json.loads(e["comparisons_json"] or "[]")
                    if c.get("status") == "analyzed"}
        got_comp = {c.get("comparison_id") for c in json.loads(r["comparisons_json"] or "[]")
                    if c.get("status") == "analyzed"}
        tally["allocations"] += same_alloc
        tally["unallocated"] += same_un
        tally["metrics"] += same_met
        tally["analyzed_comparisons"] += exp_comp == got_comp
        if not (same_alloc and same_un and same_met and exp_comp == got_comp):
            what = [k for k, ok in (("allocations", same_alloc), ("unallocated", same_un),
                                    ("metrics", same_met),
                                    ("comparisons", exp_comp == got_comp)) if not ok]
            diffs.append(f"{cid}: differs on {', '.join(what)}")
    return tally, diffs


# --------------------------------------------------------------------------- report


def render(results: list[dict], csv_path: Path, agree: tuple | None) -> str:
    n = len(results)
    overall = Counter(r["verdict"] for r in results)
    lines = ["# Evaluation", "",
             f"Evaluated `{csv_path.name}`: {n} cases. Verdict = worst of the three axes "
             f"(evidence, reasoning, decision). Produced by `code/evaluation/main.py`; no "
             f"model calls.", "",
             "| Axis | PASS | WARN | FAIL |", "|---|---:|---:|---:|"]
    for ax in ("evidence", "reasoning", "decision"):
        c = Counter(r["axes"][ax].level for r in results)
        lines.append(f"| {ax} | {c['PASS']} | {c['WARN']} | {c['FAIL']} |")
    lines.append(f"| **verdict** | **{overall['PASS']}** | **{overall['WARN']}** | "
                 f"**{overall['FAIL']}** |")
    notes = Counter()
    for r in results:
        for ax in r["axes"].values():
            for m in ax.notes:
                key = re.sub(r"'[^']*'|\[[^\]]*\]|\d[\d,.]*", "…", m)
                key = re.sub(r"\b(?:case|ad|scope|delivery|ad-limit|outcome-report|"
                             r"secondary-report|ab-test|video-segment|arm)_…", "X", key)
                notes[f"{ax.name}: {key[:90]}"] += 1
    if notes:
        lines += ["", "Most common findings:", ""]
        lines += [f"- {v} × {k}" for k, v in notes.most_common(12)]
    if agree:
        tally, diffs = agree
        k = tally["cases"]
        lines += ["", "## Agreement with the worked sample plans", "",
                  f"Against `sample_output.csv`, {k} cases:", "",
                  "| Field | Agree |", "|---|---:|"]
        for f in ("allocations", "unallocated", "metrics", "analyzed_comparisons"):
            lines.append(f"| {f} | {tally[f]}/{k} |")
        if diffs:
            lines += [""] + [f"- {d}" for d in diffs]
    lines += ["", "## Verdicts", ""]
    for r in results:
        bad = [m for ax in r["axes"].values() for m in ax.notes]
        reason = "; ".join(bad[:3]) if bad else "all checks passed"
        lines.append(f"### {r['case_id']}: {r['verdict']}")
        lines.append("")
        lines.append(f"Reason: {reason}")
        lines.append("")
        for ax in r["axes"].values():
            lines.append(f"- {ax.name} {ax.level}: " + "; ".join(ax.steps))
        lines.append("")
    return "\n".join(lines)


def sample_section(db, csv_path: Path, trace_path: Path | None) -> str:
    """Verdicts and agreement for the sample requests, against the worked plans."""
    req_path = dataset_dir() / "sample_marketing_requests.csv"
    exp_path = dataset_dir() / "sample_output.csv"
    with open(req_path, encoding="utf-8", newline="") as fh:
        reqs = list(csv.DictReader(fh))
    with open(csv_path, encoding="utf-8", newline="") as fh:
        rows = {r["case_id"]: r for r in csv.DictReader(fh)}
    traces = {}
    if trace_path:
        with open(trace_path, encoding="utf-8") as fh:
            traces = {t["case_id"]: t for t in map(json.loads, fh) if t}
    res = [evaluate_case(db, rows[r["case_id"]], Case.from_row(r), traces.get(r["case_id"]))
           for r in reqs if r["case_id"] in rows]
    v = Counter(r["verdict"] for r in res)
    tally, diffs = agreement(rows, exp_path)
    k = tally["cases"]
    lines = ["## Sample requests: agreement with the worked plans", "",
             f"The same pipeline run on `sample_marketing_requests.csv` ({csv_path.name}), "
             f"compared with `sample_output.csv`. Sample verdicts: PASS {v['PASS']}, "
             f"WARN {v['WARN']}, FAIL {v['FAIL']}.", "",
             "| Field | Agree |", "|---|---:|"]
    for f in ("allocations", "unallocated", "metrics", "analyzed_comparisons"):
        lines.append(f"| {f} | {tally[f]}/{k} |")
    lines += [""] + [f"- {d}" for d in diffs]
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Evaluate an output CSV, one verdict per case.")
    ap.add_argument("--csv", type=Path, default=None,
                    help="CSV to evaluate (default: output.csv beside dataset/)")
    ap.add_argument("--data-dir", type=Path, default=None,
                    help="dataset folder (default: $DATA_DIR, then dataset/ beside or above code)")
    ap.add_argument("--requests", type=Path,
                    default=None, help="default: <dataset>/marketing_requests.csv")
    ap.add_argument("--trace", type=Path, default=None,
                    help="decisions.jsonl of the run (writer flags, fallbacks); default: the "
                         "newest runs/*/decisions.jsonl with the same case count")
    ap.add_argument("--expected", type=Path, default=None,
                    help="worked plans to compare with, e.g. dataset/sample_output.csv")
    ap.add_argument("--out", type=Path, default=CODE_DIR / "evaluation" / "evaluation.md")
    ap.add_argument("--samples", type=Path, default=None,
                    help="also evaluate this CSV for the 37 sample requests against "
                         "dataset/sample_output.csv and add the agreement section")
    ap.add_argument("--samples-trace", type=Path, default=None)
    args = ap.parse_args(argv)
    try:
        set_dataset_dir(args.data_dir)
    except DatasetNotFoundError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    args.csv = args.csv or work_root() / "output.csv"
    args.requests = args.requests or dataset_dir() / "marketing_requests.csv"

    with open(args.requests, encoding="utf-8", newline="") as fh:
        requests = {r["case_id"]: r for r in csv.DictReader(fh)}
    with open(args.csv, encoding="utf-8", newline="") as fh:
        rows = {r["case_id"]: r for r in csv.DictReader(fh)}
    trace_path = args.trace
    if trace_path is None:
        for p in sorted((work_root() / "runs").glob("*/decisions.jsonl"), reverse=True):
            with open(p, encoding="utf-8") as fh:
                ids = {json.loads(line)["case_id"] for line in fh if line.strip()}
            if ids == set(rows):
                trace_path = p
                break
    traces = {}
    if trace_path:
        with open(trace_path, encoding="utf-8") as fh:
            traces = {t["case_id"]: t for t in map(json.loads, fh) if t}
    db = get_db()
    results = [evaluate_case(db, rows[cid], Case.from_row(req), traces.get(cid))
               for cid, req in requests.items() if cid in rows]
    missing = sorted(set(requests) - set(rows))
    agree = agreement(rows, args.expected) if args.expected else None
    md = render(results, args.csv, agree)
    if missing:
        md = md.replace("## Verdicts", f"Missing rows: {missing}\n\n## Verdicts", 1)
    if args.samples:
        md = md.replace("## Verdicts", sample_section(db, args.samples, args.samples_trace)
                        + "\n## Verdicts", 1)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(md + "\n", encoding="utf-8", newline="\n")
    c = Counter(r["verdict"] for r in results)
    print(f"{len(results)} cases: PASS {c['PASS']}, WARN {c['WARN']}, FAIL {c['FAIL']}"
          f"{f' (trace {trace_path})' if trace_path else ' (no trace)'}")
    if agree:
        t = agree[0]
        print("agreement: " + ", ".join(f"{k} {t[k]}/{t['cases']}" for k in
                                         ("allocations", "unallocated", "metrics",
                                          "analyzed_comparisons")))
    print(f"wrote {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
