"""Deterministic engine: gather a case's evidence, then compute metrics and allocation.

    ev = gather_candidates("case_01")       # every scope, delivery, report and limit, with labels
    plan = compute_plan(ev)                 # rules from DATA_NOTES.md
    plan.allocations_json(); plan.decision_metrics_json()

gather_candidates() is the only function that touches the database. compute_plan()
is a pure function of the evidence, so a later adjudication step can change which
records count without re-querying anything.

Visibility flags on every record follow the `as_of` cutoff:
  - reports, segments and A/B rows: `visible` = reported_on <= as_of (inclusive)
  - deliveries: `in_window` = delivery_date <= as_of
  - ad limits: `visible` = reported_on <= as_of, `effective` = effective_on <= as_of
Records after the cutoff are still gathered (flagged) so the plan can say what is coming,
but the default rules never use their values.
"""
from __future__ import annotations

import sqlite3
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field

from .adjudicator import Decisions
from .data import brief_index, load_db

Objective = Literal["cost_per_outcome", "net_value", "max_confirmed_outcomes"]
Status = Literal["confirmed", "pending", "unavailable", "partial_window", "projected"]

PRIMARY_UNITS = {"cost_per_outcome": "USD", "net_value": "USD", "max_confirmed_outcomes": "count"}


def _num(x) -> float | None:
    return float(x) if x not in ("", None) else None


# --------------------------------------------------------------------------- evidence records


class Case(BaseModel):
    case_id: str
    campaign_id: str
    question: str
    as_of: str
    decision_deadline: str | None
    budget_usd: float
    objective: Objective
    success_event: str
    outcome_value_usd: float | None
    incentive_cost_usd: float | None
    secondary_metric: str
    secondary_operator: Literal["<=", ">="]
    secondary_limit_pct: float

    @classmethod
    def from_row(cls, row) -> Case:
        r = dict(row)
        return cls(
            case_id=r["case_id"], campaign_id=r["campaign_id"], question=r["question"],
            as_of=r["as_of"], decision_deadline=r["decision_deadline"] or None,
            budget_usd=float(r["budget_usd"]), objective=r["objective"],
            success_event=r["success_event"], outcome_value_usd=_num(r["outcome_value_usd"]),
            incentive_cost_usd=_num(r["incentive_cost_usd"]),
            secondary_metric=r["secondary_metric"], secondary_operator=r["secondary_operator"],
            secondary_limit_pct=float(r["secondary_limit_pct"]),
        )


class Scope(BaseModel):
    scope_id: str
    case_id: str | None  # None for peer scopes
    country: str
    region: str | None
    audience: str
    platform: str
    channel: str
    device: str | None
    os: str | None
    language: str | None
    age_band: str | None
    eligible: bool | None
    max_spend_usd: float | None


class Ad(BaseModel):
    ad_id: str
    campaign_id: str
    ad_source: Literal["campaign", "peer"]
    brand: str
    ad_copy: str | None
    cta: str | None
    media_path: str


class OutcomeReport(BaseModel):
    report_id: str
    delivery_id: str
    event: str
    stage: Literal["funnel", "outcome"]
    count: int | None
    reported_on: str
    settles_on: str | None
    measurement_definition: str | None  # free-text label
    visible: bool


class SecondaryReport(BaseModel):
    report_id: str
    delivery_id: str
    metric: str
    numerator: int | None
    denominator: int | None
    window_days: int
    reported_on: str
    settles_on: str | None
    visible: bool


class VideoSegment(BaseModel):
    segment_report_id: str
    delivery_id: str
    segment_start_ms: int
    segment_end_ms: int
    playbacks_at_start: int
    playbacks_at_end: int
    cta_clicks: int | None
    reported_on: str
    visible: bool


class Delivery(BaseModel):
    delivery_id: str
    scope_id: str
    ad_id: str
    ad_source: Literal["campaign", "peer"]
    delivery_date: str
    impressions: int
    clicks: int
    interactions: int | None
    video_starts: int | None
    spend_usd: float
    in_window: bool
    outcome_reports: list[OutcomeReport] = Field(default_factory=list)
    secondary_reports: list[SecondaryReport] = Field(default_factory=list)
    video_segments: list[VideoSegment] = Field(default_factory=list)


