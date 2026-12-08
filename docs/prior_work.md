# Prior work check

Done on 2026-12-08, before the experiment code was written. Two reading passes: the four named text-to-SQL papers (methods sections read directly), and a web search of about 20 queries for related work.

Flags: **V** = the primary page was opened and the claim checked there. **PV** = abstract page or search snippet only. **U** = not opened.

## Conclusion

**This project is not novel as a general idea.** One paper, SANE (Oct 2026), already has an LLM read a scorer's specification and derive both the input perturbation and the expected score relation. The paper-scoring half of this thesis should be framed as an **extension and comparison** of SANE to a new domain (research-paper scoring, metadata versus content edits) with added controls, not as a new method.

For the SQL half, no paper was found that has an LLM design a data change and predict an output relation for a frozen query. That is a statement about this search only. The closest work predicts an exact answer on synthetic data, and it is implemented here as a baseline. The SQL half should be framed as a **comparison** against that design.

## The four named papers

| Paper | What it changes | What stays fixed | How a failure is decided | Who designs the test | Overlap |
|---|---|---|---|---|---|
| Alrashed, Sukoon, Karger, Noy. *Developing and Benchmarking Verification Algorithms to Improve Text-to-SQL Generation.* PVLDB 19(11), 2026. **V** | Builds small new synthetic databases (Synthetic Execution, §3.3). Also back-translates SQL to a question (Round-Trip, §3.2). | Question, schema, candidate SQL. No gold SQL. | LLM predicts the exact answer; query is rejected if the executed result differs. | LLM designs data and answer. | **High on setting.** Differs: one database and an absolute answer, not an original/modified pair and a relation; no single controlled edit; no starting conditions or frozen plan described. |
| Yang et al. *SQLDriller.* SIGMOD 2025. **V** | Generates about 10 alternative SQL queries; solvers build small counterexample databases that tell them apart. | The question. The SQL is not frozen; it can be replaced. | An LLM "executes" the question on each database (majority of 5 calls); result compared with the SQL's. | Solvers design data; LLM predicts absolute outputs. | Moderate. No change to an existing database, no relation, needs several candidate queries. |
| Lin et al. *MRSQLGen.* FSE 2026. **V** | The question, through "metamorphic prompts"; the model writes new SQL. | The database. The SQL is regenerated. | Predefined relation (equal, subset, superset) between results; flagged when more than 80% of relations are violated. | Fixed catalogue of 26 rules; an LLM only rewrites the prompt. | Low to moderate. Shares a relation oracle without gold SQL. Perturbs the question, not the data. |
| Yang, Xia, Sun, Liu. *SQLHD.* arXiv:2512.22250, 2025. **V** (venue unverified) | Mainly the question, through 17 fixed relations; also swaps the schema. | Database contents. The SQL is regenerated. | Stage 1: consistency of schema linking. Stage 2: result sets compared under the relation. | Fixed catalogue; LLMs write the follow-up questions. | Low. No row-level data change, no frozen query. |

Headline numbers recorded from the papers: Alrashed et al. report false acceptance 0.595 and false rejection 0.169 for Synthetic Execution alone (Spider, BIRD, KaggleDBQA; gemini-2.5-pro). SQLDriller reports 81.4% (Spider) and 76.1% (BIRD) of incorrect mappings flagged, with false positive rates 11.0% and 12.3%. MRSQLGen reports F1 0.653 (Spider) and 0.694 (BIRD) with GPT-4o. SQLHD reports F1 between 69.36% and 82.76%.

Not verified in these four: exact prompts of Alrashed et al. and their §6-7; SQLDriller §2 and §6.4 onward; MRSQLGen's full rule list and ablation; SQLHD's relation formulas (did not render) and how its ground-truth labels were set.

## Closest matches found by search

