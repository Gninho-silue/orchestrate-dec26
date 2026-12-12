"""LLM adjudicator wiring, offline: a fake responder stands in for the provider."""
import pytest

from agent.adjudicate import TOOL_NAME, adjudicate, build_prompt
from agent.adjudicator import find_ambiguities
from agent.config import Settings
from agent.engine import compute_plan, gather_candidates, get_db
from agent.llm import ChatResponse, LLMClient, ToolCall
from agent.run_log import NullLog


@pytest.fixture(scope="module")
def db():
    return get_db()


def _client(args=None, fail=False):
    def responder(system, messages, tools, force_tool):
        if fail:
            raise ValueError("provider down")
        return ChatResponse("", [ToolCall("c1", TOOL_NAME, args)], 100, 20)
    return LLMClient(Settings(max_retries=0), NullLog(), responder=responder)


def test_prompt_holds_only_ambiguous_records(db):
    ev = gather_candidates("case_01", db)
    amb = find_ambiguities(ev)
    prompt = build_prompt(ev, amb)
    assert "ad-limit_01" in prompt and "delivery_01" not in prompt
    assert "secondary-report_05" not in prompt  # reported after as_of


def test_valid_limit_decision_is_applied(db):
    ev = gather_candidates("case_01", db)
    args = {"limits": [{"scope_id": "scope_110", "ad_id": "ad_12", "limit_id": "ad-limit_01",
                        "blocked": True, "reason": "test", "confidence": 0.9}]}
    dec = adjudicate(ev, find_ambiguities(ev), _client(args))
    assert dec.source == "adjudicator" and dec.limit_for("scope_110", "ad_12").blocked
    assert compute_plan(ev, dec).unallocated_budget_usd == 70


def test_out_of_scope_and_low_confidence_decisions_are_dropped(db):
    ev = gather_candidates("case_01", db)
    args = {"records": [{"record_type": "outcome_report", "record_id": "outcome-report_02",
                         "action": "exclude", "reason": "not ambiguous"}],
            "limits": [{"scope_id": "scope_110", "ad_id": "ad_12", "limit_id": None,
                        "reason": "unsure", "confidence": 0.2}]}
    dec = adjudicate(ev, find_ambiguities(ev), _client(args))
    assert not dec.records and dec.limit_for("scope_110", "ad_12").limit_id == "ad-limit_01"
    assert any("not an ambiguous record" in f for f in dec.flags)
    assert any("confidence 0.2" in f for f in dec.flags)


def test_unquoted_param_is_dropped_alone(db):
    ev = gather_candidates("case_636", db)
    args = {"params": {"test_price_per_arm_usd": {"value": 30, "quote": "thirty dollars an arm"}}}
    dec = adjudicate(ev, find_ambiguities(ev), _client(args))
    assert dec.source == "adjudicator" and dec.params.test_price_per_arm_usd is None
    assert any("not found verbatim" in f for f in dec.flags)


def test_foreign_limit_row_falls_back_to_defaults(db):
    ev = gather_candidates("case_01", db)
    args = {"limits": [{"scope_id": "scope_110", "ad_id": "ad_12", "limit_id": "ad-limit_15",
                        "reason": "wrong pair", "confidence": 0.9}]}
    dec = adjudicate(ev, find_ambiguities(ev), _client(args))
    assert dec.source == "default_rules"
    assert any(f.startswith("fallback: invalid decisions") for f in dec.flags)


def test_value_is_read_from_quote_when_missing(db):
    ev = gather_candidates("case_637", db)
    args = {"params": {"test_price_per_arm_usd": {"quote": "$25-per-arm minimum"}}}
    dec = adjudicate(ev, find_ambiguities(ev), _client(args))
    t = compute_plan(ev, dec).test
    assert (t.estimated_cost_usd, t.fits_budget, t.shortfall_usd) == (50, False, 20)


def test_quoted_param_from_question_is_kept(db):
    ev = gather_candidates("case_636", db)
    args = {"params": {"test_price_per_arm_usd": {"value": 25,
                                                  "quote": "$25 of media for each arm"}}}
    dec = adjudicate(ev, find_ambiguities(ev), _client(args))
    assert dec.params.test_price_per_arm_usd.value == 25
    assert compute_plan(ev, dec).test.fits_budget is True


def test_provider_failure_falls_back(db):
    ev = gather_candidates("case_01", db)
    dec = adjudicate(ev, find_ambiguities(ev), _client(fail=True))
    assert dec.source == "default_rules"
    assert any(f.startswith("fallback: model call failed") for f in dec.flags)


def test_pending_rows_cannot_be_excluded_case_58(db):
    ev = gather_candidates("case_58", db)
    # The model's real case_58 answer: exclude both pending rows.
    args = {"records": [{"record_type": "outcome_report", "record_id": rid, "action": "exclude",
                         "reason": "Migration reconciliation pending", "confidence": 0.99}
                        for rid in ("outcome-report_5213", "outcome-report_5215")]}
    dec = adjudicate(ev, find_ambiguities(ev), _client(args))
    assert dec.source == "adjudicator" and not dec.excluded("outcome_report", "outcome-report_5213")
    assert sum("stays pending" in f for f in dec.flags) == 2
    m = next(m for m in compute_plan(ev, dec).metrics if "delivery_698" in m.delivery_ids)
    assert m.primary.status == "pending" and m.primary.value is None


def test_validation_refuses_excluding_a_pending_row(db):
    from agent.adjudicator import Decisions, RecordDecision, validate_decisions
    ev = gather_candidates("case_58", db)
    dec = Decisions(case_id="case_58", records=[RecordDecision(
        record_type="outcome_report", record_id="outcome-report_5213", action="exclude",
        reason="x")])
    assert any("pending" in e for e in validate_decisions(ev, dec))


def test_settled_superseded_row_can_still_be_excluded(db):
    from agent.adjudicator import default_decisions
    ev = gather_candidates("case_43", db)  # 1642 settled 03-23, before as_of 03-24
    assert default_decisions(ev).excluded("outcome_report", "outcome-report_1642")
