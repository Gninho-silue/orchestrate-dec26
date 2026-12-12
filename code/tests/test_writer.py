"""Writer checks, offline: the model writes text, code owns every number and id."""
import json

import pytest

from agent.adjudicator import default_decisions
from agent.baseline import build_row
from agent.engine import compute_plan, gather_candidates, get_db
from agent.writer import (
    CompletedText, CreativeRec, ProposedText, WriterOutput, allowed_numbers, assemble,
    build_facts, unknown_numbers,
)


@pytest.fixture(scope="module")
def case01():
    db = get_db()
    ev = gather_candidates("case_01", db)
    dec = default_decisions(ev)
    row, plan = build_row(ev, dec)
    return ev, plan, dec, row, build_facts(ev, plan, dec)


def test_facts_hold_engine_numbers_only(case01):
    ev, plan, dec, row, facts = case01
    assert [a["allocation_usd"] for a in facts["allocations"]] == [110, 55]
    comp = facts["completed_comparisons"][0]
    assert comp["comparison_id"] == "ab-test_01"
    assert {a["arm_id"]: a["primary"]["value"] for a in comp["arms"]} == {"arm_01": 6.0,
                                                                         "arm_02": 9.0}
    assert any(s["window"] == "00:03–00:04" for s in facts["video_segments"])


def test_invented_numbers_are_caught(case01):
    allowed = allowed_numbers(case01[4])
    assert unknown_numbers("Video cost $6 per order and 12% uninstalls.", allowed) == []
    assert unknown_numbers("A 47.5% lift.", allowed) == ["47.5"]


def test_assemble_keeps_code_owned_fields_and_drops_bad_text(case01):
    ev, plan, dec, row, facts = case01
    out = WriterOutput(
        creative_recommendations=[
            CreativeRec(ad_variant_id="ad_13", element="video opening",
                        proposed_change="Open with the phone shot.", reference="00:03–00:04",
                        reason="36 CTA clicks from 690 starts.", source_id="video-segment_02"),
            CreativeRec(ad_variant_id="ad_13", element="video opening",
                        proposed_change="Open at 00:09.", reference="00:09–00:12",
                        reason="Made up window.", source_id="video-segment_02")],
        completed_comparisons=[
            CompletedText(comparison_id="ab-test_01", varied=["video versus text"],
                          held_fixed=["copy", "CTA"],
                          finding="Video cost $6 with 12% uninstalls; text $9 with 4%."),
            CompletedText(comparison_id="ab-test_99", varied=["x"], held_fixed=["y"],
                          finding="Not a real test.")],
        proposed_tests=[ProposedText(arms=["current", "phone shot first"], varied=["opening"],
                                     held_fixed=["Seattle audience"],
                                     decision_rule="Switch if cost per order falls and "
                                                   "uninstalls stay at or below 10%.")],
        rationale="Fund Boston text at $55 and Seattle video at $110; $15 stays unallocated "
                  "and a 99% lift is expected.")
    fields, flags = assemble(ev, plan, facts, out, row)
    creative = json.loads(fields["creative_recommendations_json"])
    assert [c["reference"] for c in creative] == ["00:03–00:04"]
    comps = json.loads(fields["comparisons_json"])
    analyzed = [c for c in comps if c["status"] == "analyzed"]
    assert [(c["comparison_id"], c["arms"]) for c in analyzed] == [("ab-test_01",
                                                                    ["arm_01", "arm_02"])]
    assert any(c["status"] == "proposed" and c["comparison_id"] is None for c in comps)
    assert fields["rationale"] == row["rationale"]  # 99 is not in the facts
    assert any("ab-test_99" in f for f in flags) and any("rationale" in f for f in flags)


def test_unsupported_sentences_are_dropped():
    from agent.writer import keep_supported_sentences
    allowed = {"77", "50"}
    text = "Fund ad_01 for $77. Together that is $154. The rest stays at $50."
    kept, bad = keep_supported_sentences(text, allowed)
    assert kept == "Fund ad_01 for $77. The rest stays at $50."
    assert bad == ["154"]


def test_citation_markers_are_stripped():
    from agent.writer import strip_citations
    assert strip_citations({"a": ["Cost held 【outcome-report_760】."]}) == {"a": ["Cost held."]}


def test_new_creative_gets_null_id_but_fake_edit_ids_are_dropped(case01):
    ev, plan, dec, row, facts = case01
    out = WriterOutput(creative_recommendations=[
        CreativeRec(action="make", ad_variant_id="new_ad_01", element="image",
                    proposed_change="A new photo creative with the app on a phone.",
                    reason="The question asks for a new creative."),
        CreativeRec(action="edit", ad_variant_id="ad_58_variant_A", element="headline",
                    proposed_change="Shorter headline.", reason="Fake base id.")],
        rationale="Fund Boston text at $55. Fund Seattle video at $110.")
    fields, flags = assemble(ev, plan, facts, out, row)
    creative = json.loads(fields["creative_recommendations_json"])
    assert [(c["ad_variant_id"], c["element"]) for c in creative] == [(None, "image")]
    assert "action" not in creative[0]
    assert any("replaced by null" in f for f in flags)
    assert any("edit creative for unknown ad ad_58_variant_A dropped" in f for f in flags)