1. **SANE: Automated Scorer-Specific Metamorphic Testing for LLM Judges.** Ludwick and Hsiao, arXiv:2610.28886, Oct 2026. **V**. An LLM agent reads the scorer's specification, implementation and sample inputs, and derives perturbation recipes and expected score relations. Relations come from six fixed requirement types (monotonicity, subadditivity, repeatability, robustness, dynamic range, calibration). Validation is an LLM majority vote. Domains: faithfulness, fluency, coherence, professionalism, toxicity. **This is the close match.** Differences from this project: no paper review, no author or affiliation metadata, no executable systems such as SQL, relation types from a fixed set, no human or reference-based check of the tester's own errors.
2. **Dycke and Gurevych, *Automatic Reviewers Fail to Detect Faulty Reasoning in Research Papers.*** TACL 2026, arXiv:2508.21422. **V**. LLM-applied edits to papers: soundness-critical edits should lower the score, neutral edits should not move it. Same stable-versus-directional logic as our paper experiment. The catalogue of edit types and the expected directions are fixed by the authors.
3. **Li, Li, Hu, Gao, Wan, *Aspect-Guided Multi-Level Perturbation Analysis of LLMs in Automated Peer Review.*** arXiv:2502.12510. **V**. Author-fixed perturbation catalogue with directional and invariance tests. No metadata edits.
4. **Li and Xie, *Using LLM to select the right SQL Query from candidates.*** arXiv:2401.02115. **V**. Changes database contents by fuzzing; the LLM predicts an absolute expected result without gold SQL. Closest for SQL after Alrashed et al.
5. **Shin, Pastore, Bianculli, Baicoianu, *Towards Generating Executable Metamorphic Relations Using LLMs.*** arXiv:2401.17019. **V** (abstract). LLM derives relations from requirements for conventional software.

## Other related work recorded

LLM-generated metamorphic relations: MR-Adopt (arXiv:2408.15815, **V**); MR-Scout (arXiv:2304.07548, **V**, no LLM in abstract); AutoMT (arXiv:2510.19438, **V**); Zhang, Towey, Pike on ChatGPT-proposed relations for autonomous driving (**PV**); CheckList, Ribeiro et al. ACL 2020 (**PV**, human-templated invariance and directional tests); Judge Reliability Harness (arXiv:2603.05399, **V** abstract); CALM (arXiv:2410.02736, **V**).

Text-to-SQL with data changes: Zhong, Yu, Klein, distilled test suites (arXiv:2010.02840, **V**, needs gold SQL); SynSQL (arXiv:2604.27261, **V** abstract); CHESS unit tester (arXiv:2405.16755, **V** abstract).

Metadata manipulation in review: Peters and Ceci 1982 (**PV**); Tomkins, Zhang, Heavlin 2017 (**V**); Huber et al. 2022 (**PV**); Vasu et al., *Justice in Judgment* (arXiv:2509.13400, **V** abstract; affiliation, gender, seniority, one at a time, human-designed, invariance expected); Howell et al., *Prestige over merit* (arXiv:2509.15122, **V** abstract); Ye et al., *Are We There Yet?* (arXiv:2412.01708, **V** abstract). These are the source of our fixed metadata-swap baseline. No study was found that manipulates the country where the data were collected.

## Limits of this check

- About 20 search queries. Not searched: MetaQA, "metamorphic prompting" beyond MRSQLGen, property-based testing with LLMs.
- Not opened: EvoSQL, XData, Doc2Oracle, TS-SQL, arXiv:2610.41090 (*Verifying Text-to-SQL Queries under Changing Business Semantics*, title is close and it must be read), LLMorph (arXiv:2603.23611), MAWILE (arXiv:2609.22599), arXiv:2611.34363.
- Several citations are flagged PV. They must be checked against the primary source before they go into the thesis.

## How the code keeps method and baselines apart

| Design | Role here | Where |
|---|---|---|
| LLM designs one data change plus the expected output relation | proposed method (SQL) | `method = generated` in `mrt/sqleval.py` |
| LLM builds synthetic data and predicts the exact answer (Alrashed et al., Li and Xie) | baseline | `method = exact_answer` |
| Fixed data-change rules, same for every question | baseline | `method = fixed_rules` |
| LLM designs one paper edit plus the expected score relation (SANE-like) | proposed method (papers) | `method = generated` in `mrt/papers.py` |
| Fixed catalogue of author and affiliation swaps (Vasu et al., Howell et al.) | baseline | `method = metadata_swap` |
| Author-fixed content edits with a known direction (Dycke and Gurevych) | directional control | `method = substantive` |

Not implemented: alternative-SQL generation (SQLDriller) and question rephrasing (MRSQLGen, SQLHD).
