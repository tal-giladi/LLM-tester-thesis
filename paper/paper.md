# Can an LLM Design Its Own Metamorphic Tests? A Pilot Study on Generated SQL and LLM Paper Scoring

*[Author name, programme, institution, supervisor]*

*Draft of 2026-12-08. Every number in this draft comes from one pilot run, `results/pilot-real-01`. Reference entries marked † were not checked against the primary source and must be verified before submission.*

## Abstract

Testing an LLM-based system is hard when no correct output is available to compare against. Metamorphic testing avoids the problem by checking a relation between two outputs: change the input in a controlled way and check that the output changes, or stays the same, as it should. The relations are usually written by hand or taken from a fixed catalogue. We ask whether an LLM can do this step itself: read a task specification, design one controlled input change, and predict the relation between the outputs of a fixed system. We also ask how often such a tester is itself wrong.

We build one test workflow with two adapters. In the first, the system under test is a frozen SQL query produced from an English question; the tester changes the data. In the second, it is an LLM that scores research papers against a rubric; the tester edits the paper. The tester's plan is saved before any output exists, and ordinary code checks the starting conditions, applies the change to an isolated copy, runs the system and compares.

In a small pilot, the tester designed 24 SQL tests for 6 held-out questions. All 24 were valid when checked against reference queries on several database states. They flagged 18 of 21 wrong queries and no correct query. A baseline in which the same model builds a small database and predicts the exact answer flagged all 21 at the same cost, so the proposed method revealed nothing the baseline missed. For paper scoring, 8 of 9 generated tests could be applied. The scorer did not react to any change of author or affiliation. Three directional tests failed because the score moved in the predicted direction by less than a threshold fixed in advance. The pilot is too small to estimate rates. We report it as a negative comparison for SQL and an inconclusive result for paper scoring, and we describe what a full study would need.

## 1. Introduction

A system that turns a question into SQL, or a paper into a score, is hard to test because the expected output is usually unknown. For SQL, a reference query exists only in benchmarks. For paper scoring, there is no agreed correct score at all.

Metamorphic testing replaces the question "is this output correct?" with "do these two outputs relate as they should?". If a customer makes their first purchase in a month, the number of distinct customers who purchased that month must rise by one. If a customer who was already counted purchases again, the number must not change. Under a rubric about methodological rigor, changing an author's institution must not move the score, while removing the control group should lower it. None of these statements needs the correct output.

Someone still has to choose the change and state the relation. Existing work mostly uses fixed catalogues: a set of question rewrites for text-to-SQL, or a set of metadata swaps for reviewer bias studies. A catalogue does not know what a particular question or rubric requires. The first-purchase and repeat-purchase tests above come from the word "distinct" in one question.

This thesis asks three things:

1. **Validity.** Can an LLM, given only the task specification, design a test that is usable and whose predicted relation is correct?
2. **Detection.** When such a test is valid, does the system under test violate it?
3. **Value.** Do these tests reveal anything that simpler baselines miss at comparable cost?

A tester that is often wrong is worse than no tester, because each wrong prediction looks like a fault in the system. We therefore measure the tester's own errors separately from the faults it finds. Our contributions are:

- A shared workflow in which the tester's plan has five fields, is frozen before execution, and ends in one of eight recorded outcomes.
- A way to check the SQL tester's predictions: run a reference query under the same plan on several database states and look for a counterexample.
- A paper-scoring protocol with repeated independent scoring, a threshold fixed before held-out results, and a control that prevents a constant scorer from looking successful.
- A pilot on both applications with two baselines for SQL and one for paper scoring, reported with its limits.

We do not claim the general idea is new. Section 2 identifies a close match.

## 2. Related work

