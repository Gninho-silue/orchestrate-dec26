# Ad budget allocation agent

This agent recommends ad budget allocations for the HackerRank Orchestrate December 2026 marketing requests. For each request it writes one row of `output.csv` in the published contract: allocations, unallocated budget, decision metrics, creative recommendations, comparisons, evidence references and a rationale. Every number comes from deterministic code. The language model resolves ambiguous records and writes the text, and both of its outputs are checked before use.

## Setup

You need Python 3.11 or later; development used 3.13. Two layouts work:

- **Repository:** run from the repository root, with `dataset/` next to `code/`, as `python code/main.py`.
- **Unpacked `code.zip`:** the zip holds the contents of `code/`. Put `dataset/` next to `main.py` and run `python main.py` from that folder.

Elsewhere, pass `--data-dir PATH` or set `DATA_DIR`. If no dataset is found, the run stops and lists every place it looked. `output.csv`, `runs/`, `.cache/` and `.env` live in the folder that holds `dataset/`.

Setup in the repository layout (in the unpacked zip, drop the `code/` prefix):

```bash
python -m venv .venv
source .venv/Scripts/activate     # Windows (Git Bash); PowerShell: .venv\Scripts\Activate.ps1; macOS/Linux: source .venv/bin/activate
pip install -r code/requirements.txt
cp code/.env.example .env         # then fill in the key, see below
```

Set these values in the repository-root `.env`. Real environment variables take precedence over the file.

| Variable | Value used |
|---|---|
| `LLM_PROVIDER` | `openai` (Cerebras exposes an OpenAI-compatible API) |
| `LLM_MODEL` | `gpt-oss-120b` |
| `LLM_BASE_URL` | `https://api.cerebras.ai/v1` |
| `OPENAI_API_KEY` | your Cerebras API key |
| `LLM_RPM`, `WORKERS` | `200`, `6` (a client-side request cap and the number of cases run in parallel) |
| `VISION_MODEL`, `VISION_BASE_URL`, `VISION_API_KEY` | `inkling-2-small`, `https://api.cerebras.ai/v1`, your Cerebras key |

## Reproduce `output.csv`

```bash
python code/main.py
```

This one command reads `dataset/marketing_requests.csv` and describes any image that is not cached yet. It then runs all 500 cases and validates the rows (see Validator below). Only then does it write `output.csv` at the repository root. It also writes `runs/<run_id>/` with:

- `decisions.jsonl`: one line per case, covering the ambiguity kinds, the decision source, flags and the changes from the default rules;
- `usage.jsonl`: one line per model call;
- `events.jsonl`;
- `usage_report.md`.

Other commands:

```bash
python code/main.py --no-llm          # deterministic baseline: default rules, template text, no calls
python code/main.py --data-dir PATH   # dataset elsewhere (or set DATA_DIR)
cd code; python -m agent.validate_output ..\output.csv     # validator (defaults to the 500 scored requests)
python code/evaluation/main.py        # writes code/evaluation/evaluation.md
python -m pytest code                 # 60 offline tests, no model calls
```

## Architecture

```text
request ──> engine.gather_candidates ──> adjudicator.find_ambiguities
               (records visible at as_of)        │
                                                  ├─ none  ──> default decisions (the rules)
                                                  └─ some  ──> LLM call #1: adjudicate
                                                               validated, else defaults (flagged)
            engine.compute_plan(decisions) ──> metrics, allocation, test cost/timing
            LLM call #2: writer (text only, from an engine fact sheet), checked field by field
            validate_output ──> output.csv
```

1. **Deterministic engine** (`agent/engine.py`). It loads the case's scopes, ads, deliveries, reports, ad limits, A/B arms and campaign brief. It uses only records reported on or before `as_of`, then computes metrics and a greedy allocation over (ad, scope) pairs.
   - The rules are written down in [DATA_NOTES.md](DATA_NOTES.md), with the sample case behind each proven rule and a separate list of unproven ones: inclusive cutoff, pending rows stay pending, the scope cap covers the sum of its pairs, the ad limit caps its pair, a $0 limit passes room to the next ad, and rounding.
   - With default decisions, the engine reproduces all 37 worked sample plans exactly (`tests/test_samples.py`).
