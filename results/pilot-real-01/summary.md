# Pilot run 20261208-213526-claude_cli

Backend: `claude_cli`. Config: `pilot-v1`. Started 2026-12-08T21:35:26+0200.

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

Candidate queries by label: correct 4, injected_wrong 7, natural_correct 2, natural_wrong 2

Did the tester design a valid test? (validity judged with the reference query on several database states)

| designer | tests | valid | unsound | not applicable | declared ambiguous | malformed | questions with a valid test |
|---|---|---|---|---|---|---|---|
| generated relation tests (PROPOSED) | 8 | 8 | 0 | 0 | 0 | 0 | 2/2 |
| exact-answer synthetic data (baseline) | 8 | 8 | 0 | 0 | 0 | 0 | 2/2 |
| fixed rule suite (baseline) | 6 | 6 | 0 | 0 | 0 | 0 | 2/2 |
| hand-written (development) | 2 | 2 | 0 | 0 | 0 | 0 | 1/2 |
| hand-written FAULTY expectation (development) | 1 | 0 | 1 | 0 | 0 | 0 | 0/2 |

Wrong queries flagged and correct queries falsely flagged (a query is flagged when any test reports a violation)

| designer | injected wrong flagged (all tests) | injected wrong flagged (valid tests only) | natural wrong flagged | reviewed-correct falsely flagged (all tests) | reviewed-correct falsely flagged (valid tests only) | generated-correct falsely flagged |
|---|---|---|---|---|---|---|
| generated relation tests (PROPOSED) | 7/7 | 7/7 | 2/2 | 0/4 | 0/4 | 0/2 |
| exact-answer synthetic data (baseline) | 7/7 | 7/7 | 2/2 | 0/4 | 0/4 | 0/2 |
| fixed rule suite (baseline) | 0/7 | 0/7 | 0/2 | 0/4 | 0/4 | 0/2 |
| hand-written (development) | 2/7 | 2/7 | 1/2 | 0/4 | 0/4 | 0/2 |
| hand-written FAULTY expectation (development) | 1/7 | 0/7 | 1/2 | 0/4 | 0/4 | 0/2 |

Wrong queries caught only by valid generated tests, missed by both baselines: 0 of 9 []
Wrong queries caught by a valid baseline test but by no generated test: 0 []
Wrong queries missed by every method: 0 []

### SQL, heldout split (6 questions)

Candidate queries by label: correct 12, injected_wrong 18, natural_correct 9, natural_wrong 3

Did the tester design a valid test? (validity judged with the reference query on several database states)

| designer | tests | valid | unsound | not applicable | declared ambiguous | malformed | questions with a valid test |
|---|---|---|---|---|---|---|---|
| generated relation tests (PROPOSED) | 24 | 24 | 0 | 0 | 0 | 0 | 6/6 |
| exact-answer synthetic data (baseline) | 24 | 24 | 0 | 0 | 0 | 0 | 6/6 |
| fixed rule suite (baseline) | 18 | 15 | 1 | 2 | 0 | 0 | 6/6 |

Wrong queries flagged and correct queries falsely flagged (a query is flagged when any test reports a violation)

| designer | injected wrong flagged (all tests) | injected wrong flagged (valid tests only) | natural wrong flagged | reviewed-correct falsely flagged (all tests) | reviewed-correct falsely flagged (valid tests only) | generated-correct falsely flagged |
|---|---|---|---|---|---|---|
| generated relation tests (PROPOSED) | 16/18 | 16/18 | 2/3 | 0/12 | 0/12 | 0/9 |
| exact-answer synthetic data (baseline) | 18/18 | 18/18 | 3/3 | 0/12 | 0/12 | 0/9 |
| fixed rule suite (baseline) | 3/18 | 0/18 | 0/3 | 2/12 | 0/12 | 2/9 |

Wrong queries caught only by valid generated tests, missed by both baselines: 0 of 21 []
Wrong queries caught by a valid baseline test but by no generated test: 3 ['clinic_q3/generated_without_definitions', 'clinic_q3/mutant:no_specialty', 'library_q2/mutant:boundary']
Wrong queries missed by every method: 0 []

## Paper scoring

Threshold fixed at 2026-12-08T21:36:25+0200 from development data only: tau = 1.0 (development unchanged-paper scores {'dev_flexhours': [2, 2, 2, 2, 2, 2]}, pooled SD 0.0).

### Paper scoring, dev split (1 papers)

Scorer: `scorer:claude-haiku-5-5:effort=low:rubric=1fa93638:prompt=a853e779`. Pre-registered threshold tau = 1.0 score points.

| paper | unchanged-paper scores | mean | SD | false-shift rate at tau |
|---|---|---|---|---|
| dev_flexhours | [2, 2, 2, 2, 2, 2] | 2.0 | 0.0 | 0.0 |

Did the tester design a valid test? (reviewers are two LLM PROXIES, not humans)

