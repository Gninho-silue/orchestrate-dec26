"""Engine behaviour on the hand-traced cases in DATA_NOTES.md."""
import pytest

from agent.engine import compute_plan, gather_candidates, get_db


@pytest.fixture(scope="module")
def db():
    return get_db()


def test_gather_flags_ineligible_scope_and_cutoff(db):
    ev = gather_candidates("case_02", db)
    assert ev.brief_path and ev.brief_path.endswith("ikea.md")
    assert ev.scope("scope_35").eligible is False
    d20 = ev.delivery("delivery_20")
    assert (d20.scope_id, d20.ad_id) == ("scope_35", "ad_03")
    # secondary-report_20 (2026-01-18) lands after as_of 2026-01-17
    sec = {s.report_id: s for s in ev.delivery("delivery_17").secondary_reports}
    assert sec["secondary-report_19"].visible and sec["secondary-report_19"].settles_on
    assert not sec["secondary-report_20"].visible


def test_gather_includes_ab_arms_segments_limits_and_peers(db):
    ev = gather_candidates("case_01", db)
    assert {(a.comparison_id, a.arm_id, a.delivery_id) for a in ev.ab_arms} == {
        ("ab-test_01", "arm_01", "delivery_01"), ("ab-test_01", "arm_02", "delivery_02")}
    segs = ev.delivery("delivery_03").video_segments
    assert [s.segment_report_id for s in segs][:2] == ["video-segment_01", "video-segment_02"]
    assert [lim.limit_id for lim in ev.ad_limits] == ["ad-limit_01"]
    assert ev.ads["ad_17"].ad_source == "peer"


def test_plan_case_01_ab_and_ad_limit(db):
    plan = compute_plan(gather_candidates("case_01", db))
    assert plan.allocations_json() == [
        {"ad_variant_id": "ad_13", "scope": {"scope_id": "scope_29"}, "allocation_usd": 110},
        {"ad_variant_id": "ad_12", "scope": {"scope_id": "scope_110"}, "allocation_usd": 55},
    ]
    assert plan.unallocated_budget_usd == 15
    boston_text = next(a for a in plan.allocations if a.scope_id == "scope_110")
    assert (boston_text.limit_id, boston_text.binding) == ("ad-limit_01", "ad_limit")
    pend = next(m for m in plan.metrics if (m.ad_id, m.scope_id) == ("ad_12", "scope_29"))
    assert pend.secondary.status == "pending" and pend.secondary.meets_limit is None
    assert not pend.fundable


def test_plan_case_12_ranks_net_value_per_dollar(db):
    plan = compute_plan(gather_candidates("case_12", db))
    assert [(a.scope_id, a.allocation_usd) for a in plan.allocations] == [
        ("scope_101", 75), ("scope_46", 50)]
    m = next(m for m in plan.metrics if (m.ad_id, m.scope_id) == ("ad_51", "scope_46"))
    assert m.primary.value == 436 and m.secondary.meets_limit is False


def test_all_scored_cases_compute(db):
    rows = db.execute("select case_id from req").fetchall()
    assert len(rows) == 500
    for (cid,) in rows:
        plan = compute_plan(gather_candidates(cid, db))
        spent = sum(a.allocation_usd for a in plan.allocations)
        assert abs(spent + plan.unallocated_budget_usd - plan.budget_usd) < 1e-6
        assert plan.unallocated_budget_usd >= -1e-9
