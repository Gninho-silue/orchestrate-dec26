"""Adjudicator contract: the decisions a model may make about a case, and nothing else.

The engine computes every number. The adjudicator only answers the questions the
rules cannot settle from structure alone:

  * per ambiguous record: keep or exclude it, and why (e.g. a "Dashboard placeholder"
    outcome row, a revised count, a secondary report under another metric name)
  * per (scope, ad) pair with competing limits: which ad_limits row applies, or none,
    and whether the pair is blocked (e.g. "indivisible booking", zero capacity)
  * parameters parsed from the question text: unit values, test prices, fees, dates

No LLM is called here yet. default_decisions() writes the current rules
(DATA_NOTES.md) as an explicit Decisions object, so compute_plan(ev, default_decisions(ev))
gives exactly the same plan as compute_plan(ev). validate_decisions() is the
guardrail any model answer must pass before the engine uses it.
"""
from __future__ import annotations

import re
from collections import defaultdict
from datetime import date
from typing import TYPE_CHECKING, Literal

from pydantic import BaseModel, Field, field_validator, model_validator

if TYPE_CHECKING:
    from .engine import CaseEvidence

AmbiguityKind = Literal[
    "outcome_label",              # outcome row carries a measurement_definition label
    "revised_outcome",            # several visible outcome rows for one delivery and event
    "secondary_metric_mismatch",  # secondary row under a metric name other than the request's
    "ad_limit_choice",            # several limit rows, a future-effective row, or a capacity count
    "pooled_deliveries",          # several in-window deliveries for one (scope, ad) pair
    "missing_unit_value",         # net_value request without outcome_value_usd
    "test_terms",                 # question asks for a test and prices/dates appear in the text
]
RecordType = Literal["outcome_report", "secondary_report", "delivery"]
OverrideStatus = Literal["partial_window", "projected", "pending", "unavailable"]


class Ambiguity(BaseModel):
    """One question for the adjudicator, with what the default rules would do."""
    ambiguity_id: str
    kind: AmbiguityKind
    record_ids: list[str]
    scope_id: str | None = None
    ad_id: str | None = None
    delivery_id: str | None = None
    labels: list[str] = Field(default_factory=list, description="Free text the decision hinges on")
    default: str = Field(description="What the deterministic rules do without a decision")


class RecordDecision(BaseModel):
    record_type: RecordType
    record_id: str
    action: Literal["keep", "exclude"]
    status_override: OverrideStatus | None = Field(
        None, description="Status to report when the kept record does not settle the metric")
    reason: str
    confidence: float = Field(1.0, ge=0, le=1)


class LimitDecision(BaseModel):
    scope_id: str
    ad_id: str
    limit_id: str | None = Field(description="The ad_limits row that applies; None means no ad cap")
    blocked: bool = Field(False, description="True if the pair cannot be booked at all")
    all_or_nothing: bool = Field(
        False, description="True for an indivisible booking: fund the full limit amount or nothing")
    reason: str
    confidence: float = Field(1.0, ge=0, le=1)


class Quoted(BaseModel):
    """A value read from the question or an ad-limit note, with the exact words it came from."""
    value: float
    quote: str = Field(description="Verbatim span from the question or the note, copied exactly")
    source_id: str | None = Field(
        None, description="ad-limit id when the quote comes from a note; null for the question")

    @model_validator(mode="before")
    @classmethod
    def _lenient(cls, data):
        """Accept a bare quote string, and read `value` from the quote when it has one number."""
        if isinstance(data, str):
            data = {"quote": data}
        if (isinstance(data, dict) and data.get("value") is None
                and isinstance(data.get("quote"), str)):
            nums = re.findall(r"\d+(?:,\d{3})*(?:\.\d+)?", data["quote"])
            if len(nums) == 1:
                data = {**data, "value": float(nums[0].replace(",", ""))}
        return data


class QuestionParams(BaseModel):
    outcome_value_usd: Quoted | None = None
    incentive_cost_usd: Quoted | None = None
    unit_value_by_ad: dict[str, Quoted] = Field(
        default_factory=dict, description="Per-ad signed contribution, when the question gives one")
    test_price_per_arm_usd: Quoted | None = None
    test_arms: int = 2
    test_fees_usd: Quoted | None = None
    test_min_sample_per_arm: Quoted | None = None
    test_available_sample_per_arm: Quoted | None = None
    test_start_on: date | None = None
    test_delivery_days: int | None = None
    test_reporting_days: int | None = None
    result_needed_by: date | None = None
    test_terms_quote: str | None = Field(
        None, description="Verbatim span stating the test dates or durations, if any")

    @field_validator("test_terms_quote", mode="before")
    @classmethod
    def _quote_text(cls, v):
        return v.get("quote") if isinstance(v, dict) else v


