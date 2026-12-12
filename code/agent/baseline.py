"""Safety-net output rows built from engine data only (no LLM).

Every number comes from compute_plan(); the text fields are short factual
sentences assembled from the same records, so each row is complete and checkable
even if the model step later fails.
"""
from __future__ import annotations

import json
import re

from .adjudicator import Decisions, Quoted, default_decisions
from .engine import (
    CaseEvidence, Plan, PairMetric, case_scope_ids, compute_plan, delivery_metric,
)

OUTPUT_COLUMNS = [
    "case_id", "allocations_json", "unallocated_budget_usd", "decision_metrics_json",
    "creative_recommendations_json", "comparisons_json", "evidence_refs_json", "rationale",
]

_TEST_WORDS = re.compile(r"\b(test|a/b|experiment|opening|timestamp|cut|edit|segment)\w*",
                         re.IGNORECASE)
_PER_ARM = re.compile(
    r"\$\s?(\d+(?:\.\d+)?)[\s-]*(?:of media\s*)?(?:for each|per|each)[ -]arm", re.IGNORECASE)
_HELD_PREFIX = re.compile(
    r"^(both arms shared|design controls and observed settings:|same)\s*", re.IGNORECASE)


def dumps(value) -> str:
    """Compact single-line JSON, UTF-8 characters kept as-is."""
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def num(x):
    if x is None:
        return None
    return int(x) if float(x).is_integer() else round(float(x), 2)


def money(x) -> str:
    return f"${num(x)}"


def mmss(ms: int) -> str:
    s = ms // 1000
    return f"{s // 60:02d}:{s % 60:02d}"


# --------------------------------------------------------------------------- decisions


def baseline_decisions(ev: CaseEvidence, dec: Decisions | None = None) -> Decisions:
    """Given (or default) decisions, plus a per-arm test price when the question states one
    plainly and no price was found otherwise."""
    dec = dec.model_copy(deep=True) if dec is not None else default_decisions(ev)
    m = _PER_ARM.search(ev.case.question)
    if m and dec.params.test_price_per_arm_usd is None:
        dec.params.test_price_per_arm_usd = Quoted(value=float(m.group(1)), quote=m.group(0))
    return dec


# --------------------------------------------------------------------------- text helpers


def _place(ev: CaseEvidence, scope_id: str) -> str:
    s = ev.scope(scope_id)
    bits = [s.region or s.country]
    if s.age_band:
        bits.append(s.age_band)
    return " ".join(bits)


def _metric_text(m: PairMetric) -> str:
    p, s = m.primary, m.secondary
    if p.value is None:
        prim = f"{p.name} {p.status}"
    elif p.name == "cost_per_outcome":
        prim = f"${p.value:.2f} per outcome"
    elif p.name == "net_value":
        prim = f"${num(p.value)} net value"
    else:
        prim = f"{num(p.value)} outcomes"
    if s.value is None:
        sec = f"{s.name} {s.status}"
    else:
        sec = f"{s.name} {num(s.value)}% ({'meets' if s.meets_limit else 'misses'} " \
              f"{s.operator} {num(s.limit)}%)"
    return f"{prim}, {sec}"


def _split_list(text: str) -> list[str]:
    text = _HELD_PREFIX.sub("", text.strip().split(". The ")[0]).rstrip(".")
    parts = re.split(r",\s*(?:and\s+)?|\s+and\s+", text)
    return [p.strip() for p in parts if p.strip()]


_DESCRIPTIVE = re.compile(
    r"^(this is the |the caption opens with|the button reads|the ad has no cta|use the |"
    r"the incumbent retains|the planned comparison)", re.IGNORECASE)


def _sentences(text: str) -> list[str]:
    return [x.strip() for x in re.split(r"(?<=[.”])\s+(?=[A-Z“])", text) if x.strip()]


def _changed(arms) -> list[str]:
    """What differs between arms, as one item per stated change."""
    for a in arms:
        marker = "Arm B contains the change."
        if marker in a.changed_element:
            after = _sentences(a.changed_element.split(marker, 1)[1])
            if after:
                return [x.rstrip(".") for x in after]
    treatment = arms[-1].changed_element
    kept = [x.rstrip(".") for x in _sentences(treatment) if not _DESCRIPTIVE.match(x)]
    return kept or [treatment.rstrip(".")]


# --------------------------------------------------------------------------- columns


