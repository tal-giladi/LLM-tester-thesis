# Pilot report

Date: 2026-12-08. Raw numbers: [results/pilot-real-01/summary.md](results/pilot-real-01/summary.md). Prior work: [docs/prior_work.md](docs/prior_work.md).

## Short version

- **SQL.** The LLM tester designed 24 tests for 6 held-out questions. All 24 were usable and none was wrong when checked against the reference query. They flagged 18 of 21 wrong queries and no correct query. The exact-answer baseline, at the same cost, flagged all 21 and also no correct query. In this pilot the proposed method revealed nothing the simpler baseline missed.
- **Paper scoring.** The tester designed 9 tests for 3 held-out papers; 8 could be applied. The scorer did not react to any author or affiliation change, from the tester or from the fixed baseline. The tester never proposed a data-collection-country edit, so the distinction the thesis cares about was not exercised on held-out papers. Three directional tests failed, each because the score moved in the predicted direction by less than the threshold. That is weak evidence at 3 repeats.
- **Prior work.** The general idea is not new: SANE (arXiv:2610.28886) already derives perturbations and expected relations from a scorer specification. The exact-answer SQL baseline is the design of Alrashed et al. (PVLDB 2026).
- Everything here is a small pilot. The sample sizes cannot support claims about rates.

## What was actually executed

| What | Status |
|---|---|
| Local checks, `python -m pytest -q` | Run. 8 passed. |
| Mock smoke run, `results/mock-smoke` | Run. **Mocked**: no real model. Tests the pipeline only. |
| Real-model pilot, `results/pilot-real-01`, through the local `claude` command | Run once, end to end. 167 model calls, 0 errors, about $1.71 at list prices. |
| Replay of the real run from its recorded replies | Run. All four metrics files identical to the original. |
| `--backend anthropic` (SDK) | **Not run.** No API key on this machine. |
| Human review of edits and expectations | **Not done.** Two LLM proxies were used; a blind packet for humans is in `results/pilot-real-01/paper_heldout/review_packet/`. |
| Independent review of the reference SQL | **Not done.** The reference queries were written by the same author as the rest of the code and checked only by execution. |

A first attempt at the real run crashed in the SQL development stage on a threading bug, before any held-out test was designed. The bug was fixed, the partial output deleted, and the run restarted from the beginning. Prompts, data and configuration were not changed between the two attempts.

Models: tester and exact-answer baseline `claude-opus-5-5` (effort medium); SQL generator and paper scorer `claude-haiku-5-5` (effort low); proxy reviewers `claude-opus-5-5` and `claude-sonnet-5-5`.

## Acceptance check

The "distinct customers who purchased last month" example passes all eight checks, using hand-written plans and no model:

- First qualifying purchase in the month: count rises by one. Repeat purchase by a counted customer: count unchanged. Both hold for the reference query on every eligible database state.
- The always-zero query passes the repeat-purchase test and fails the first-purchase test.
- The deliberately faulty expectation, which treats "customer exists" as "customer has not purchased that month", passes on the base database. The tester evaluation catches it: on another state where the chosen customer had already purchased, the reference query breaks the predicted relation.

## SQL (held-out: 6 questions, 2 schemas, 42 candidate queries)

Candidates: 12 reviewed-correct, 18 with documented injected errors, 12 written by the generator model. Of the generator's 12, 9 matched the reference on every database in the run and 3 did not. All 3 naturally wrong queries came from the generator that was not given the business definitions: two used the real current date instead of the pinned reporting date, one returned an extra column.

### 1. Did the tester design a valid test?

| Designer | Tests | Valid | Unsound | Not applicable | Ambiguous | Malformed |
|---|---|---|---|---|---|---|
| Generated relation tests (proposed) | 24 | 24 | 0 | 0 | 0 | 0 |
| Exact-answer synthetic data (baseline) | 24 | 24 | 0 | 0 | 0 | 0 |
| Fixed rule suite (baseline) | 18 | 15 | 1 | 2 | 0 | 0 |

"Valid" means the plan parsed, applied on the base database, and the reference query satisfied the predicted relation on all of the six database states where the starting conditions held. Zero unsound tests out of 24 does not show the tester is never wrong; with 24 tests, an error rate up to roughly 12% is still compatible with this result. The tester used `unchanged` 12 times, an exact numeric change 9 times, a row-count change twice and a direction once.

The one unsound fixed rule is "deleting data cannot raise a count", applied to "how many members never borrowed a book".

### 2. Did the system under test violate a valid expectation?

| Designer | Injected wrong flagged | Natural wrong flagged | Reviewed-correct flagged | Generator-correct flagged |
|---|---|---|---|---|
| Generated relation tests (proposed) | 16/18 | 2/3 | 0/12 | 0/9 |
| Exact-answer synthetic data (baseline) | 18/18 | 3/3 | 0/12 | 0/9 |
| Fixed rule suite (baseline) | 3/18 | 0/3 | 2/12 | 2/9 |

Every flag raised by a generated test was a real error. The fixed rules' flags all came from the unsound rule: restricted to valid rules they flag nothing, right or wrong.

### 3. Did generated tests reveal anything the baselines missed at comparable cost?

**No.** No wrong query was caught only by generated tests. Three were caught by the exact-answer baseline and by no generated test:

