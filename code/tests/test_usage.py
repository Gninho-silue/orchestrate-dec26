"""Every model call lands in the usage ledger; the report adds them up."""
from agent.config import Settings
from agent.llm import ChatResponse, LLMClient
from agent.run_log import NullLog
from agent.usage import UsageLedger, load_records, render_markdown, summarize


def test_calls_and_cached_replays_are_recorded(tmp_path):
    usage = UsageLedger("t1", root=tmp_path)
    s = Settings(provider="openai", model="m1", cache_dir=tmp_path / "cache", max_retries=0)
    client = LLMClient(s, NullLog(), responder=lambda *a: ChatResponse("ok", [], 120, 30),
                       usage=usage)
    client.chat("sys", [{"role": "user", "content": "hi"}], tag="case_x")
    client.chat("sys", [{"role": "user", "content": "hi"}], tag="case_x")  # cache hit
    recs = load_records(tmp_path / "t1" / "usage.jsonl")
    assert [r["cached"] for r in recs] == [False, True]
    assert recs[0]["model"] == "m1" and recs[0]["input_tokens"] == 120
    assert recs[1]["replayed_output_tokens"] == 30
    m = summarize(recs)["openai/m1"]
    assert (m["api_calls"], m["cached_calls"]) == (1, 1)
    assert (m["input_tokens"], m["output_tokens"]) == (120, 30)
    md = render_markdown(recs, 2, {"openai/m1": (1.0, 2.0)})
    assert "| openai/m1 | 1 | 1 | 0 | 120 | 30 | 150 | 0.0002 |" in md
    assert "Average tokens per request: 75.0" in md