2. **Adjudicator** (`agent/adjudicator.py`, `agent/adjudicate.py`). It runs only when `find_ambiguities` finds something; 253 of the 500 cases qualify. The model sees the request, the question, the ambiguous records with their free-text labels and the rules. It returns structured decisions:
   - keep or exclude a record;
   - which ad-limit row applies, and whether it blocks the pair;
   - parameters such as unit values, test prices, fees and dates, each with a verbatim quote.

   Code then guards those decisions:
   - It drops a parameter whose quote is not verbatim.
   - It drops decisions below 0.55 confidence.
   - It drops decisions about records that were not ambiguous.
   - It never lets a pending row be excluded.
   - It sets indivisible bookings to all-or-nothing itself.
   - It falls back to the default rules, with a flag, when the result fails validation. That happened in 1 case of the submitted run.
3. **Engine allocation.** The engine recomputes the plan from the merged decisions. The model never sets a metric or allocation directly. Values it extracts, such as unit values and test prices, must be backed by a verbatim quote.
4. **Writer** (`agent/writer.py`). The writer gets a fact sheet built from the plan and returns creative recommendations, comparison text, proposed-test designs and the rationale. Code checks each piece:
   - Every number must appear in the facts; a rationale sentence with any other number is dropped.
   - Ad ids, source ids, video segment windows and quoted copy must exist.
   - A new creative ("make") uses a null ad id, as the contract says.
   - Comparison ids, arms and status come from code.
   - A field that fails its checks is replaced by the deterministic template text.
5. **Vision** (`agent/vision.py`). Each of the 60 images is described once by `inkling-2-small` and cached by SHA-256 under `.cache/vision/`. The descriptions go to the writer, and to the adjudicator when a limit note sets a creative requirement such as "artwork must show…" or "body copy in Telugu". The 28 videos are not described. The adjudicator is told not to block a video on a visual requirement it cannot check.
6. **Validator** (`agent/validate_output.py`). It checks the header, the row count and case_id coverage, that every JSON cell is an array of objects, and eligibility. It also checks scope and ad caps, budget, the unallocated sum, metric shapes and `meets_limit`, that funded pairs pass, the comparison shapes, and that no evidence is reported after the cutoff. The submitted file passes: 0 errors, 0 warnings.
   - `main.py` enforces the validator. It writes the rows to a temporary file and validates them, and replaces `output.csv` only when there are no errors.
   - On failure it prints `VALIDATION FAILED` with the error counts and the first errors. It saves the rejected rows as `output.invalid.csv`, leaves any existing `output.csv` untouched and exits with status 1.

## Comparisons and proposed tests

**Completed A/B comparisons.**
- The A/B arms recorded by `as_of` are reported with `status: analyzed`, the recorded comparison and arm ids, what varied and what was held fixed.
- Each arm's primary and secondary results, with spend and outcomes, come from the engine. The finding says which arms meet the secondary limit and which results are still pending.
- An arm's deliveries are ordinary deliveries, so the comparison already feeds the per-pair metrics behind the allocation. The writer may credit a single element only when the comparison isolates it.

**Proposed tests.**
- A test is proposed only when the question asks for one or more evidence would change the decision.
- The writer supplies the arms, what varies, what is held fixed, and a decision rule naming the primary and secondary results that would make the client switch.
- Code attaches the cost and timing from terms the adjudicator quoted verbatim from the question or ad-limit notes:
  - `estimated_cost_usd` = price per arm × arms + one-time fees;
  - `available_for_test_usd` = the budget left after the rollout allocation;
  - `fits_budget` and the shortfall;
  - the sample size per arm;
  - when the request gives a deadline, the result-ready date (start + delivery days + reporting days) and `fits_deadline`.

## Evaluator

