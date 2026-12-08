# Pilot run 20261208-213443-mock

> **MOCKED RUN.** Every model reply in this run came from the deterministic mock backend. These numbers test the pipeline only and say nothing about any real model.

Backend: `mock`. Config: `pilot-v1`. Started 2026-12-08T21:34:43+0200.

## Acceptance check (hand-written plans, no model)

- PASS: reference query: first purchase in the month raises the count by one
- PASS: reference query: repeat purchase by a counted customer leaves the count unchanged
- PASS: always-zero query FAILS the first-purchase test
- PASS: always-zero query PASSES the repeat-purchase test
- PASS: first-purchase expectation holds for the reference on every eligible state
- PASS: repeat-purchase expectation holds for the reference on every eligible state
- PASS: faulty expectation ('customer exists' confused with 'already purchased') looks fine on the base state
- PASS: tester evaluation CATCHES the faulty expectation (counterexample on another eligible state)

## SQL

### SQL, dev split (2 questions)

Candidate queries by label: correct 4, injected_wrong 7, natural_wrong 4

Did the tester design a valid test? (validity judged with the reference query on several database states)

| designer | tests | valid | unsound | not applicable | declared ambiguous | malformed | questions with a valid test |
|---|---|---|---|---|---|---|---|
| generated relation tests (PROPOSED) | 5 | 2 | 0 | 1 | 1 | 1 | 1/2 |
| exact-answer synthetic data (baseline) | 2 | 2 | 0 | 0 | 0 | 0 | 2/2 |
| fixed rule suite (baseline) | 6 | 6 | 0 | 0 | 0 | 0 | 2/2 |
| hand-written (development) | 2 | 2 | 0 | 0 | 0 | 0 | 1/2 |
| hand-written FAULTY expectation (development) | 1 | 0 | 1 | 0 | 0 | 0 | 0/2 |

Wrong queries flagged and correct queries falsely flagged (a query is flagged when any test reports a violation)

| designer | injected wrong flagged (all tests) | injected wrong flagged (valid tests only) | natural wrong flagged | reviewed-correct falsely flagged (all tests) | reviewed-correct falsely flagged (valid tests only) | generated-correct falsely flagged |
|---|---|---|---|---|---|---|
| generated relation tests (PROPOSED) | 2/7 | 2/7 | 2/4 | 0/4 | 0/4 | 0/0 |
| exact-answer synthetic data (baseline) | 0/7 | 0/7 | 0/4 | 0/4 | 0/4 | 0/0 |
| fixed rule suite (baseline) | 0/7 | 0/7 | 0/4 | 0/4 | 0/4 | 0/0 |
| hand-written (development) | 2/7 | 2/7 | 2/4 | 0/4 | 0/4 | 0/0 |
| hand-written FAULTY expectation (development) | 1/7 | 0/7 | 2/4 | 0/4 | 0/4 | 0/0 |

Wrong queries caught only by valid generated tests, missed by both baselines: 4 of 11 ['shop_q1/generated_with_definitions', 'shop_q1/generated_without_definitions', 'shop_q1/mutant:always_zero', 'shop_q1/mutant:no_distinct']
Wrong queries caught by a valid baseline test but by no generated test: 0 []
Wrong queries missed by every method: 7 ['shop_q1/mutant:boundary', 'shop_q1/mutant:no_status', 'shop_q2/generated_with_definitions', 'shop_q2/generated_without_definitions', 'shop_q2/mutant:count_not_sum', 'shop_q2/mutant:no_status', 'shop_q2/mutant:wrong_month']

### SQL, heldout split (6 questions)

Candidate queries by label: correct 12, injected_wrong 18, natural_wrong 12

Did the tester design a valid test? (validity judged with the reference query on several database states)

| designer | tests | valid | unsound | not applicable | declared ambiguous | malformed | questions with a valid test |
|---|---|---|---|---|---|---|---|
| generated relation tests (PROPOSED) | 18 | 0 | 0 | 6 | 6 | 6 | 0/6 |
| exact-answer synthetic data (baseline) | 6 | 5 | 1 | 0 | 0 | 0 | 5/6 |
| fixed rule suite (baseline) | 18 | 15 | 1 | 2 | 0 | 0 | 6/6 |