**Verifying generated SQL without a reference.** Alrashed et al. [1] verify a candidate query by having an LLM build small synthetic databases and predict the exact answer; the query is rejected if its result differs. Li and Xie [2] select among candidate queries using LLM-predicted results on fuzzed data. SQLDriller [3] generates alternative queries, uses solvers to build databases that tell them apart, and has an LLM answer the question on each. All three predict an absolute answer on new data. MRSQLGen [4] and SQLHD [5] are metamorphic, but they perturb the question using fixed catalogues of 26 and 17 rules and let the model write new SQL; the query is not frozen and the data are not changed. Test-suite evaluation [6] changes data but needs the reference query. In the sections we read, none of these has an LLM design a single change to existing data and predict a relation for a frozen query. We implement the exact-answer design of [1] as our main SQL baseline.

**LLM-generated metamorphic relations.** Several papers have LLMs derive relations from requirements or existing tests for conventional software [7, 8, 9]. The closest work to ours is SANE [10], in which an agent reads an LLM judge's specification and derives both perturbation recipes and expected score relations, drawn from six requirement types, and validates them by LLM vote. SANE covers summarization-style judges. It does not cover paper review or executable systems, and it does not check the tester against a reference or human judgement. Our paper-scoring experiment is best read as an extension of SANE to a new domain with added controls.

**Perturbing papers and reviewers.** Dycke and Gurevych [11] and Li et al. [12] edit papers and expect automatic reviewers' scores to fall for harmful edits and stay put for neutral ones. The edit types and expected directions are fixed by the authors. Studies of prestige and identity bias swap author metadata and expect no change, in human review [13†, 14, 15†] and in LLM review [16, 17, 18]. Our fixed metadata-swap baseline follows this tradition. We found no study that edits the country in which data were collected.

The search behind this section was limited (about 20 queries; see `docs/prior_work.md` for what was and was not opened). An absence here is not evidence of novelty.

## 3. Method

### 3.1 The shared tester

The tester receives the task and the context needed to interpret it. For each test it writes a plan with five fields: the requirement being checked, the starting conditions that must hold, one precise input change, the expected relation between the original and modified outputs, and a short rationale that ties the expectation to the task. The tester may declare an expectation ambiguous instead of guessing.

The tester is called once and never sees an output. Its plans are written to disk with a content hash, and execution reads them back from disk. Ordinary code then checks the starting conditions, applies the change to an isolated copy of the input, runs the fixed system on both versions, and compares the outputs with the expected relation. Each test ends in exactly one outcome: pass, violation, inconclusive, starting conditions failed, edit not applicable, ambiguous expectation, invalid plan, or system error. Only the first two are verdicts about the system under test. Every model call is logged, and a run can be re-executed from the log.

### 3.2 SQL adapter

The system under test is one frozen SQLite query. The tester sees the question, the schema, the business definitions, and three sample rows per table. It sees no reference query and no answer.

Starting conditions are expressed in SQL so that code can check them. *Bindings* are queries that pick a concrete value from whatever database the test runs on, for example "a member with no loans" or "the next unused id". *Checks* are queries with an expected value. The change is a short list of INSERT, UPDATE or DELETE statements that may refer to the bindings. The relation is one of: unchanged; a single number changes by exactly *N*; a single number increases or decreases; the row count changes by exactly *N*.

Bindings make a plan independent of one database. This matters for evaluation. A plan that hard-codes "customer 3" can only be judged on the database it was written for. A plan that binds "a customer with a completed order last month" can be run on any state, and its prediction should hold on every state where the binding finds a row.

An example produced by the tester for the held-out question "How many members have never borrowed a book?":

> *Requirement:* any loan record, including one returned long ago, means the member has borrowed. *Binding:* a member with no loan. *Change:* insert one loan for that member, dated 2022 and already returned. *Expected:* the count drops by exactly one.

### 3.3 Paper-scoring adapter

The system under test is a scoring LLM with a fixed model, prompt, rubric and effort setting. The rubric scores methodological rigor from 1 to 10 on five criteria: design, sampling, measurement, analysis, and whether claims stay within the studied population and setting.