def comparisons(ev: CaseEvidence, plan: Plan, dec: Decisions) -> tuple[list[dict], list[dict]]:
    """(comparisons_json, evidence refs for them). Only comparisons visible at as_of."""
    out, refs = [], []
    by_comp: dict[str, list] = {}
    for a in ev.ab_arms:
        by_comp.setdefault(a.comparison_id, []).append(a)
    for cid, arms in by_comp.items():
        if not all(a.visible for a in arms):
            continue
        arm_ids = sorted({a.arm_id for a in arms})
        results = []
        for arm_id in arm_ids:
            dids = [a.delivery_id for a in arms if a.arm_id == arm_id]
            ms = [delivery_metric(ev, d, dec) for d in dids]
            ms = [m for m in ms if m]
            if not ms:
                results.append(f"{arm_id} ({', '.join(dids)}): delivery not in case evidence")
                continue
            for m in ms:
                outs = "pending" if m.qualifying_outcomes is None else m.qualifying_outcomes
                results.append(f"{arm_id} {m.ad_id} {m.delivery_ids[0]}: "
                               f"{money(m.spend_usd)} spend, {outs} outcomes, "
                               f"{_metric_text(m)}")
        out.append({
            "status": "analyzed", "comparison_id": cid, "arms": arm_ids,
            "varied": _changed(arms),
            "held_fixed": _split_list(arms[0].held_fixed),
            "finding": "; ".join(results) + ".",
        })
        refs.append({"source_id": cid, "detail": f"Completed comparison of {', '.join(arm_ids)} "
                                                 f"reported {arms[0].reported_on}."})

    if _TEST_WORDS.search(ev.case.question):
        seg = best_segment(ev, plan)
        varied = ["opening scene"] if seg else ["one creative element"]
        second = f"opens with {mmss(seg[1].segment_start_ms)}–{mmss(seg[1].segment_end_ms)}" \
            if seg else "single edited element"
        c = ev.case
        prop = {
            "status": "proposed", "comparison_id": None,
            "arms": ["current creative", second], "varied": varied,
            "held_fixed": ["audience", "placement", "copy", "CTA", "offer", "spend per arm"],
            "decision_rule": (
                f"Switch only if the edit improves {c.objective.replace('_', ' ')} on "
                f"{c.success_event.replace('_', ' ')} and {c.secondary_metric.replace('_', ' ')} "
                f"stays {c.secondary_operator} {num(c.secondary_limit_pct)}% "
                "after both arms settle."),
        }
        if plan.test is not None:
            prop.update(estimated_cost_usd=num(plan.test.estimated_cost_usd),
                        available_for_test_usd=num(plan.test.available_for_test_usd),
                        fits_budget=plan.test.fits_budget)
        out.append(prop)
    return out, refs


def best_segment(ev: CaseEvidence, plan: Plan):
    """(delivery, segment) with the highest CTA clicks per playback, if it is not the opening."""
    scopes = case_scope_ids(ev)
    best = None
    for d in ev.deliveries:
        if d.scope_id not in scopes:
            continue
        segs = [s for s in d.video_segments if s.visible and s.cta_clicks is not None
                and s.playbacks_at_start]
        if len(segs) < 2:
            continue
        rate = {s.segment_report_id: s.cta_clicks / s.playbacks_at_start for s in segs}
        top = max(segs, key=lambda s: rate[s.segment_report_id])
        first = min(segs, key=lambda s: s.segment_start_ms)
        if top is not first and (best is None or rate[top.segment_report_id] > best[2]):
            best = (d, top, rate[top.segment_report_id], first, rate[first.segment_report_id])
    return best


def creative_recommendations(ev: CaseEvidence, plan: Plan) -> tuple[list[dict], list[dict]]:
    if not _TEST_WORDS.search(ev.case.question):
        return [], []
    seg = best_segment(ev, plan)
    if not seg:
        return [], []
    d, top, rate, first, first_rate = seg
    ref = f"{mmss(top.segment_start_ms)}–{mmss(top.segment_end_ms)}"
    rec = {
        "ad_variant_id": d.ad_id, "element": "video opening",
        "proposed_change": f"Test a cut that opens with the {ref} segment.",
        "reference": ref,
        "reason": f"{top.cta_clicks} CTA clicks per {top.playbacks_at_start} playbacks "
                  f"({rate * 100:.2f} per 100) versus {first_rate * 100:.2f} in the opening.",
        "source_id": top.segment_report_id,
    }
    refs = [{"source_id": top.segment_report_id,
             "detail": f"{d.ad_id} {d.delivery_id} segment {ref}: {top.cta_clicks} CTA clicks, "
                       f"{top.playbacks_at_start} playbacks at start."}]
    return [rec], refs