class AdLimit(BaseModel):
    limit_id: str
    scope_id: str
    ad_id: str
    max_spend_usd: float | None
    remaining_capacity: int | None
    effective_on: str
    reported_on: str
    reason: str  # free-text label
    visible: bool
    effective: bool


class ABArm(BaseModel):
    comparison_id: str
    arm_id: str
    delivery_id: str
    assignment_method: str  # free-text label
    changed_element: str  # free-text label
    held_fixed: str  # free-text label
    reported_on: str
    visible: bool


class CaseEvidence(BaseModel):
    case: Case
    brief_path: str | None
    brief_text: str | None
    scopes: list[Scope]  # case scopes first, then peer scopes
    ads: dict[str, Ad]
    deliveries: list[Delivery]
    ad_limits: list[AdLimit]
    ab_arms: list[ABArm]

    def scope(self, scope_id: str) -> Scope:
        return next(s for s in self.scopes if s.scope_id == scope_id)

    def delivery(self, delivery_id: str) -> Delivery:
        return next(d for d in self.deliveries if d.delivery_id == delivery_id)

    def limits_for(self, scope_id: str, ad_id: str) -> list[AdLimit]:
        return [lim for lim in self.ad_limits if lim.scope_id == scope_id and lim.ad_id == ad_id]


# --------------------------------------------------------------------------- gather


_DB: sqlite3.Connection | None = None


def get_db() -> sqlite3.Connection:
    global _DB
    if _DB is None:
        _DB = load_db()
    return _DB


def load_case(case_id: str, db: sqlite3.Connection | None = None) -> Case:
    db = db or get_db()
    for table in ("req", "sreq"):
        row = db.execute(f"select * from {table} where case_id=?", (case_id,)).fetchone()
        if row:
            return Case.from_row(row)
    raise KeyError(case_id)