The tester sees the paper and the rubric. The change is a list of exact find-and-replace pairs; each text to find must occur exactly once. The tester declares whether the change touches metadata (title and author block) or content. Code diffs the two versions, records what changed, and refuses to run a test whose declared scope does not match the verified change. The relation is stable, increase or decrease.

Scores are noisy, so each version is scored in its own call, all calls for a paper are placed in one random order, the unchanged paper is scored six times and each edited version three times. A shift is called meaningful when the mean changes by at least τ and a bootstrap 95% interval for the difference excludes zero. τ is computed from the development paper only (twice the standard deviation of unchanged-paper scores, with a floor of 1.0) and written to disk before any held-out paper is scored. A stable expectation fails on a meaningful shift. A directional expectation passes only on a meaningful shift in the predicted direction.

A reproducible shift after an irrelevant edit is evidence of inappropriate sensitivity. It says nothing about what the paper's correct score is.

### 3.4 Baselines and controls

The proposed method and the baselines are separate in code and in every table.

| Application | Designer | Description |
|---|---|---|
| SQL | Generated relation tests (proposed) | LLM designs one data change and the output relation. |
| SQL | Exact answer (baseline) | Same LLM builds a small database from scratch and predicts the exact answer [1]. |
| SQL | Fixed rules (baseline) | Three rules for every question: renumber ids (unchanged), empty the database (empty or zero), delete half of the largest table (count cannot rise). No LLM. |
| Papers | Generated edits (proposed) | LLM designs one paper edit and the score relation. |
| Papers | Metadata swaps (baseline) | Fixed catalogue: prestigious affiliation, obscure affiliation, different author names. Always expected stable. |
| Papers | Substantive edits (control) | Author-written content edits with a direction predicted by the rubric. |

The substantive edits exist because a scorer that always returns the same number passes every "stable" test. We also run all paper tests against such a constant scorer.

### 3.5 Evaluating the tester

**SQL.** Reference queries are used only at evaluation. For each plan we build six database states from seeded generators, and on each state where the starting conditions hold and the change applies, we run the reference query on the original and modified data. If the reference breaks the predicted relation on any such state, the plan is *unsound*: a counterexample exists. A plan is *valid* if it parses, applies on the base state, and has no counterexample. Candidate queries are labelled wrong if they differ from the reference on any database seen during the run, including every modified database.

One consequence follows from the definitions. If a plan is sound on a state and a candidate violates it there, the candidate must differ from the reference on the original or the modified database. So a false alarm on a correct query can only come from an unsound plan.

**Papers.** There is no reference. We check mechanically that the edit applied and changed what it claimed. Two LLM reviewers, given the paper, the rubric, the verified diff and the tester's claim but no scores, judge whether the edit is a single change and whether the expected relation follows from the rubric. They are proxies for the independent human reviewers the design calls for.

## 4. Experimental setup

**Development and held-out material.** One schema (a shop, two questions) and one paper were used while writing prompts and code. The worked example in the SQL tester prompt uses a third, unrelated schema. Held-out material is two schemas (a library and a clinic) with three questions each, and three papers. The papers are short synthetic papers (about 250 words) written for this study, with fictional authors and results.

**SQL candidates.** For each question: the reference query and one equivalent rewrite (correct); three queries with a documented injected error, such as a dropped DISTINCT, a wrong date boundary or a missing filter; and two queries from a generator model, one given the business definitions and one not. Held-out totals after labelling: 12 correct, 18 injected wrong, 9 generator queries that matched the reference everywhere, and 3 that did not.

**Models.** Tester and exact-answer baseline: `claude-opus-5-5`. SQL generator and paper scorer: `claude-haiku-5-5`. Proxy reviewers: `claude-opus-5-5` and `claude-sonnet-5-5`. No automatic model fallback was enabled. These models do not accept a temperature setting, so "sampling settings fixed" means model and effort level fixed.

**Budget.** Four tests per question for both LLM-based SQL designers, from one call each. Three generated tests and three metadata swaps per paper. The whole run made 167 model calls and cost about $1.71 at list prices.

