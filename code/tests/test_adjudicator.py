"""Adjudicator contract: defaults equal the rules, overrides change the plan, bad input fails."""
import pytest

from agent.adjudicator import (
    Decisions, LimitDecision, QuestionParams, Quoted, RecordDecision, default_decisions,
    find_ambiguities, validate_decisions,
)
from agent.engine import compute_plan, gather_candidates, get_db
from repro import check_samples


@pytest.fixture(scope="module")
def db():
    return get_db()


def test_default_decisions_keep_samples_37_of_37(db):
    results = check_samples(db, decisions_for=default_decisions)
    assert [r["case_id"] for r in results if not r["ok"]] == []
    assert len(results) == 37


def test_default_decisions_equal_rules_and_validate_on_scored_cases(db):
    for (cid,) in db.execute("select case_id from req").fetchall():
        ev = gather_candidates(cid, db)
        dec = default_decisions(ev)
        assert validate_decisions(ev, dec) == [], cid
        if any(ld.all_or_nothing for ld in dec.limits):
            continue  # indivisible bookings: a default rule the bare engine does not apply
        rules = compute_plan(ev).model_dump(exclude={"decisions"})
        assert compute_plan(ev, dec).model_dump(exclude={"decisions"}) == rules, cid


def test_indivisible_booking_is_all_or_nothing_by_default(db):
    ev = gather_candidates("case_586", db)
    dec = default_decisions(ev)
    assert [ld.limit_id for ld in dec.limits if ld.all_or_nothing] == ["ad-limit_728", "ad-limit_730"]
    plan = compute_plan(ev, dec)
    # $139 signed block for ad_75 cannot be booked partially with the $82 left
    assert [(a.ad_id, a.allocation_usd) for a in plan.allocations] == [("ad_76", 73)]


def test_ambiguities_only_use_visible_records(db):
    ev = gather_candidates("case_01", db)
    ids = {rid for a in find_ambiguities(ev) for rid in a.record_ids}
    assert "secondary-report_05" not in ids  # reported 2026-06-08, after as_of


def test_limit_decision_blocks_pair(db):
    ev = gather_candidates("case_01", db)
    dec = default_decisions(ev)
    dec.limits = [LimitDecision(scope_id="scope_110", ad_id="ad_12", limit_id="ad-limit_01",
                                blocked=True, reason="test: placement withdrawn")]
    plan = compute_plan(ev, dec)
    assert [(a.ad_id, a.scope_id) for a in plan.allocations] == [("ad_13", "scope_29")]
    assert plan.unallocated_budget_usd == 70  # Boston video still fails the uninstall limit


def test_record_exclusion_makes_metric_unavailable(db):
    ev = gather_candidates("case_02", db)
    dec = Decisions(case_id="case_02", source="adjudicator", records=[RecordDecision(
        record_type="outcome_report", record_id="outcome-report_12", action="exclude",
        reason="test")])
    m = next(m for m in compute_plan(ev, dec).metrics
             if (m.ad_id, m.scope_id) == ("ad_05", "scope_54"))
    assert m.primary.status == "unavailable" and not m.fundable


@pytest.mark.parametrize("case_id,available,fits,shortfall", [
    ("case_636", 60, True, 0), ("case_637", 30, False, 20)])
def test_proposed_test_cost_against_balance(db, case_id, available, fits, shortfall):
    ev = gather_candidates(case_id, db)
    dec = default_decisions(ev)
    dec.params.test_price_per_arm_usd = Quoted(value=25, quote="$25 of media for each arm")
    t = compute_plan(ev, dec).test
    assert (t.estimated_cost_usd, t.available_for_test_usd, t.fits_budget, t.shortfall_usd) == (
        50, available, fits, shortfall)


def test_validation_refuses_future_and_foreign_records(db):
    ev = gather_candidates("case_01", db)
    dec = Decisions(
        case_id="case_01",
        records=[RecordDecision(record_type="secondary_report", record_id="secondary-report_05",
                                action="keep", reason="peek")],
        limits=[LimitDecision(scope_id="scope_110", ad_id="ad_12", limit_id="ad-limit_15",
                              reason="wrong pair")],
        params=QuestionParams(test_arms=1),
    )
    errors = validate_decisions(ev, dec)
    assert any("secondary-report_05" in e and "after as_of" in e for e in errors)
    assert any("ad-limit_15" in e for e in errors)
    assert any("two arms" in e for e in errors)