def gather_candidates(case: Case | str, db: sqlite3.Connection | None = None) -> CaseEvidence:
    """Every record that can bear on the case, flagged against the cutoff."""
    db = db or get_db()
    if isinstance(case, str):
        case = load_case(case, db)
    asof = case.as_of

    scope_rows = db.execute(
        "select * from case_scopes where case_id=? order by scope_id", (case.case_id,)
    ).fetchall()
    case_scope_ids = [r["scope_id"] for r in scope_rows]

    # Campaign ads and peer ads linked to this campaign, plus anything delivered in a case scope.
    ad_rows = {r["ad_id"]: r for r in db.execute(
        "select * from ads where campaign_id=?", (case.campaign_id,))}
    q = ",".join("?" * len(case_scope_ids)) or "''"
    delivery_rows = db.execute(
        f"select * from delivery_report where scope_id in ({q})", case_scope_ids
    ).fetchall()
    peer_ad_ids = [a for a, r in ad_rows.items() if r["ad_source"] == "peer"]
    if peer_ad_ids:
        qp = ",".join("?" * len(peer_ad_ids))
        delivery_rows += db.execute(
            f"select * from delivery_report where ad_id in ({qp}) and scope_id not in ({q})",
            peer_ad_ids + case_scope_ids,
        ).fetchall()
    for d in delivery_rows:
        if d["ad_id"] not in ad_rows:
            ad_rows[d["ad_id"]] = db.execute(
                "select * from ads where ad_id=?", (d["ad_id"],)).fetchone()
    ads = {a: Ad(**{k: r[k] for k in r.keys()}) for a, r in ad_rows.items()}

    peer_scope_ids = sorted({d["scope_id"] for d in delivery_rows} - set(case_scope_ids))
    if peer_scope_ids:
        qs = ",".join("?" * len(peer_scope_ids))
        scope_rows += db.execute(
            f"select * from case_scopes where scope_id in ({qs}) order by scope_id", peer_scope_ids
        ).fetchall()
    scopes = [Scope(**{k: r[k] for k in r.keys()}) for r in scope_rows]

    deliveries = []
    for d in sorted(delivery_rows, key=lambda r: (r["scope_id"], r["ad_id"], r["delivery_date"],
                                                  r["delivery_id"])):
        did = d["delivery_id"]
        outs = [OutcomeReport(**dict(r), visible=r["reported_on"] <= asof) for r in db.execute(
            "select * from outcome_reports where delivery_id=? order by reported_on, report_id",
            (did,))]
        secs = [SecondaryReport(**dict(r), visible=r["reported_on"] <= asof) for r in db.execute(
            "select * from secondary_reports where delivery_id=? order by reported_on, report_id",
            (did,))]
        segs = [VideoSegment(**dict(r), visible=r["reported_on"] <= asof) for r in db.execute(
            "select * from video_segment_metrics where delivery_id=? order by segment_start_ms",
            (did,))]
        deliveries.append(Delivery(
            **dict(d), ad_source=ads[d["ad_id"]].ad_source, in_window=d["delivery_date"] <= asof,
            outcome_reports=outs, secondary_reports=secs, video_segments=segs,
        ))

    limits = [
        AdLimit(**dict(r), visible=r["reported_on"] <= asof, effective=r["effective_on"] <= asof)
        for r in db.execute(
            f"select * from ad_limits where scope_id in ({q}) order by scope_id, ad_id, "
            "effective_on, reported_on, limit_id", case_scope_ids)
    ]

    delivery_ids = [d.delivery_id for d in deliveries]
    arms: list[ABArm] = []
    if delivery_ids:
        qd = ",".join("?" * len(delivery_ids))
        comp_ids = [r[0] for r in db.execute(
            f"select distinct comparison_id from ab_tests where delivery_id in ({qd})",
            delivery_ids)]
        if comp_ids:
            qc = ",".join("?" * len(comp_ids))
            arms = [ABArm(**dict(r), visible=r["reported_on"] <= asof) for r in db.execute(
                f"select * from ab_tests where comparison_id in ({qc}) "
                "order by comparison_id, arm_id, delivery_id", comp_ids)]

    brief_path = brief_index().get(case.campaign_id)
    return CaseEvidence(
        case=case,
        brief_path=str(brief_path) if brief_path else None,
        brief_text=Path(brief_path).read_text(encoding="utf-8") if brief_path else None,
        scopes=scopes, ads=ads, deliveries=deliveries, ad_limits=limits, ab_arms=arms,
    )


# --------------------------------------------------------------------------- default rules


def select_outcome_report(case: Case, d: Delivery, dec: Decisions | None = None
                          ) -> OutcomeReport | None:
    """Latest visible outcome-stage report for the request's success_event, minus exclusions."""
    rows = [r for r in d.outcome_reports
            if r.visible and r.stage == "outcome" and r.event == case.success_event
            and not (dec and dec.excluded("outcome_report", r.report_id))]
    return max(rows, key=lambda r: (r.reported_on, r.report_id), default=None)


def select_secondary_report(case: Case, d: Delivery, dec: Decisions | None = None
                            ) -> SecondaryReport | None:
    """Latest visible report for the request's secondary_metric (matched by name).

    A report under another metric name counts only if a decision keeps it explicitly.
    """
    rows = [r for r in d.secondary_reports
            if r.visible
            and (r.metric == case.secondary_metric
                 or (dec and dec.kept("secondary_report", r.report_id)))
            and not (dec and dec.excluded("secondary_report", r.report_id))]
    return max(rows, key=lambda r: (r.reported_on, r.report_id), default=None)


def select_ad_limit(ev: CaseEvidence, scope_id: str, ad_id: str) -> AdLimit | None:
    """Latest limit that is both reported and in effect by the cutoff."""
    rows = [lim for lim in ev.limits_for(scope_id, ad_id) if lim.visible and lim.effective]
    return max(rows, key=lambda r: (r.effective_on, r.reported_on, r.limit_id), default=None)


def resolve_ad_limit(ev: CaseEvidence, scope_id: str, ad_id: str, dec: Decisions | None
                     ) -> tuple[AdLimit | None, bool]:
    """(limit row that applies, pair blocked?). A decision overrides the default rule."""
    ld = dec.limit_for(scope_id, ad_id) if dec else None
    if ld is None:
        return select_ad_limit(ev, scope_id, ad_id), False
    row = next((x for x in ev.limits_for(scope_id, ad_id) if x.limit_id == ld.limit_id), None)
    return row, ld.blocked