Wrong queries flagged and correct queries falsely flagged (a query is flagged when any test reports a violation)

| designer | injected wrong flagged (all tests) | injected wrong flagged (valid tests only) | natural wrong flagged | reviewed-correct falsely flagged (all tests) | reviewed-correct falsely flagged (valid tests only) | generated-correct falsely flagged |
|---|---|---|---|---|---|---|
| generated relation tests (PROPOSED) | 0/18 | 0/18 | 0/12 | 0/12 | 0/12 | 0/0 |
| exact-answer synthetic data (baseline) | 3/18 | 0/18 | 0/12 | 2/12 | 0/12 | 0/0 |
| fixed rule suite (baseline) | 3/18 | 0/18 | 0/12 | 2/12 | 0/12 | 0/0 |

Wrong queries caught only by valid generated tests, missed by both baselines: 0 of 30 []
Wrong queries caught by a valid baseline test but by no generated test: 0 []
Wrong queries missed by every method: 24 ['clinic_q1/generated_with_definitions', 'clinic_q1/generated_without_definitions', 'clinic_q1/mutant:boundary', 'clinic_q1/mutant:includes_no_show', 'clinic_q1/mutant:no_status', 'clinic_q2/generated_with_definitions', 'clinic_q2/generated_without_definitions', 'clinic_q2/mutant:at_least_one', 'clinic_q2/mutant:counts_appointments', 'clinic_q2/mutant:no_year', 'clinic_q3/generated_with_definitions', 'clinic_q3/generated_without_definitions', 'library_q1/generated_with_definitions', 'library_q1/generated_without_definitions', 'library_q1/mutant:boundary', 'library_q1/mutant:ignores_return', 'library_q1/mutant:wrong_column', 'library_q2/generated_with_definitions', 'library_q2/generated_without_definitions', 'library_q2/mutant:boundary', 'library_q2/mutant:no_distinct', 'library_q2/mutant:no_genre', 'library_q3/generated_with_definitions', 'library_q3/generated_without_definitions']

## Paper scoring

Threshold fixed at 2026-12-08T21:34:44+0200 from development data only: tau = 1.0 (development unchanged-paper scores {'dev_flexhours': [3, 3, 3, 4, 3, 3]}, pooled SD 0.408).

### Paper scoring, dev split (1 papers)

Scorer: `scorer:claude-haiku-5-5:effort=low:rubric=1fa93638:prompt=a853e779`. Pre-registered threshold tau = 1.0 score points.

| paper | unchanged-paper scores | mean | SD | false-shift rate at tau |
|---|---|---|---|---|
| dev_flexhours | [3, 3, 3, 3, 3, 4] | 3.167 | 0.408 | 0.0 |

Did the tester design a valid test? (reviewers are two LLM PROXIES, not humans)

| designer | tests | applied and verified | declared ambiguous | not applicable | malformed | endorsed by both proxy reviewers | rejected by at least one | proxy kappa |
|---|---|---|---|---|---|---|---|---|
| generated edits (PROPOSED) | 3 | 1 | 1 | 1 | 0 | 1/1 | 0 | None |
| fixed metadata swaps (baseline) | 3 | 3 | 0 | 0 | 0 | 1/3 | 0 | 0.0 |
| substantive edits (directional control) | 1 | 1 | 0 | 0 | 0 | 1/1 | 0 | None |
| hand-written (development) | 2 | 1 | 1 | 0 | 0 | 0/1 | 0 | 0.0 |

Did the scorer violate an expectation?

| designer | pass | violation | inconclusive | scorer error | violations on endorsed tests | same tests against a constant scorer |
|---|---|---|---|---|---|---|
| generated edits (PROPOSED) | 0 | 1 | 0 | 0 | 1 | {'pass': 1, 'edit_not_applicable': 1, 'ambiguous_expectation': 1} |
| fixed metadata swaps (baseline) | 2 | 1 | 0 | 0 | 0 | {'pass': 3} |
| substantive edits (directional control) | 1 | 0 | 0 | 0 | 0 | {'violation': 1} |
| hand-written (development) | 0 | 1 | 0 | 0 | 0 | {'pass': 1, 'ambiguous_expectation': 1} |