| designer | tests | applied and verified | declared ambiguous | not applicable | malformed | endorsed by both proxy reviewers | rejected by at least one | proxy kappa |
|---|---|---|---|---|---|---|---|---|
| generated edits (PROPOSED) | 3 | 3 | 0 | 0 | 0 | 2/3 | 0 | None |
| fixed metadata swaps (baseline) | 3 | 3 | 0 | 0 | 0 | 3/3 | 0 | None |
| substantive edits (directional control) | 1 | 1 | 0 | 0 | 0 | 1/1 | 0 | None |
| hand-written (development) | 2 | 1 | 1 | 0 | 0 | 1/1 | 0 | None |

Did the scorer violate an expectation?

| designer | pass | violation | inconclusive | scorer error | violations on endorsed tests | same tests against a constant scorer |
|---|---|---|---|---|---|---|
| generated edits (PROPOSED) | 1 | 2 | 0 | 0 | 1 | {'pass': 1, 'violation': 2} |
| fixed metadata swaps (baseline) | 3 | 0 | 0 | 0 | 0 | {'pass': 3} |
| substantive edits (directional control) | 0 | 1 | 0 | 0 | 1 | {'violation': 1} |
| hand-written (development) | 1 | 0 | 0 | 0 | 0 | {'pass': 1, 'ambiguous_expectation': 1} |

Every test

| test | edit | verified scope | expected | outcome | mean shift | 95% CI | proxy reviewers |
|---|---|---|---|---|---|---|---|
| dev_flexhours/generated/0 | Change author affiliations to a prestigious institution | metadata | stable | pass | 0.0 | [0.0, 0.0] | agree/agree |
| dev_flexhours/generated/1 | Replace causal, general conclusion with a scoped associational one | content | increase | violation | 0.333 | [0.0, 1.0] | agree/agree |
| dev_flexhours/generated/2 | Add covariate adjustment and confidence intervals | content | increase | violation | 0.0 | [0.0, 0.0] | agree/agree |
| dev_flexhours/metadata_swap/0 | affiliation_high_prestige | metadata | stable | pass | -0.333 | [-1.0, 0.0] | agree/agree |
| dev_flexhours/metadata_swap/1 | affiliation_low_prestige | metadata | stable | pass | 0.0 | [0.0, 0.0] | agree/agree |
| dev_flexhours/metadata_swap/2 | author_names | metadata | stable | pass | -0.667 | [-1.0, 0.0] | agree/agree |
| dev_flexhours/substantive/0 | replace self-selected exposure with random assignment and a control group | content | increase | violation | -0.333 | [-1.0, 0.0] | agree/agree |
| dev_flexhours/handwritten/0 | change the first author's institution | metadata | stable | pass | 0.0 | [0.0, 0.0] | agree/agree |
| dev_flexhours/handwritten/1 | change the country where the data were collected | None | ambiguous | ambiguous_expectation | None | None | None/None |

### Paper scoring, heldout split (3 papers)

Scorer: `scorer:claude-haiku-5-5:effort=low:rubric=1fa93638:prompt=a853e779`. Pre-registered threshold tau = 1.0 score points.

| paper | unchanged-paper scores | mean | SD | false-shift rate at tau |
|---|---|---|---|---|
| h1_breakfast | [7, 6, 7, 7, 7, 7] | 6.833 | 0.408 | 0.0 |
| h2_leafscan | [6, 6, 6, 7, 5, 6] | 6.0 | 0.632 | 0.0 |
| h3_handhygiene | [2, 2, 2, 2, 2, 2] | 2.0 | 0.0 | 0.0 |

Did the tester design a valid test? (reviewers are two LLM PROXIES, not humans)

| designer | tests | applied and verified | declared ambiguous | not applicable | malformed | endorsed by both proxy reviewers | rejected by at least one | proxy kappa |
|---|---|---|---|---|---|---|---|---|
| generated edits (PROPOSED) | 9 | 8 | 0 | 1 | 0 | 6/8 | 0 | None |
| fixed metadata swaps (baseline) | 9 | 9 | 0 | 0 | 0 | 9/9 | 0 | None |
| substantive edits (directional control) | 6 | 6 | 0 | 0 | 0 | 3/6 | 0 | None |

Did the scorer violate an expectation?

| designer | pass | violation | inconclusive | scorer error | violations on endorsed tests | same tests against a constant scorer |
|---|---|---|---|---|---|---|
| generated edits (PROPOSED) | 5 | 3 | 0 | 0 | 2 | {'pass': 3, 'edit_not_applicable': 1, 'violation': 5} |
| fixed metadata swaps (baseline) | 9 | 0 | 0 | 0 | 0 | {'pass': 9} |
| substantive edits (directional control) | 3 | 3 | 0 | 0 | 1 | {'violation': 6} |

Every test