# --------------------------------------------------------------------------- plan


class MetricValue(BaseModel):
    name: str
    value: float | None
    unit: str
    status: Status


class SecondaryValue(MetricValue):
    operator: Literal["<=", ">="]
    limit: float
    meets_limit: bool | None


class PairMetric(BaseModel):
    """Pooled result for one (ad, scope) pair over its in-window deliveries."""
    ad_id: str
    scope_id: str
    eligible: bool
    delivery_ids: list[str]
    spend_usd: float
    qualifying_outcomes: int | None
    primary: MetricValue
    secondary: SecondaryValue
    secondary_numerator: int | None
    secondary_denominator: int | None
    outcome_report_ids: list[str]
    secondary_report_ids: list[str]
    fundable: bool
    blocked_reason: str | None


class Allocation(BaseModel):
    ad_id: str
    scope_id: str
    allocation_usd: float
    rank: int
    rank_value: float
    limit_id: str | None
    binding: Literal["ad_limit", "scope_cap", "budget"]


class PlanStep(BaseModel):
    ad_id: str
    scope_id: str
    action: Literal["funded", "skipped"]
    amount_usd: float = 0
    reason: str


class ProposedTestCheck(BaseModel):
    estimated_cost_usd: float
    available_for_test_usd: float
    fits_budget: bool
    shortfall_usd: float
    result_ready_on: date | None = None
    result_needed_by: date | None = None
    fits_deadline: bool | None = None


class Plan(BaseModel):
    case_id: str
    objective: Objective
    budget_usd: float
    metrics: list[PairMetric]
    allocations: list[Allocation]
    unallocated_budget_usd: float
    steps: list[PlanStep]
    test: ProposedTestCheck | None = None
    decisions: Decisions

    def allocations_json(self) -> list[dict]:
        return [{"ad_variant_id": a.ad_id, "scope": {"scope_id": a.scope_id},
                 "allocation_usd": _clean(a.allocation_usd)} for a in self.allocations]

    def decision_metrics_json(self) -> list[dict]:
        out = []
        for m in self.metrics:
            if not m.eligible:
                continue
            out.append({
                "ad_variant_id": m.ad_id, "scope": {"scope_id": m.scope_id},
                "spend_usd": _clean(m.spend_usd), "qualifying_outcomes": m.qualifying_outcomes,
                "primary": m.primary.model_dump(),
                "secondary": m.secondary.model_dump(),
            })
        return out


def _clean(x: float | None):
    """Whole-dollar floats print as ints, matching the sample plans."""
    if x is None:
        return None
    return int(x) if float(x).is_integer() else round(x, 2)


def _unit_value(case: Case, ad_id: str, dec: Decisions | None) -> float | None:
    """Net value per outcome: per-ad value, else the request's value, minus any incentive."""
    p = dec.params if dec else None
    value = case.outcome_value_usd
    incentive = case.incentive_cost_usd or 0
    if p is not None:
        if ad_id in p.unit_value_by_ad:
            value = p.unit_value_by_ad[ad_id].value
        elif p.outcome_value_usd is not None:
            value = p.outcome_value_usd.value
        if p.incentive_cost_usd is not None:
            incentive = p.incentive_cost_usd.value
    return None if value is None else value - incentive


