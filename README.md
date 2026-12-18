# Ad budget allocation agent — HackerRank Orchestrate (Dec 2026)

**Result: ranked 1,045 of 4,448 (top 24%), final score 65.1 / 100.** Built solo with Claude Code during the 24-hour challenge (Dec 12–13, 2026).

| Part of the score | Score |
|---|---|
| Chat transcript (how I worked with the AI coding assistant) | 8.7 / 10 |
| Output CSV (500 scored requests against hidden answers) | 20.7 / 30 |
| Code | 18.3 / 30 |
| AI interview about the design | 17.4 / 30 |

## What it does

For each of 500 marketing requests, the agent recommends how to split an ad budget across ads and audiences, and writes one row of `output.csv`: allocations, metrics, creative recommendations, A/B comparisons, evidence and a rationale.

The core idea: **code computes every metric and allocation; the language model interprets ambiguous free text and writes the explanations.**

- A **deterministic engine** (Python + SQLite) applies the data rules: reporting cutoff, pending rows, budget and ad caps, all-or-nothing bookings. It reproduces all 37 worked sample plans exactly, although the samples do not exercise every rule.
- An **LLM adjudicator** (gpt-oss-120b) runs only on the 253 cases with ambiguous free-text records and returns structured decisions. Values it extracts, such as prices, need a verbatim quote. Code drops values whose quote is not found and falls back to the default rules when the result is invalid.
- An **LLM writer** produces the text from an engine fact sheet. Rationale sentences with a number that is not in the facts are dropped, and recommendations to keep or edit an unknown ad are rejected.
- A **validator** and an **evaluator** check every row (evidence, reasoning, decision).

```text
request ──> engine (records visible at as_of) ──> ambiguous records?
                                                   ├─ no  ──> default rules
                                                   └─ yes ──> LLM adjudicator (validated, else defaults)
            engine recomputes the plan ──> LLM writer (text only, checked) ──> validator ──> output.csv
```

## Numbers

- 500 requests, 0 validation errors (27,347 checks)
- 37 / 37 worked sample plans reproduced
- **$1.31** for a full run from an empty cache (about 2.8M tokens, Cerebras)
- About 4 minutes wall-clock with 6 workers for a nearly uncached run, plus about 3 minutes to describe the images the first time

## What I would do differently

1. **Measure correctness, not only consistency.** My evaluator reused the engine's own reading of the data. It reported 463 PASS, 37 WARN and 0 FAIL, which showed the rows were consistent with their evidence, not that the decisions were right: the hidden answers gave 20.7 / 30. Next time I would hand-label 20–30 cases early, including ambiguous ones, and track accuracy against them.
2. **Keep the code surface smaller.** Exploration scripts and many modules built in 24 hours make the code harder to review. I would remove what the final run does not use before packaging.
3. **Rehearse the explanation.** The interview was the weakest part. Building a system and explaining its trade-offs clearly under time pressure are two different skills, and both count.

## Post-hackathon fixes

After the challenge, the jury reported that the packaged entry point did not start reliably, and pointed to a citation-matching expression. I could not reproduce a regex failure: every expression compiles, and the packaged code started and completed on Python 3.10–3.14, on Windows and Linux. I did find two real startup problems, and the jury also noted that final validation was documented but not enforced. All three are fixed:

- **Dataset path.** `code.zip` unpacked as-is could not find `dataset/`: `main.py` looked only one folder up and failed with `FileNotFoundError`. It now takes `--data-dir`, then `DATA_DIR`, then `dataset/` next to `main.py`, then `dataset/` next to `code/`. If none of these has the dataset, it stops with a message listing every place it looked.
- **Error message.** Without a model configured, the run suggested a `--dry-run` flag that does not exist. It now names `--no-llm`.
- **Validation is enforced.** `output.csv` is written only if the validator finds no errors. Otherwise the run says so, keeps the rejected rows in `output.invalid.csv` and exits with status 1.

The scores and results above come from the submitted version, which is preserved under the [`hackathon-submission`](https://github.com/Gninho-silue/orchestrate-dec26/tree/hackathon-submission) tag. With a warm cache, the fixed code reproduces the submitted `output.csv` byte for byte.

## Run it

Setup, commands, architecture details and the evaluator are in **[code/README.md](code/README.md)**. The data rules are in [code/DATA_NOTES.md](code/DATA_NOTES.md), with the sample case behind each proven rule and a list of those the samples could not prove.

## Credits

The task, `problem_statement.md` and the synthetic `dataset/` come from HackerRank's public challenge repository: [interviewstreet/hackerrank-orchestrate-december26](https://github.com/interviewstreet/hackerrank-orchestrate-december26). I directed the project and built it with Claude Code: I set the requirements, the build order and the acceptance checks, including the 37/37 target, engine-only numbers and fallback to default rules. Claude Code wrote the code, derived most of the data rules from the worked samples, proposed several of the guards, and reviewed the model's decisions at my request.