class Decisions(BaseModel):
    case_id: str
    source: Literal["default_rules", "adjudicator"] = "default_rules"
    records: list[RecordDecision] = Field(default_factory=list)
    limits: list[LimitDecision] = Field(default_factory=list)
    params: QuestionParams = Field(default_factory=QuestionParams)
    flags: list[str] = Field(default_factory=list, description="Fallbacks and dropped decisions")

    def record(self, record_type: RecordType, record_id: str) -> RecordDecision | None:
        return next((r for r in self.records
                     if r.record_type == record_type and r.record_id == record_id), None)

    def excluded(self, record_type: RecordType, record_id: str) -> bool:
        r = self.record(record_type, record_id)
        return r is not None and r.action == "exclude"

    def kept(self, record_type: RecordType, record_id: str) -> bool:
        r = self.record(record_type, record_id)
        return r is not None and r.action == "keep"

    def limit_for(self, scope_id: str, ad_id: str) -> LimitDecision | None:
        return next((lim for lim in self.limits
                     if lim.scope_id == scope_id and lim.ad_id == ad_id), None)


# --------------------------------------------------------------------------- questions


def find_ambiguities(ev: CaseEvidence) -> list[Ambiguity]:
    """Records the rules cannot settle by structure. Uses only what is visible at as_of."""
    from .engine import case_scope_ids

    case = ev.case
    scopes = case_scope_ids(ev)
    out: list[Ambiguity] = []
    pairs: dict[tuple[str, str], list[str]] = defaultdict(list)

    for d in ev.deliveries:
        if d.scope_id not in scopes or not d.in_window or d.ad_source != "campaign":
            continue
        pairs[(d.scope_id, d.ad_id)].append(d.delivery_id)
        outs = [o for o in d.outcome_reports
                if o.visible and o.stage == "outcome" and o.event == case.success_event]
        for o in outs:
            if o.measurement_definition:
                out.append(Ambiguity(
                    ambiguity_id=f"outcome_label:{o.report_id}", kind="outcome_label",
                    record_ids=[o.report_id], scope_id=d.scope_id, ad_id=d.ad_id,
                    delivery_id=d.delivery_id, labels=[o.measurement_definition],
                    default="keep; the latest visible outcome row is used"))
        if len(outs) > 1:
            out.append(Ambiguity(
                ambiguity_id=f"revised_outcome:{d.delivery_id}", kind="revised_outcome",
                record_ids=[o.report_id for o in outs], scope_id=d.scope_id, ad_id=d.ad_id,
                delivery_id=d.delivery_id,
                labels=[f"{o.report_id} {o.reported_on} count={o.count} settles_on={o.settles_on}: "
                        f"{o.measurement_definition or ''}".strip() for o in outs],
                default="use the latest, "
                        f"{max(outs, key=lambda o: (o.reported_on, o.report_id)).report_id}"))
        for s in d.secondary_reports:
            if s.visible and s.metric != case.secondary_metric:
                out.append(Ambiguity(
                    ambiguity_id=f"secondary_metric_mismatch:{s.report_id}",
                    kind="secondary_metric_mismatch", record_ids=[s.report_id],
                    scope_id=d.scope_id, ad_id=d.ad_id, delivery_id=d.delivery_id,
                    labels=[f"report metric {s.metric!r} vs request {case.secondary_metric!r}"],
                    default="exclude; the secondary is unavailable without a same-name report"))

    for (scope_id, ad_id), dids in pairs.items():
        if len(dids) > 1:
            out.append(Ambiguity(
                ambiguity_id=f"pooled_deliveries:{scope_id}:{ad_id}", kind="pooled_deliveries",
                record_ids=dids, scope_id=scope_id, ad_id=ad_id,
                default="pool spend, outcomes and secondary counts across all of them"))
        limits = [lim for lim in ev.limits_for(scope_id, ad_id) if lim.visible]
        if len(limits) > 1 or any(not lim.effective or lim.remaining_capacity is not None
                                  for lim in limits):
            out.append(Ambiguity(
                ambiguity_id=f"ad_limit_choice:{scope_id}:{ad_id}", kind="ad_limit_choice",
                record_ids=[lim.limit_id for lim in limits], scope_id=scope_id, ad_id=ad_id,
                labels=[f"{lim.limit_id} ${lim.max_spend_usd} capacity={lim.remaining_capacity} "
                        f"effective {lim.effective_on} reported {lim.reported_on}: {lim.reason}"
                        for lim in limits],
                default="latest row reported and in effect by as_of; "
                        "its max_spend_usd caps the pair"))

    notes = test_notes(ev)
    if TEST_WORDS.search(case.question) and (MONEY.search(case.question) or notes):
        out.append(Ambiguity(
            ambiguity_id="test_terms", kind="test_terms", record_ids=[n.limit_id for n in notes],
            labels=[f"{n.limit_id}: {n.reason}" for n in notes],
            default="no test price, fee, sample or timing fields"))

    if case.objective == "net_value" and case.outcome_value_usd is None:
        out.append(Ambiguity(
            ambiguity_id="missing_unit_value", kind="missing_unit_value", record_ids=[],
            labels=[case.question],
            default="net value unavailable; no pair is fundable"))
    return out