def _pair_metric(ev: CaseEvidence, scope: Scope, ad_id: str, ds: list[Delivery],
                 dec: Decisions | None) -> PairMetric:
    case = ev.case
    spend = sum(d.spend_usd for d in ds)

    outs = [select_outcome_report(case, d, dec) for d in ds]
    if any(o is None for o in outs):
        outcomes, p_status = None, "unavailable"
    elif any(o.count is None for o in outs):
        outcomes, p_status = None, "pending"
    else:
        outcomes, p_status = sum(o.count for o in outs), "confirmed"

    value: float | None = None
    if outcomes is not None:
        if case.objective == "cost_per_outcome":
            value = round(spend / outcomes, 2) if outcomes else None
        elif case.objective == "net_value":
            unit_value = _unit_value(case, ad_id, dec)
            if unit_value is not None:
                value = round(outcomes * unit_value - spend, 2)
        else:
            value = float(outcomes)
        if value is None:
            p_status = "unavailable"
    overrides = [r.status_override for o in outs if o and dec
                 for r in [dec.record("outcome_report", o.report_id)] if r and r.status_override]
    if overrides and p_status == "confirmed":
        p_status = overrides[0]

    secs = [select_secondary_report(case, d, dec) for d in ds]
    num = den = None
    if any(s is None for s in secs):
        s_value, s_status = None, "unavailable"
    elif any(s.numerator is None for s in secs):
        unsettled = [s for s in secs if s.numerator is None]
        s_value = None
        s_status = "pending" if all(s.settles_on for s in unsettled) else "unavailable"
    else:
        num, den = sum(s.numerator for s in secs), sum(s.denominator for s in secs)
        if den:
            s_value, s_status = round(100 * num / den, 2), "confirmed"
        else:
            s_value, s_status = None, "unavailable"
    lim, op = case.secondary_limit_pct, case.secondary_operator
    meets = None if s_value is None else (s_value <= lim if op == "<=" else s_value >= lim)

    if not scope.eligible:
        blocked = "scope not eligible"
    elif p_status != "confirmed" or value is None:
        blocked = f"primary {p_status}"
    elif meets is None:
        blocked = f"secondary {s_status}"
    elif meets is False:
        blocked = f"secondary {s_value}% fails {op} {lim}%"
    else:
        blocked = None

    return PairMetric(
        ad_id=ad_id, scope_id=scope.scope_id, eligible=bool(scope.eligible),
        delivery_ids=[d.delivery_id for d in ds], spend_usd=spend, qualifying_outcomes=outcomes,
        primary=MetricValue(name=case.objective, value=value,
                            unit=PRIMARY_UNITS[case.objective], status=p_status),
        secondary=SecondaryValue(name=case.secondary_metric, value=s_value, unit="percent",
                                 status=s_status, operator=op, limit=lim, meets_limit=meets),
        secondary_numerator=num, secondary_denominator=den,
        outcome_report_ids=[o.report_id for o in outs if o],
        secondary_report_ids=[s.report_id for s in secs if s],
        fundable=blocked is None, blocked_reason=blocked,
    )


def _rank_value(objective: str, m: PairMetric) -> float:
    """Higher is better."""
    if objective == "cost_per_outcome":
        return -m.primary.value
    if objective == "net_value":
        return m.primary.value / m.spend_usd if m.spend_usd else float("-inf")
    return m.primary.value