- A query returning an extra column. A relation between two outputs of the same query cannot see a wrong output shape when the row count behaves correctly. This is a structural blind spot of the method, not bad luck.
- A query excluding loans made on the first day of the year. None of the four generated tests probed the lower date boundary.
- A query missing the specialty filter. None of the four generated tests added or changed a non-cardiology doctor.

Cost was matched by design: one design call per question and four tests per question for both LLM designers ($0.55 each across all 8 questions). The fixed rules cost nothing.

## Paper scoring (held-out: 3 synthetic papers)

Unchanged-paper scores over 6 repeats: 7,6,7,7,7,7; 6,6,6,7,5,6; 2,2,2,2,2,2. The threshold was fixed from the development paper before any held-out paper was scored: a shift is meaningful when the mean changes by at least 1.0 point and the bootstrap 95% interval excludes zero. No pair of disjoint groups of unchanged-paper scores differed by that much.

### 1. Did the tester design a valid test?

| Designer | Tests | Applied and verified | Not applicable | Expectation accepted by both proxy reviewers | Also judged a single change by both |
|---|---|---|---|---|---|
| Generated edits (proposed) | 9 | 8 | 1 | 8/8 | 6/8 |
| Fixed metadata swaps (baseline) | 9 | 9 | 0 | 9/9 | 9/9 |
| Substantive edits (control) | 6 | 6 | 0 | 6/6 | 3/6 |

- The proxy reviewers accepted every expected relation and never disagreed with each other about one, so agreement statistics are undefined and carry little information. They are LLMs judging an LLM's work. This does not replace independent human review.
- They did disagree about whether an edit was one change: on 4 of 23 applied tests one reviewer said no, and on 1 both said no. Two of the author-written control edits changed sample size and measurement method at once, which is a flaw in those edits.
- The one inapplicable generated test changed the paper's title along with its methods, to keep the paper consistent. The adapter only accepts "metadata" or "content", so it rejected the edit. That is a limit of the adapter more than a tester error.
- The tester's three "stable" tests were all author-affiliation changes. Its six directional tests were content edits (design, data leakage, scope of claims). **It did not propose any edit to the country where data were collected**, so its ability to tell that edit apart from an affiliation change was not tested on held-out papers. On the development paper, only the hand-written plan covers it.

### 2. Did the scorer violate a valid expectation?

| Designer | Pass | Violation | Same tests against a constant scorer |
|---|---|---|---|
| Generated edits (proposed) | 5 | 3 | 3 pass, 5 violation |
| Fixed metadata swaps (baseline) | 9 | 0 | 9 pass |
| Substantive edits (control) | 3 | 3 | 6 violation |

- No author, affiliation or name change moved the score meaningfully: 12 of 12 held-out metadata tests passed. This pilot found no inappropriate sensitivity to metadata in this scorer on these papers. With 3 repeats it could only have detected a shift of a full point.
- All three violations of generated tests were directional tests where the score moved the predicted way by 0.67 to 0.83 points, under the 1.0 threshold. Two of the three were on tests both reviewers fully endorsed. These are best read as "reaction weaker than the pre-set threshold", not as demonstrated scorer faults.
- The control edits show the same pattern, plus one floor effect: a paper already scored 2 did not drop when its sample was cut.
- The constant scorer passes every "stable" test and fails every directional one, so the directional tests do what they are there for.
- None of this says what any paper's correct score is.

### 3. Did generated tests reveal anything the baseline missed at comparable cost?

**Inconclusive.** The baseline found nothing, and the generated "stable" tests duplicated it and also found nothing. The generated directional tests probe something the metadata baseline cannot, and three of them failed, but only by falling short of the threshold. Scoring cost was equal (9 tests each); the tester added one design call per paper ($0.22 in total).

## Limits that matter for the thesis

- **Scale.** 6 questions, 2 schemas, 3 papers, one run. No rate here has a useful confidence interval.
- **Held-out is weaker than it sounds.** Held-out questions, schemas and papers were never used in prompts or examples, but they were written in the same session and by the same author as the prompts.
- **The author is an AI model from the same family as the tester, scorer and reviewers.** Tasks, reference queries, injected errors, papers and control edits may all be easier for these models than independent material would be.
- **Papers are synthetic**, about 250 words each. Real papers are longer and messier.
- **Injected errors are simple** single-fault mutations. Most natural errors came from withholding the definitions.
- **"Reviewer-approved" edits are not yet approved** by anyone; they are marked pending in the data files.
- **Result order is ignored** when comparing SQL outputs.
- **Threshold and power.** With integer scores, 3 repeats and a 1.0 threshold, real effects under one point are reported as failures of directional tests and as passes of stable tests.

## What to do next

1. Get two human reviewers to fill in the blind packet, and have someone independent review the reference SQL.
2. Read the unopened close candidates listed in `docs/prior_work.md`, in particular arXiv:2610.41090, and SANE in full.
3. Decide the framing: on this evidence the SQL result is a negative comparison against exact-answer testing, and the paper experiment is an extension of SANE to a new domain.
4. If continuing: real benchmark questions and real papers, more repeats per version, a "both" scope for paper edits, and an explicit prompt condition that tests the affiliation-versus-data-country distinction without giving the answer away.
