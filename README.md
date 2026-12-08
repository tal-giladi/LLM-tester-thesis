# LLM-designed relation tests: pilot

Research question: can an LLM read a task specification, design a controlled change to the task's input, and correctly predict how a fixed system's output should change or stay the same? How often do those tests reveal real problems, and how often is the tester itself wrong?

Two applications share one workflow: testing generated SQL, and testing how an LLM scores research papers.

- Results and interpretation: [REPORT.md](REPORT.md)
- Prior work and how this project relates to it: [docs/prior_work.md](docs/prior_work.md)

## Run it

Needs Python 3.10+ (standard library only for the mock; `pytest` for the checks).

```
python run_pilot.py
```

That runs the whole pilot offline with the **mock** backend. Mock output is labelled MOCK everywhere and says nothing about real models.

```
python run_pilot.py --backend claude_cli
```

Runs the same pilot against real models through the local `claude` command (uses the Claude Code sign-in). `--backend anthropic` uses the Anthropic SDK instead and needs `ANTHROPIC_API_KEY` or an `ant auth login` profile; that path was written from the SDK documentation and has **not** been executed here.

```
python run_pilot.py --replay results/pilot-real-01
```

Re-executes a finished run from its recorded model replies: plans are re-parsed, edits re-applied, queries re-run, scores re-judged. No model is called.

```
python -m pytest -q
```

Local checks, including the acceptance example and a mock-run-then-replay comparison.

## The shared tester

Every test, in both applications, is a plan with five fields:

1. `requirement`: what the test checks.
2. `preconditions`: starting conditions that must hold.
3. `edit`: one precise input change.
4. `expected`: the relation between the original and the modified output.
5. `rationale`: why, in terms of the task.

The workflow in `mrt/core.py`:

1. A designer produces plans. The LLM tester is single-shot and never sees an output.
2. `freeze_plans` writes them to `plans.jsonl` with a content hash and timestamp. Execution reads them back from disk.
3. `run_tests` has ordinary code check the starting conditions, apply the edit to an isolated copy, run the fixed system on both versions, and compare.

Each test ends in exactly one outcome: `pass`, `violation`, `inconclusive`, `precondition_failed`, `edit_not_applicable`, `ambiguous_expectation`, `invalid_plan`, `sut_error`.

An application plugs in through an adapter with four methods (`validate`, `prepare`, `run_batch`, `judge`): `mrt/sqlapp.py` and `mrt/papers.py`.

## SQL application

- The system under test is one frozen candidate query. The tester gets the question, the schema, the business definitions and three sample rows per table. It gets no reference SQL and no correct answer.
- Preconditions are SQL: `bindings` pick concrete rows from whatever database the test runs on, `checks` assert facts. The edit is a short list of INSERT/UPDATE/DELETE statements. SQLite's authorizer blocks everything else; candidates run read-only.
- Relations: `unchanged`, `scalar_delta N`, `scalar_increases`, `scalar_decreases`, `row_count_delta N`, `ambiguous`.
- Candidates per question: the reference and one equivalent rewrite (correct), three documented injected errors, and two queries written by a generator model (one given the definitions, one not).
- Evaluation only (`mrt/sqleval.py`, below the EVALUATION line): the reference query is run under each plan on six database states. A plan is **unsound** if the reference breaks the predicted relation on any state where the preconditions hold. Candidates are labelled by comparing them with the reference on every database seen in the run.
- Baselines: `exact_answer` (LLM builds a tiny database and predicts the exact answer; same model, same number of tests, one call per question like the proposed method) and `fixed_rules` (three fixed data changes, no LLM).

## Paper-scoring application

- The system under test is a fixed scorer: one model, one prompt, one rubric (`config/rubric_rigor_v1.md`), one effort setting. Current Claude models do not accept a temperature setting, so "sampling settings fixed" means model and effort fixed.
- The edit is a list of exact find/replace pairs; each `find` must occur exactly once. Code diffs the two texts and records what changed and whether it touched metadata (above the abstract) or content. A plan whose declared scope does not match the verified change is not run.
- Relations: `stable`, `increase`, `decrease`, `ambiguous`.
- Scoring: every version is scored in its own call, all calls for a paper are shuffled into one random order, the unchanged paper is scored 6 times and each edited version 3 times.
- The threshold for a meaningful shift is fixed from the development paper only and written to `paper_dev/preregistration.json` before any held-out paper is scored.
- Baseline: `metadata_swap`, a fixed catalogue of three author/affiliation swaps, always expected stable. Control: `substantive`, author-written content edits with a predicted direction. The same tests are also run against a scorer that always returns 6.
- Two LLM reviewers judge every applied edit and expectation without scores (`proxy_reviews.json`). They are proxies. A blind packet for human reviewers is written to `review_packet/`.

## Layout

```
run_pilot.py            the single command
config/pilot.json       models, effort, repeats, threshold rule, swap catalogue
config/rubric_rigor_v1.md
prompts/v1/             versioned prompts
mrt/                    core workflow, adapters, evaluation, mock, report
data/dev/               development examples (used while writing prompts and code)
data/heldout/           held-out questions, schemas and papers
tests/                  local checks
results/<run>/          manifest, llm_calls.jsonl, plans, raw results, metrics, summary.md
```

Each run directory holds: `manifest.json` (config, file hashes, backend, mocked flag), `llm_calls.jsonl` (every prompt and reply), and per stage `plans.jsonl`, `results.jsonl`, `metrics.json`; for SQL also `candidates.jsonl`, `exact_tests.jsonl`, `evaluation_tests.jsonl`, `evaluation_candidates.jsonl`; for papers also `scores.jsonl`, `proxy_reviews.json`, `results_constant_scorer.jsonl`, `review_packet/`.

## Model choices

Tester and exact-answer baseline: `claude-opus-5-5`. SQL generator and paper scorer (the systems under test): `claude-haiku-5-5`, chosen to differ from the tester. Proxy reviewers: `claude-opus-5-5` and `claude-sonnet-5-5`. All set in `config/pilot.json`. No automatic model fallback is enabled, so a system under test is always the one named model.