`code/evaluation/main.py` gives each case a PASS, WARN or FAIL on three axes. The verdict is the worst of the three, and a summary table sits at the top of `evaluation.md`.

- **Evidence:** every cited `source_id` is a record of this case and was visible at `as_of`, funded pairs cite their outcome and secondary reports, and the campaign brief was found.
- **Reasoning:** primary and secondary values are recomputed from the records the row cites:
  - cost per outcome, net value against a unit value found in the request, notes or question, outcome counts, and pooled or single secondary rates;
  - `meets_limit` against the operator and limit;
  - analyzed comparisons must use real ids with all their recorded arms;
  - proposed tests need two arms, what varies, what is held fixed and a decision rule, plus cost fields when the request prices a test and `fits_deadline` when it sets a result deadline;
  - writer flags become warnings.
- **Decision:** budget, eligibility, scope and ad caps, the secondary limit on funded pairs and the unallocated sum. These are the validator's per-row checks; adjudicator fallbacks become warnings.

The submitted run scores 463 PASS, 37 WARN (36 writer flags and 1 fallback) and 0 FAIL.

**Limits.** The evaluator applies the same reading of the data as the engine: the cutoff, which report counts, pending rows, and the cap rules in DATA_NOTES.md. So it checks that each row is consistent with its cited records and respects the constraints. It cannot tell whether a rule itself is right, or whether the adjudicator read an ambiguous label correctly. Two things reduce that risk:

- The rules reproduce the 37 worked sample plans. `evaluation.md` records 37/37 agreement on allocations, unallocated budget, metrics and analyzed comparisons, and the evaluator passes `sample_output.csv` itself (`tests/test_evaluation.py`).
- Tests inject violations and require them to be caught: a scope cap, an ineligible scope, an ad cap, the unallocated sum, an unfunded failing pair, a malformed JSON cell, a missing case and evidence after the cutoff (`tests/test_output.py`), plus a wrong metric value (`tests/test_evaluation.py`).

The 46 cases whose decisions first differed from the defaults were reviewed with Claude Code. That review led to the media-aware limit checks and the all-or-nothing rule.

## Cost and reproducibility

- **Cost.** A full run from an empty cache costs about **$1.31**: $1.26 for gpt-oss-120b (about 2.80M tokens over 799 calls) plus $0.05 for the one-time image descriptions with inkling-2-small. Prices are $0.35/$0.75 and $0.19/$1.50 per 1M input/output tokens. The figure is measured from the original calls behind run `20261212-215751-e941f9`, which produced the submitted CSV from a warm cache and made 0 paid calls. Details are in `evaluation/usage_report.md`.
- **Wall-clock time.** About 4 minutes for a nearly uncached run at WORKERS=6 and LLM_RPM=200, plus about 3 minutes to describe the images the first time. Cached reruns take under a minute.
- **Nondeterminism.** Calls use temperature 0, and every response is cached on disk by request hash in `.cache/llm/`, so a warm rerun reproduces `output.csv` exactly. The provider does not guarantee identical completions, so a cold rerun can word the text fields differently.
  - Allocations and metrics are computed by the engine. They change only if the adjudicator decides an ambiguous record differently, which affects at most the 253 adjudicated cases.
  - Development reruns did change some of those decisions, which is why validation, the all-or-nothing rule and the pending-row guard are in code rather than in the prompt.
  - `--no-llm` gives a fully deterministic baseline that also passes the validator.

## Layout

```text
code/
  main.py                 entry point (run command above)
  agent/                  engine, adjudicator, writer, vision, validator, llm client, usage
  evaluation/main.py      evaluator -> evaluation/evaluation.md; usage_report.md
  tests/                  offline tests (samples 37/37, guards, validator, evaluator)
  DATA_NOTES.md           data rules with the sample cases that prove them
  repro.py, ablate.py     sample reproduction and rule ablation
  package.py              stages and zips the submission
  traces/                 (in code.zip) decision, event and usage logs of the scored run
```
