# Token usage and cost

Submitted `output.csv` comes from run **`20261212-215751-e941f9`** (`python code/main.py`): 500 requests, with 253 adjudicated and 500 written. Every model response in that run was replayed from the disk cache (`.cache/llm/`, keyed by request hash), so the run itself made no paid calls. Its decision trace is identical to that of run `20261212-194939-105a62`, the last run that made fresh calls.

## 1. The submitted run: real API calls vs cache replays

| Provider / model | API calls | Cached replays | Errors | Input tokens | Output tokens | Total tokens | Est. cost (USD) |
|---|---:|---:|---:|---:|---:|---:|---:|
| cerebras/gpt-oss-120b | 0 | 799 | 0 | 0 | 0 | 0 | 0.0000 |
| **All models** | 0 | 799 | 0 | 0 | 0 | 0 | 0.0000 |

| | gpt-oss-120b | inkling-2-small (vision) |
|---|---:|---:|
| Real API calls in this run | 0 | 0 |
| Cache replays in this run | 799 (258 adjudicator calls for 253 cases + 541 writer calls for 500 cases) | 60 descriptions read from `.cache/vision/` (not ledgered) |
| Cost of this run | $0.00 | $0.00 |

## 2. Cold-cache cost of a full run

This is what `python code/main.py` costs with empty caches: the original calls behind every replay of run `20261212-215751-e941f9`, plus the one-time image descriptions.

| Component | Source | API calls | Input tokens | Output tokens | Cost (USD) |
|---|---|---:|---:|---:|---:|
| gpt-oss-120b (adjudicator + writer) | original calls behind the 799 replays of `20261212-215751-e941f9` | 799 | 2,100,387 | 703,241 | 1.2626 |
| inkling-2-small (60 images) | vision runs `20261212-153941-vision`, `20261212-154024-vision`, `20261212-154038-vision` | 59 | 21,603 | 27,656 | 0.0456 |
| **Full run from an empty cache** | | **858** | **2,121,990** | **730,897** | **≈ 1.31** |

- That works out to about 5,700 tokens and $0.0026 per request.
- The replayed responses were produced by runs `20261212-154408-da186e` (adjudications), `20261212-193858-58ba5f` (writer calls) and `20261212-194939-105a62` (the 142 media-aware adjudications and their writer calls).
- There are more calls than cases because an answer that fails schema validation is sent back with the error and retried. Each attempt is its own cached call: 5 extra adjudicator calls (3 cases) and 41 extra writer calls.
- The token counts above are the provider-reported counts stored with each cached response.
- The vision runs include 3 calls that came back empty (a 300-token cap used up by reasoning). They were discarded and rerun with `reasoning_effort="low"` and a 3,000-token cap.
- The 4 vision replays are byte-identical images listed under two paths.
- 2 diagnostic vision calls made by hand are not in the ledger: 576 input / 2,106 output tokens, about $0.0033.

## Notes

- **Prices.** USD per 1M tokens (input / output) as supplied by the participant: gpt-oss-120b $0.35 / $0.75 and inkling-2-small $0.19 / $1.50.
- **Fallback.** 1 in the submitted run: in case_127 the model named a limit row of another pair, so validation kept the default decisions.
- **Development total.** All development runs (`runs/usage_all.jsonl`) used 1,893 API calls and 6.79M tokens, about $3.07.
- **Nondeterminism.**
  - Temperature is 0, and a warm cache reproduces `output.csv` exactly, as this run did.
  - From an empty cache the provider can return different completions. Text fields may be worded differently, and adjudicated decisions on ambiguous records can differ. Those decisions are validated against the records and fall back to the default rules when invalid.
  - Allocations and metrics are always computed by the deterministic engine.