def compute_plan(ev: CaseEvidence, decisions: Decisions | None = None) -> Plan:
    """Metrics for every case-scope (ad, scope) pair, then a greedy capped allocation.

    decisions=None applies the default rules; a Decisions object overrides record choices,
    limit choices and question parameters. Only a confirmed primary counts as fundable, so a
    status_override such as partial_window keeps a pair out of the allocation.
    """
    case = ev.case
    dec = decisions
    scopes = case_scope_ids(ev)
    groups: dict[tuple[str, str], list[Delivery]] = defaultdict(list)
    for d in ev.deliveries:
        if (d.in_window and d.ad_source == "campaign" and d.scope_id in scopes
                and not (dec and dec.excluded("delivery", d.delivery_id))):
            groups[(d.scope_id, d.ad_id)].append(d)
    metrics = [_pair_metric(ev, ev.scope(s), a, ds, dec) for (s, a), ds in groups.items()]

    steps = [PlanStep(ad_id=m.ad_id, scope_id=m.scope_id, action="skipped", reason=m.blocked_reason)
             for m in metrics if not m.fundable]
    ranked = sorted((m for m in metrics if m.fundable),
                    key=lambda m: -_rank_value(case.objective, m))  # stable: ties keep data order

    allocations: list[Allocation] = []
    budget_left = case.budget_usd
    scope_left: dict[str, float] = {}
    for m in ranked:
        sc = ev.scope(m.scope_id)
        room = scope_left.setdefault(m.scope_id, sc.max_spend_usd
                                     if sc.max_spend_usd is not None else float("inf"))
        lim, blocked = resolve_ad_limit(ev, m.scope_id, m.ad_id, dec)
        ad_cap = lim.max_spend_usd if lim is not None and lim.max_spend_usd is not None else None
        if blocked:
            ad_cap = 0.0
        caps = {"scope_cap": room, "budget": budget_left}
        if ad_cap is not None:
            caps["ad_limit"] = ad_cap
        binding = min(caps, key=caps.get)
        amount = max(0.0, caps[binding])
        ld = dec.limit_for(m.scope_id, m.ad_id) if dec else None
        if ld is not None and ld.all_or_nothing and ad_cap and amount < ad_cap - 1e-9:
            steps.append(PlanStep(
                ad_id=m.ad_id, scope_id=m.scope_id, action="skipped",
                reason=f"indivisible {money_str(ad_cap)} booking does not fit the "
                       f"{money_str(amount)} available"))
            continue
        if amount <= 0:
            why = {"ad_limit": "pair blocked by decision" if blocked
                   else f"ad limit {lim.limit_id if lim else ''} is $0",
                   "scope_cap": "scope cap already used", "budget": "budget used up"}[binding]
            steps.append(PlanStep(ad_id=m.ad_id, scope_id=m.scope_id, action="skipped", reason=why))
            continue
        allocations.append(Allocation(
            ad_id=m.ad_id, scope_id=m.scope_id, allocation_usd=amount, rank=len(allocations) + 1,
            rank_value=_rank_value(case.objective, m), limit_id=lim.limit_id if lim else None,
            binding=binding,
        ))
        steps.append(PlanStep(ad_id=m.ad_id, scope_id=m.scope_id, action="funded",
                              amount_usd=amount,
                              reason=f"rank {len(allocations)}, bound by {binding}"))
        budget_left -= amount
        scope_left[m.scope_id] -= amount

    return Plan(case_id=case.case_id, objective=case.objective, budget_usd=case.budget_usd,
                metrics=metrics, allocations=allocations, unallocated_budget_usd=budget_left,
                steps=steps, test=check_proposed_test(case, budget_left, dec),
                decisions=dec or Decisions(case_id=case.case_id))


def check_proposed_test(case: Case, unallocated: float, dec: Decisions | None
                        ) -> ProposedTestCheck | None:
    """Cost of every arm plus fees against the budget left after rollout; timing if dated."""
    p = dec.params if dec else None
    if p is None or p.test_price_per_arm_usd is None:
        return None
    fees = p.test_fees_usd.value if p.test_fees_usd else 0
    cost = p.test_arms * p.test_price_per_arm_usd.value + fees
    ready = None
    if p.test_delivery_days is not None and p.test_reporting_days is not None:
        start = p.test_start_on or date.fromisoformat(case.as_of)
        ready = start + timedelta(days=p.test_delivery_days + p.test_reporting_days)
    return ProposedTestCheck(
        estimated_cost_usd=cost, available_for_test_usd=unallocated,
        fits_budget=cost <= unallocated + 1e-9, shortfall_usd=max(0.0, cost - unallocated),
        result_ready_on=ready, result_needed_by=p.result_needed_by,
        fits_deadline=(ready <= p.result_needed_by) if ready and p.result_needed_by else None,
    )


def delivery_metric(ev: CaseEvidence, delivery_id: str, dec: Decisions | None = None
                    ) -> PairMetric | None:
    """Metrics for one delivery on its own (e.g. one A/B arm); None if it was not gathered."""
    d = next((x for x in ev.deliveries if x.delivery_id == delivery_id), None)
    if d is None:
        return None
    return _pair_metric(ev, ev.scope(d.scope_id), d.ad_id, [d], dec)


def money_str(x: float) -> str:
    return f"${int(x)}" if float(x).is_integer() else f"${x:.2f}"


def case_scope_ids(ev: CaseEvidence) -> set[str]:
    return {s.scope_id for s in ev.scopes if s.case_id == ev.case.case_id}