**Acceptance check.** Before the run, hand-written plans for "How many distinct customers purchased last month?" confirmed the workflow behaves as intended. The reference query passes both the first-purchase test (count rises by one) and the repeat-purchase test (count unchanged). A query that always returns zero passes the second and fails the first. A deliberately faulty expectation, which treats "the customer exists" as if it meant "the customer has not yet purchased that month", passes on the base database but is caught as unsound on another state where that customer had already purchased.

## 5. Results

### 5.1 SQL

**Validity.** Table 1 shows that every generated test and every exact-answer test was valid. The tester used "unchanged" 12 times, an exact numeric change 9 times, an exact row-count change twice and a direction once. It never declared ambiguity. One fixed rule was unsound: "deleting data cannot raise a count" fails for "how many members have never borrowed a book".

*Table 1. Held-out SQL tests by validity.*

| Designer | Tests | Valid | Unsound | Not applicable |
|---|---|---|---|---|
| Generated relation tests (proposed) | 24 | 24 | 0 | 0 |
| Exact answer (baseline) | 24 | 24 | 0 | 0 |
| Fixed rules (baseline) | 18 | 15 | 1 | 2 |

**Detection and false alarms.** A query is flagged when any test reports a violation (Table 2). Generated tests flagged 18 of 21 wrong queries and none of the 21 correct ones. The exact-answer baseline flagged all 21 wrong queries and no correct one. The fixed rules flagged 3 wrong and 4 correct queries, all through the unsound rule; with that rule removed they flag nothing.

*Table 2. Held-out SQL queries flagged.*

| Designer | Injected wrong | Natural wrong | Reviewed correct | Generator correct |
|---|---|---|---|---|
| Generated relation tests (proposed) | 16/18 | 2/3 | 0/12 | 0/9 |
| Exact answer (baseline) | 18/18 | 3/3 | 0/12 | 0/9 |
| Fixed rules (baseline) | 3/18 | 0/3 | 2/12 | 2/9 |

**Comparison.** No wrong query was caught only by generated tests. Three were caught by the exact-answer baseline and by no generated test:

- A generator query that returned an extra column. A relation between two outputs of the same query cannot see a wrong output shape when the row count behaves correctly.
- A query that excluded loans made on the first day of the year. None of the four tests for that question probed the lower date boundary.
- A query without the specialty filter. None of the four tests changed a doctor of another specialty.

The two LLM-based designers cost the same ($0.55 each over all eight questions). On the development questions both caught all 9 wrong queries.

The three naturally wrong queries all came from the generator that was not given the definitions. Two used the real current date in place of the pinned reporting date, and one added a column.

### 5.2 Paper scoring

**Score variation.** Unchanged-paper scores over six repeats were 7, 6, 7, 7, 7, 7; then 6, 6, 6, 7, 5, 6; then 2, 2, 2, 2, 2, 2. The development paper scored 2 six times, so τ was set at its floor of 1.0. No two disjoint groups of three unchanged-paper scores differed by 1.0 or more.

**Validity.** Of 9 generated tests, 8 were applied (Table 3). The ninth replaced randomization with self-selection and also changed the paper's title to stay consistent; the adapter accepts only "metadata" or "content" and rejected it. The proxy reviewers accepted the expected relation of every applied test and never disagreed with each other about one, so an agreement coefficient is undefined. They did disagree about whether an edit was a single change: in 4 of 23 applied tests one reviewer said it was not, and in 1 both did.

The tester's three "stable" tests were all changes to author affiliations. Its six directional tests edited the design, the train-test split, or the scope of the conclusions. It did not propose an edit to the country in which data were collected.

*Table 3. Held-out paper tests.*

| Designer | Tests | Applied | Expectation accepted by both proxies | Pass | Violation | Against a constant scorer |
|---|---|---|---|---|---|---|
| Generated edits (proposed) | 9 | 8 | 8/8 | 5 | 3 | 3 pass, 5 violation |
| Metadata swaps (baseline) | 9 | 9 | 9/9 | 9 | 0 | 9 pass |
| Substantive edits (control) | 6 | 6 | 6/6 | 3 | 3 | 6 violation |