def evidence_refs(ev: CaseEvidence, plan: Plan) -> list[dict]:
    c = ev.case
    refs = [{"source_id": c.case_id,
             "detail": f"Budget {money(c.budget_usd)}; {c.objective} on {c.success_event}; "
                       f"{c.secondary_metric} {c.secondary_operator} "
                       f"{num(c.secondary_limit_pct)}%; "
                       f"cutoff {c.as_of}."}]
    for s in ev.scopes:
        if s.case_id != c.case_id:
            continue
        cap = (f"spend cap {money(s.max_spend_usd)}" if s.max_spend_usd is not None
               else "no scope cap")
        refs.append({"source_id": s.scope_id,
                     "detail": f"{'Eligible' if s.eligible else 'Not eligible'}: "
                               f"{_place(ev, s.scope_id)}, "
                               f"{s.audience}, {s.platform}"
                               f"{', ' + cap if s.eligible else ''}."})
    for m in plan.metrics:
        if not m.eligible:
            continue
        for rid in m.outcome_report_ids:
            outs = "pending" if m.qualifying_outcomes is None else m.qualifying_outcomes
            refs.append({"source_id": rid, "detail": f"{m.ad_id} in {_place(ev, m.scope_id)}: "
                                                     f"{outs} qualifying outcomes on "
                                                     f"{money(m.spend_usd)} spend."})
        for rid in m.secondary_report_ids:
            sec = next(s for d in ev.deliveries for s in d.secondary_reports if s.report_id == rid)
            detail = (f"{sec.numerator} of {sec.denominator} over {sec.window_days} days"
                      if sec.numerator is not None else f"pending, settles {sec.settles_on}")
            refs.append({"source_id": rid, "detail": f"{m.ad_id} in {_place(ev, m.scope_id)} "
                                                     f"{sec.metric}: {detail}."})
    for a in plan.allocations:
        if a.limit_id:
            lim = next(x for x in ev.ad_limits if x.limit_id == a.limit_id)
            refs.append({"source_id": lim.limit_id,
                         "detail": f"Caps {a.ad_id} in {_place(ev, a.scope_id)} at "
                                   f"{money(lim.max_spend_usd)}: {lim.reason}"})
    return refs


def rationale(ev: CaseEvidence, plan: Plan) -> str:
    by_pair = {(m.ad_id, m.scope_id): m for m in plan.metrics}
    parts = []
    for a in plan.allocations:
        m = by_pair[(a.ad_id, a.scope_id)]
        parts.append(f"Fund {a.ad_id} in {_place(ev, a.scope_id)} with {money(a.allocation_usd)} "
                     f"({_metric_text(m)}; capped by {a.binding.replace('_', ' ')}).")
    if not plan.allocations:
        parts.append("No placement is funded.")
    skipped = [st for st in plan.steps if st.action == "skipped"
               and (st.ad_id, st.scope_id) in by_pair
               and by_pair[(st.ad_id, st.scope_id)].eligible]
    if skipped:
        shown = "; ".join(f"{st.ad_id} in {_place(ev, st.scope_id)}: {st.reason}"
                          for st in skipped[:4])
        more = f" and {len(skipped) - 4} more" if len(skipped) > 4 else ""
        parts.append(f"Not funded: {shown}{more}.")
    if plan.unallocated_budget_usd > 0:
        parts.append(f"{money(plan.unallocated_budget_usd)} stays unallocated because no other "
                     "eligible placement passes the limit with room left.")
    return " ".join(parts)


def build_row(ev: CaseEvidence, dec: Decisions | None = None) -> tuple[dict, Plan]:
    dec = baseline_decisions(ev, dec)
    plan = compute_plan(ev, dec)
    creative, creative_refs = creative_recommendations(ev, plan)
    comps, comp_refs = comparisons(ev, plan, dec)
    refs = evidence_refs(ev, plan) + comp_refs + creative_refs
    row = {
        "case_id": ev.case.case_id,
        "allocations_json": dumps(plan.allocations_json()),
        "unallocated_budget_usd": str(num(plan.unallocated_budget_usd)),
        "decision_metrics_json": dumps(plan.decision_metrics_json()),
        "creative_recommendations_json": dumps(creative),
        "comparisons_json": dumps(comps),
        "evidence_refs_json": dumps(refs),
        "rationale": rationale(ev, plan),
    }
    return row, plan