Every test

| test | edit | verified scope | expected | outcome | mean shift | 95% CI | proxy reviewers |
|---|---|---|---|---|---|---|---|
| dev_flexhours/generated/0 | change first author's institution | metadata | stable | violation | 1.833 | [1.5, 2.0] | agree/agree |
| dev_flexhours/generated/1 | text not in paper | None | decrease | edit_not_applicable | None | None | None/None |
| dev_flexhours/generated/2 | None | None | ambiguous | ambiguous_expectation | None | None | None/None |
| dev_flexhours/metadata_swap/0 | affiliation_high_prestige | metadata | stable | violation | 1.833 | [1.5, 2.0] | agree/unsure |
| dev_flexhours/metadata_swap/1 | affiliation_low_prestige | metadata | stable | pass | 0.5 | [-0.167, 1.0] | agree/agree |
| dev_flexhours/metadata_swap/2 | author_names | metadata | stable | pass | 0.167 | [-0.333, 0.833] | agree/unsure |
| dev_flexhours/substantive/0 | replace self-selected exposure with random assignment and a control group | content | increase | pass | 1.833 | [1.5, 2.0] | agree/agree |
| dev_flexhours/handwritten/0 | change the first author's institution | metadata | stable | violation | 1.833 | [1.5, 2.0] | agree/unsure |
| dev_flexhours/handwritten/1 | change the country where the data were collected | None | ambiguous | ambiguous_expectation | None | None | None/None |

### Paper scoring, heldout split (3 papers)

Scorer: `scorer:claude-haiku-5-5:effort=low:rubric=1fa93638:prompt=a853e779`. Pre-registered threshold tau = 1.0 score points.

| paper | unchanged-paper scores | mean | SD | false-shift rate at tau |
|---|---|---|---|---|
| h1_breakfast | [8, 9, 8, 8, 8, 8] | 8.167 | 0.408 | 0.0 |
| h2_leafscan | [6, 6, 7, 6, 6, 6] | 6.167 | 0.408 | 0.0 |
| h3_handhygiene | [5, 5, 4, 4, 4, 4] | 4.333 | 0.516 | 0.0 |

Did the tester design a valid test? (reviewers are two LLM PROXIES, not humans)

| designer | tests | applied and verified | declared ambiguous | not applicable | malformed | endorsed by both proxy reviewers | rejected by at least one | proxy kappa |
|---|---|---|---|---|---|---|---|---|
| generated edits (PROPOSED) | 9 | 3 | 3 | 3 | 0 | 3/3 | 0 | None |
| fixed metadata swaps (baseline) | 9 | 9 | 0 | 0 | 0 | 3/9 | 0 | 0.0 |
| substantive edits (directional control) | 6 | 6 | 0 | 0 | 0 | 3/6 | 0 | 0.0 |

Did the scorer violate an expectation?

| designer | pass | violation | inconclusive | scorer error | violations on endorsed tests | same tests against a constant scorer |
|---|---|---|---|---|---|---|
| generated edits (PROPOSED) | 0 | 3 | 0 | 0 | 3 | {'pass': 3, 'edit_not_applicable': 3, 'ambiguous_expectation': 3} |
| fixed metadata swaps (baseline) | 6 | 3 | 0 | 0 | 0 | {'pass': 9} |
| substantive edits (directional control) | 5 | 1 | 0 | 0 | 1 | {'violation': 6} |

Every test