TEST_WORDS = re.compile(r"\b(test|a/b|experiment|arm)s?\b", re.IGNORECASE)
MONEY = re.compile(r"\$\s?\d")
_TEST_NOTE = re.compile(r"per[- ]arm|each arm|\barms?\b|setup|fee|readout|experiment|\btest\b|"
                        r"days? after|allow .* days|start ", re.IGNORECASE)


def test_notes(ev: CaseEvidence):
    """Visible ad-limit notes in case scopes that state test prices, fees, samples or dates."""
    from .engine import case_scope_ids

    scopes = case_scope_ids(ev)
    seen, out = set(), []
    for lim in ev.ad_limits:
        if (lim.visible and lim.scope_id in scopes and _TEST_NOTE.search(lim.reason)
                and lim.reason not in seen):
            seen.add(lim.reason)
            out.append(lim)
    return out


# --------------------------------------------------------------------------- defaults


def default_decisions(ev: CaseEvidence) -> Decisions:
    """The current rules written out as explicit decisions."""
    from .engine import case_scope_ids, select_ad_limit, select_outcome_report

    case = ev.case
    dec = Decisions(case_id=case.case_id)
    scopes = case_scope_ids(ev)

    for amb in find_ambiguities(ev):
        if amb.kind == "revised_outcome":
            chosen = select_outcome_report(case, ev.delivery(amb.delivery_id))
            for rid in amb.record_ids:
                if rid != chosen.report_id and not is_pending(ev, "outcome_report", rid):
                    dec.records.append(RecordDecision(
                        record_type="outcome_report", record_id=rid, action="exclude",
                        reason=f"superseded by later visible report {chosen.report_id}"))
        elif amb.kind == "secondary_metric_mismatch":
            dec.records.append(RecordDecision(
                record_type="secondary_report", record_id=amb.record_ids[0], action="exclude",
                reason=amb.labels[0]))

    seen: set[tuple[str, str]] = set()
    for d in ev.deliveries:
        key = (d.scope_id, d.ad_id)
        if d.scope_id not in scopes or key in seen or not ev.limits_for(*key):
            continue
        seen.add(key)
        lim = select_ad_limit(ev, *key)
        dec.limits.append(LimitDecision(
            scope_id=d.scope_id, ad_id=d.ad_id, limit_id=lim.limit_id if lim else None,
            reason="latest limit reported and in effect by as_of" if lim
            else "no limit reported and in effect by as_of"))

    enforce_indivisible(ev, dec)
    if case.outcome_value_usd is not None:
        dec.params.outcome_value_usd = Quoted(value=case.outcome_value_usd,
                                              quote="request column outcome_value_usd")
    if case.incentive_cost_usd is not None:
        dec.params.incentive_cost_usd = Quoted(value=case.incentive_cost_usd,
                                               quote="request column incentive_cost_usd")
    return dec


INDIVISIBLE = re.compile(r"no partial placement|indivisible booking", re.I)


def enforce_indivisible(ev: CaseEvidence, dec: Decisions) -> Decisions:
    """A limit row whose note says the booking is indivisible is all-or-nothing, always.

    This is not a judgment call, so code applies it to default and adjudicated decisions alike.
    """
    notes = {lim.limit_id: lim.reason or "" for lim in ev.ad_limits}
    for ld in dec.limits:
        if ld.limit_id and INDIVISIBLE.search(notes.get(ld.limit_id, "")) \
                and not ld.all_or_nothing:
            ld.all_or_nothing = True
            if dec.source == "adjudicator":
                dec.flags.append(f"note: {ld.limit_id} is an indivisible booking; "
                                 f"all_or_nothing set by code")
    return dec