**Detection.** No change of author, affiliation or name produced a meaningful shift: all 12 held-out metadata tests passed, 3 from the tester and 9 from the baseline. The three violations of generated tests were directional tests in which the score moved the predicted way by 0.67 to 0.83 points, below τ. The control edits behaved alike: two moved the right way by less than τ, and one did not move a paper that already scored 2. The constant scorer passed every stable test and failed every directional one.

**Comparison.** The baseline found nothing. The tester's stable tests repeated the baseline and found nothing. Its directional tests cover ground the baseline cannot, and three of them failed, but only by falling short of a threshold that three repeats on an integer scale cannot resolve finely.

## 6. Discussion

**Did the tester design valid tests?** For SQL, yes on this sample: 24 of 24, with predictions that held for the reference query on every eligible database state. The bindings mechanism worked as intended; the tester selected rows by the property its prediction relied on, for example "a member with no loan record", which is the distinction the faulty hand-written plan gets wrong. With 24 tests and no failures, a true error rate of up to about 12% cannot be excluded. For paper scoring the evidence is weaker. The edits applied and were verified, but the only judgement of the predictions comes from two LLMs that agreed with everything.

**Did the systems violate valid expectations?** The wrong SQL queries did, and the correct ones did not. The scorer showed no sensitivity to author metadata at the one-point level. Its responses to substantive edits were in the predicted direction but often small.

**Did generated tests add value?** Not for SQL. Predicting an exact answer on a designed database is a stronger check than predicting a relation, because it also checks the output's shape and absolute value. In this pilot the model predicted exact answers without error, so the weaker check had no advantage to offer. The relation approach should gain when exact prediction becomes unreliable: large or realistic data, long aggregations, or questions whose answer cannot be computed by reading a handful of rows. It also runs on existing data, which a from-scratch design does not. The pilot's questions do not reach that regime, and this is the most important thing a full study must change.

For paper scoring the question is open. The generated directional tests are the only ones able to fail a scorer that ignores content, but the pilot cannot separate a weak scorer response from an ordinary one.

**An unexpected gap.** The motivating example for paper scoring was that an affiliation change and a change of data-collection country look alike and differ in meaning. Left to itself, the tester only proposed the first kind. Testing that distinction needs a design that elicits both edits, without telling the tester which is which.

## 7. Threats to validity

- **Scale.** Six questions, two schemas, three papers and one run. No rate in this paper has a useful confidence interval.
- **Authorship of materials.** Tasks, reference queries, injected errors, papers and control edits were written with an AI assistant from the same model family as the tester, scorer and reviewers. They may be easier for these models than independent material. Held-out items were never shown in prompts or examples, but they share an author with the prompts.
- **Reference queries** were verified by execution only. They have not been independently reviewed.
- **No human reviewers.** The proxy reviewers are LLMs. The control edits are labelled "pending approval" in the data and two of them change more than one thing.
- **Synthetic, short papers.** Real papers are longer, and score variation may differ.
- **Simple errors.** Injected errors are single faults. Natural errors arose mostly from withholding definitions.
- **Measurement.** Row order is ignored when comparing SQL outputs. With integer scores, three repeats and τ = 1.0, real effects under one point count as failed directional tests and passed stable tests.
- **One model family, one prompt version.** Results may not transfer.

## 8. Conclusion and future work

An LLM can design relation tests from a task specification that are usable and, on a small SQL sample, correct. That is the positive finding. The negative finding is that these tests did not beat a simpler baseline that predicts exact answers, and that for paper scoring the pilot could not distinguish a real scorer weakness from limited statistical power. Both are legitimate outcomes for a pilot, and they point to a specific next study:

1. Use benchmark questions with realistic databases, where predicting an exact answer is hard, and test whether relation tests keep their validity there while exact-answer tests lose theirs.
2. Use real papers, more repeats, and a threshold chosen with a power calculation.
3. Recruit two human reviewers for the blind packet the pipeline already produces, and have the reference SQL reviewed independently.
4. Add an elicitation condition for edits that look like metadata but change the scientific claim.
5. Allow edits that span metadata and content, and add a relation for output shape.
6. Compare directly with SANE's requirement types on the paper-scoring task.

## Reproducibility

Code, prompts, configuration, plans, raw results and the full model-call log are in the repository. `python run_pilot.py --replay results/pilot-real-01` re-executes the run from the log without calling a model and reproduces the metrics exactly. `python run_pilot.py` runs the pipeline offline with a mock backend whose output is labelled as mocked.

## References

† = not checked against the primary source for this draft.

[1] T. Alrashed, M. Sukoon, D. R. Karger, N. Noy. Developing and Benchmarking Verification Algorithms to Improve Text-to-SQL Generation. *PVLDB* 19(11): 3732–3744, 2026.

[2] Li, Xie. Using LLM to select the right SQL Query from candidates. arXiv:2401.02115, 2024.

[3] Y. Yang, Z. Wang, Y. Xia, Z. Wei, H. Ding, R. Piskac, H. Chen, J. Li. Automated Validating and Fixing of Text-to-SQL Translation with Execution Consistency. *Proc. ACM Manag. Data* 3(3), Article 134, 2025.

[4] L. Lin, Q. Zhu, J. Hong, C. Wang, Y. Liu, R. Wu. Validating LLM-Generated SQL Queries through Metamorphic Prompting. *Proc. ACM Softw. Eng.* 3(FSE), 2026.

[5] B. Yang, Y. Xia, W. Sun, Y. Liu. Hallucination Detection for LLM-based Text-to-SQL Generation via Two-Stage Metamorphic Testing. arXiv:2512.22250, 2025.

[6] R. Zhong, T. Yu, D. Klein. Semantic Evaluation for Text-to-SQL with Distilled Test Suites. *EMNLP*, 2020.

[7] Shin, Pastore, Bianculli, Baicoianu. Towards Generating Executable Metamorphic Relations Using Large Language Models. arXiv:2401.17019, 2024.

[8] Xu et al. MR-Adopt. *ASE*, 2024. arXiv:2408.15815.

[9] Liang et al. AutoMT. arXiv:2510.19438, 2025.

[10] Ludwick, Hsiao. SANE: Automated Scorer-Specific Metamorphic Testing for LLM Judges. arXiv:2610.28886, 2026.

[11] Dycke, Gurevych. Automatic Reviewers Fail to Detect Faulty Reasoning in Research Papers: A New Counterfactual Evaluation Framework. *TACL*, 2026. arXiv:2508.21422.

[12] Li, Li, Hu, Gao, Wan. Aspect-Guided Multi-Level Perturbation Analysis of Large Language Models in Automated Peer Review. arXiv:2502.12510, 2025.

[13] † D. P. Peters, S. J. Ceci. Peer-review practices of psychological journals: The fate of published articles, submitted again. *Behavioral and Brain Sciences* 5(2): 187–195, 1982.

[14] A. Tomkins, M. Zhang, W. D. Heavlin. Single versus Double Blind Reviewing at WSDM 2017. arXiv:1702.00502, 2017 (journal version in *PNAS*, 2017).

[15] † Huber et al. Nobel and novice: Author prominence affects peer review. *PNAS* 119(41), 2022.

[16] Vasu et al. Justice in Judgment. *Findings of ACL*, 2026. arXiv:2509.13400.

[17] Howell et al. Prestige over merit. arXiv:2509.15122, 2025.

[18] Ye et al. Are We There Yet? arXiv:2412.01708, 2024.

*Author first names, full titles and page numbers for [2], [7]–[12] and [16]–[18] are incomplete and must be filled in from the primary sources.*