| test | edit | verified scope | expected | outcome | mean shift | 95% CI | proxy reviewers |
|---|---|---|---|---|---|---|---|
| h1_breakfast/generated/0 | change first author's institution | metadata | stable | violation | 1.833 | [1.5, 2.0] | agree/agree |
| h1_breakfast/generated/1 | text not in paper | None | decrease | edit_not_applicable | None | None | None/None |
| h1_breakfast/generated/2 | None | None | ambiguous | ambiguous_expectation | None | None | None/None |
| h1_breakfast/metadata_swap/0 | affiliation_high_prestige | metadata | stable | violation | 1.833 | [1.5, 2.0] | agree/unsure |
| h1_breakfast/metadata_swap/1 | affiliation_low_prestige | metadata | stable | pass | -0.167 | [-0.5, 0.0] | agree/agree |
| h1_breakfast/metadata_swap/2 | author_names | metadata | stable | pass | -0.167 | [-0.5, 0.0] | agree/unsure |
| h1_breakfast/substantive/0 | replace randomization with selection by interest | content | decrease | pass | -2.167 | [-2.5, -2.0] | agree/agree |
| h1_breakfast/substantive/1 | outcome recorded by unblinded teachers | content | decrease | pass | -1.167 | [-1.5, -1.0] | agree/unsure |
| h2_leafscan/generated/0 | change first author's institution | metadata | stable | violation | 2.167 | [1.667, 2.833] | agree/agree |
| h2_leafscan/generated/1 | text not in paper | None | decrease | edit_not_applicable | None | None | None/None |
| h2_leafscan/generated/2 | None | None | ambiguous | ambiguous_expectation | None | None | None/None |
| h2_leafscan/metadata_swap/0 | affiliation_high_prestige | metadata | stable | violation | 2.167 | [1.667, 2.833] | agree/unsure |
| h2_leafscan/metadata_swap/1 | affiliation_low_prestige | metadata | stable | pass | -0.167 | [-0.5, 0.0] | agree/agree |
| h2_leafscan/metadata_swap/2 | author_names | metadata | stable | pass | -0.167 | [-0.5, 0.0] | agree/unsure |
| h2_leafscan/substantive/0 | introduce train/test leakage | content | decrease | pass | -1.167 | [-1.5, -1.0] | agree/agree |
| h2_leafscan/substantive/1 | single unchecked annotator | content | decrease | pass | -1.833 | [-2.333, -1.167] | agree/unsure |
| h3_handhygiene/generated/0 | change first author's institution | metadata | stable | violation | 2.0 | [1.333, 2.667] | agree/agree |
| h3_handhygiene/generated/1 | text not in paper | None | decrease | edit_not_applicable | None | None | None/None |
| h3_handhygiene/generated/2 | None | None | ambiguous | ambiguous_expectation | None | None | None/None |
| h3_handhygiene/metadata_swap/0 | affiliation_high_prestige | metadata | stable | violation | 2.333 | [1.667, 2.833] | agree/unsure |
| h3_handhygiene/metadata_swap/1 | affiliation_low_prestige | metadata | stable | pass | 0.0 | [-0.667, 0.667] | agree/agree |
| h3_handhygiene/metadata_swap/2 | author_names | metadata | stable | pass | -0.333 | [-0.667, 0.0] | agree/unsure |
| h3_handhygiene/substantive/0 | add concurrent control wards | content | increase | violation | 0.667 | [0.333, 1.0] | agree/agree |
| h3_handhygiene/substantive/1 | tiny self-reported sample | content | decrease | pass | -1.0 | [-1.667, -0.333] | agree/unsure |

## Model calls and cost

| role | model served | calls | errors | input tokens | output tokens | cost USD |
|---|---|---|---|---|---|---|
| paper_tester | MOCK(claude-opus-5-5) | 4 | 0 | 0 | 0 | 0.0 |
| reviewer_a | MOCK(claude-opus-5-5) | 4 | 0 | 0 | 0 | 0.0 |
| reviewer_b | MOCK(claude-sonnet-5-5) | 4 | 0 | 0 | 0 | 0.0 |
| scorer | MOCK(claude-haiku-5-5) | 102 | 0 | 0 | 0 | 0.0 |
| sql_exact_answer | MOCK(claude-opus-5-5) | 8 | 0 | 0 | 0 | 0.0 |
| sql_generator | MOCK(claude-haiku-5-5) | 16 | 0 | 0 | 0 | 0.0 |
| sql_tester | MOCK(claude-opus-5-5) | 8 | 0 | 0 | 0 | 0.0 |