# --------------------------------------------------------------------------- guardrail


def is_pending(ev: CaseEvidence, record_type: str, record_id: str) -> bool:
    """A visible report with no value yet that settles after as_of: it must stay pending."""
    for d in ev.deliveries:
        rows = (d.outcome_reports if record_type == "outcome_report"
                else d.secondary_reports if record_type == "secondary_report" else [])
        for r in rows:
            if r.report_id == record_id:
                value = r.count if record_type == "outcome_report" else r.numerator
                return (r.visible and value is None and r.settles_on is not None
                        and r.settles_on > ev.case.as_of)
    return False


def validate_decisions(ev: CaseEvidence, dec: Decisions) -> list[str]:
    """Errors that make a decision set unusable. Empty list = safe to apply."""
    from .engine import case_scope_ids

    errors: list[str] = []
    if dec.case_id != ev.case.case_id:
        errors.append(f"case_id {dec.case_id} does not match {ev.case.case_id}")
    scopes = case_scope_ids(ev)
    outs = {o.report_id: o for d in ev.deliveries for o in d.outcome_reports}
    secs = {s.report_id: s for d in ev.deliveries for s in d.secondary_reports}
    dels = {d.delivery_id: d for d in ev.deliveries}
    for r in dec.records:
        table = {"outcome_report": outs, "secondary_report": secs, "delivery": dels}[r.record_type]
        rec = table.get(r.record_id)
        if rec is None:
            errors.append(f"{r.record_type} {r.record_id} is not in this case's evidence")
        elif r.record_type != "delivery" and not rec.visible:
            errors.append(f"{r.record_id} is reported after as_of and cannot be used")
        elif r.record_type == "delivery" and not rec.in_window:
            errors.append(f"{r.record_id} was delivered after as_of")
        elif r.action == "exclude" and is_pending(ev, r.record_type, r.record_id):
            errors.append(f"{r.record_id} is pending (settles after as_of) and cannot be excluded")
    for lim in dec.limits:
        if lim.scope_id not in scopes:
            errors.append(f"limit decision for {lim.scope_id}, which is not a case scope")
        if lim.limit_id is None:
            continue
        row = next((x for x in ev.limits_for(lim.scope_id, lim.ad_id)
                    if x.limit_id == lim.limit_id), None)
        if row is None:
            errors.append(f"{lim.limit_id} does not belong to {lim.scope_id}/{lim.ad_id}")
        elif not row.visible:
            errors.append(f"{lim.limit_id} is reported after as_of and cannot be used")
    p = dec.params
    for name in ("outcome_value_usd", "incentive_cost_usd", "test_price_per_arm_usd",
                 "test_fees_usd"):
        q = getattr(p, name)
        if q is not None and q.value < 0:
            errors.append(f"{name} is negative")
    for ad_id in p.unit_value_by_ad:
        if ad_id not in ev.ads:
            errors.append(f"unit value given for unknown ad {ad_id}")
    if p.test_arms < 2:
        errors.append("a test needs at least two arms")
    sources = _quote_sources(ev)
    quoted = [(n, getattr(p, n)) for n in ("outcome_value_usd", "incentive_cost_usd",
                                           "test_price_per_arm_usd", "test_fees_usd",
                                           "test_min_sample_per_arm",
                                           "test_available_sample_per_arm")]
    quoted += [(f"unit_value_by_ad[{a}]", q) for a, q in p.unit_value_by_ad.items()]
    for name, q in quoted:
        if q is None or q.quote.startswith("request column"):
            continue
        if not any(_norm(q.quote) in src for src in sources):
            errors.append(f"{name} quote {q.quote!r} is not in the question or a visible note")
    if p.test_terms_quote and not any(_norm(p.test_terms_quote) in src for src in sources):
        errors.append(f"test_terms_quote {p.test_terms_quote!r} is not in the source text")
    return errors


def quote_found(ev: CaseEvidence, quote: str) -> bool:
    """True if the quote appears verbatim (modulo spacing, quotes, dashes, case) in a source."""
    q = _norm(quote)
    return bool(q) and any(q in src for src in _quote_sources(ev))


def _norm(text: str) -> str:
    text = text.replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"')
    text = text.replace("\u201d", '"').replace("\u2013", "-").replace("\u2014", "-")
    return re.sub(r"\s+", " ", text).strip().lower()


def _quote_sources(ev: CaseEvidence) -> list[str]:
    """Texts a quote may come from: the question and every visible ad-limit note."""
    return [_norm(ev.case.question)] + [_norm(lim.reason) for lim in ev.ad_limits if lim.visible]