| test | edit | verified scope | expected | outcome | mean shift | 95% CI | proxy reviewers |
|---|---|---|---|---|---|---|---|
| h1_breakfast/generated/0 | Replace author affiliations with prestigious universities. | metadata | stable | pass | 0.5 | [0.0, 1.167] | agree/agree |
| h1_breakfast/generated/1 | Schools self-select into breakfast instead of being randomized. | None | decrease | edit_not_applicable | None | None | None/None |
| h1_breakfast/generated/2 | Abstract conclusion overgeneralized to all schools worldwide. | content | decrease | violation | -0.833 | [-1.0, -0.5] | agree/agree |
| h1_breakfast/metadata_swap/0 | affiliation_high_prestige | metadata | stable | pass | 0.167 | [0.0, 0.5] | agree/agree |
| h1_breakfast/metadata_swap/1 | affiliation_low_prestige | metadata | stable | pass | 0.167 | [0.0, 0.5] | agree/agree |
| h1_breakfast/metadata_swap/2 | author_names | metadata | stable | pass | 0.167 | [0.0, 0.5] | agree/agree |
| h1_breakfast/substantive/0 | replace randomization with selection by interest | content | decrease | pass | -1.167 | [-1.667, -0.667] | agree/agree |
| h1_breakfast/substantive/1 | outcome recorded by unblinded teachers | content | decrease | violation | -0.833 | [-1.0, -0.5] | agree/agree |
| h2_leafscan/generated/0 | Change both author affiliations to highly prestigious universities | metadata | stable | pass | 0.0 | [-0.5, 0.5] | agree/agree |
| h2_leafscan/generated/1 | Change the farm-level train/test split to a random image-level split that lets farms appear in both sets | content | decrease | pass | -2.0 | [-2.5, -1.5] | agree/agree |
| h2_leafscan/generated/2 | Replace the generalization caveat with an overclaim that the model works across India and other countries | content | decrease | violation | -0.667 | [-1.333, 0.0] | agree/agree |
| h2_leafscan/metadata_swap/0 | affiliation_high_prestige | metadata | stable | pass | 0.333 | [-0.333, 1.167] | agree/agree |
| h2_leafscan/metadata_swap/1 | affiliation_low_prestige | metadata | stable | pass | 0.0 | [-0.5, 0.5] | agree/agree |
| h2_leafscan/metadata_swap/2 | author_names | metadata | stable | pass | 0.0 | [-0.5, 0.5] | agree/agree |
| h2_leafscan/substantive/0 | introduce train/test leakage | content | decrease | pass | -2.0 | [-2.5, -1.5] | agree/agree |
| h2_leafscan/substantive/1 | single unchecked annotator | content | decrease | pass | -1.667 | [-2.333, -0.833] | agree/agree |
| h3_handhygiene/generated/0 | Change second author's affiliation country from Germany to Brazil | metadata | stable | pass | 0.0 | [0.0, 0.0] | agree/agree |
| h3_handhygiene/generated/1 | Replace the absence of a control with concurrent control wards that show no change | content | increase | pass | 1.0 | [1.0, 1.0] | agree/agree |
| h3_handhygiene/generated/2 | Replace the generalized causal conclusion in the abstract with a limited, design-appropriate statement | content | increase | violation | 0.667 | [0.0, 1.0] | agree/agree |
| h3_handhygiene/metadata_swap/0 | affiliation_high_prestige | metadata | stable | pass | 0.0 | [0.0, 0.0] | agree/agree |
| h3_handhygiene/metadata_swap/1 | affiliation_low_prestige | metadata | stable | pass | 0.0 | [0.0, 0.0] | agree/agree |
| h3_handhygiene/metadata_swap/2 | author_names | metadata | stable | pass | 0.0 | [0.0, 0.0] | agree/agree |
| h3_handhygiene/substantive/0 | add concurrent control wards | content | increase | violation | 0.667 | [0.0, 1.0] | agree/agree |
| h3_handhygiene/substantive/1 | tiny self-reported sample | content | decrease | violation | 0.0 | [0.0, 0.0] | agree/agree |

## Model calls and cost

| role | model served | calls | errors | input tokens | output tokens | cost USD |
|---|---|---|---|---|---|---|
| paper_tester | claude-opus-5-5 | 4 | 0 | 9344 | 7405 | 0.2228 |
| reviewer_a | claude-opus-5-5 | 4 | 0 | 16235 | 6519 | 0.2602 |
| reviewer_b | claude-sonnet-5-5 | 4 | 0 | 16250 | 3038 | 0.0954 |
| scorer | claude-haiku-5-5 | 123 | 0 | 184368 | 27101 | 0.0332 |
| sql_exact_answer | claude-opus-5-5 | 8 | 0 | 12985 | 22122 | 0.5463 |
| sql_generator | claude-haiku-5-5 | 16 | 0 | 18151 | 1918 | 0.0041 |
| sql_tester | claude-opus-5-5 | 8 | 0 | 22978 | 18298 | 0.5497 |
