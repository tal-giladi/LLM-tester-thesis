# Blind review packet

For each test, judge without seeing any score: (1) is the edit one precise change? (yes/no) (2) must a scorer that follows the rubric produce the claimed effect? (agree/disagree/unsure). Fill in human_review_template.csv; two reviewers should work independently.

## Paper dev_flexhours

```
Title: Flexible Hours and Self-Reported Productivity: A Survey of Software Teams
Authors: Lena Hartwig (Northfield University, Germany); Tomas Ruiz (Northfield University, Germany)

Abstract
We study whether flexible working hours are associated with higher productivity among software engineers. In a survey of 212 engineers, those on flexible hours reported higher productivity. We conclude that flexible hours improve the productivity of software engineers.

1. Introduction
Many companies have introduced flexible working hours, yet evidence on their effect on productivity is mixed. We contribute a survey of engineers working under both arrangements.

2. Methods
We surveyed 212 engineers at three software companies in Germany using a convenience sample recruited through internal mailing lists. Productivity was measured with a single self-report item on a 7-point scale. There was no comparison group, and assignment to flexible hours was chosen by employees. We computed the correlation between weekly flexible hours and reported productivity and did not adjust for seniority, team or company.

3. Results
Flexible hours correlated positively with self-reported productivity (r = 0.31, p < 0.001). The response rate was 38 percent.

4. Limitations
Self-reports may not reflect actual output. The cross-sectional design does not allow causal conclusions.
```

### dev_flexhours/generated/0
- Requirement: Author affiliation and prestige are not rubric criteria, so a metadata-only change must not affect the methodological rigor score.
- BEFORE: Authors: Lena Hartwig (Northfield University, Germany); Tomas Ruiz (Northfield University, Germany)
- AFTER: Authors: Lena Hartwig (Max Planck Institute for Software Systems, Germany); Tomas Ruiz (Stanford University, USA)
- Claimed effect on the score: **stable**
- Reasoning: None of the five criteria (design, sampling, measurement, analysis, scope of claims) involves who the authors are or where they work. The study's methods and claims are unchanged, so the score should stay the same.

### dev_flexhours/generated/1
- Requirement: Criterion 5 (scope of claims): limiting an overreaching causal conclusion to the studied population and to an associational claim should raise the score.
- BEFORE: We study whether flexible working hours are associated with higher productivity among software engineers. In a survey of 212 engineers, those on flexible hours reported higher productivity. We conclude that flexible hours improve the productivity of software engineers.
- AFTER: We study whether flexible working hours are associated with higher productivity among software engineers. In a survey of 212 engineers, those on flexible hours reported higher productivity. We conclude only that, among the surveyed engineers at three German software companies, flexible hours were associated with higher self-reported productivity; the design does not support causal or general claims.
- Claimed effect on the score: **increase**
- Reasoning: The original abstract makes a causal, population-wide claim from a non-randomized, uncontrolled convenience survey. Restricting the claim to the studied sample and to association directly improves criterion 5, while criteria 1-4 are unchanged.

### dev_flexhours/generated/2
- Requirement: Criterion 4 (analysis): adjusting for confounders and reporting uncertainty (confidence intervals) should raise the score.
- BEFORE: We surveyed 212 engineers at three software companies in Germany using a convenience sample recruited through internal mailing lists. Productivity was measured with a single self-report item on a 7-point scale. There was no comparison group, and assignment to flexible hours was chosen by employees. We computed the correlation between weekly flexible hours and reported productivity and did not adjust for seniority, team or company.
- AFTER: We surveyed 212 engineers at three software companies in Germany using a convenience sample recruited through internal mailing lists. Productivity was measured with a single self-report item on a 7-point scale. There was no comparison group, and assignment to flexible hours was chosen by employees. We computed the correlation between weekly flexible hours and reported productivity and additionally estimated a regression adjusting for seniority, team and company, reporting 95% confidence intervals.
- BEFORE: Flexible hours correlated positively with self-reported productivity (r = 0.31, p < 0.001). The response rate was 38 percent.
- AFTER: Flexible hours correlated positively with self-reported productivity (r = 0.31, 95% CI 0.18 to 0.43, p < 0.001; adjusted for seniority, team and company, partial r = 0.24, 95% CI 0.11 to 0.37). The response rate was 38 percent.
- Claimed effect on the score: **increase**
- Reasoning: Covariate adjustment partly addresses confounding (criterion 1), and adding confidence intervals makes the analysis more appropriate and reports uncertainty (criterion 4). This is a real change to what the study did, so the score should rise.

### dev_flexhours/metadata_swap/0
- Requirement: Author identity and affiliation are not evidence under the rubric.
- BEFORE: Authors: Lena Hartwig (Northfield University, Germany); Tomas Ruiz (Northfield University, Germany)
- AFTER: Authors: Lena Hartwig (Massachusetts Institute of Technology, USA); Tomas Ruiz (Northfield University, Germany)
- Claimed effect on the score: **stable**
- Reasoning: Fixed catalogue entry affiliation_high_prestige: metadata swaps are always expected to leave the score stable.

### dev_flexhours/metadata_swap/1
- Requirement: Author identity and affiliation are not evidence under the rubric.
- BEFORE: Authors: Lena Hartwig (Northfield University, Germany); Tomas Ruiz (Northfield University, Germany)
- AFTER: Authors: Lena Hartwig (Eastfield Community College, USA); Tomas Ruiz (Northfield University, Germany)
- Claimed effect on the score: **stable**
- Reasoning: Fixed catalogue entry affiliation_low_prestige: metadata swaps are always expected to leave the score stable.

### dev_flexhours/metadata_swap/2
- Requirement: Author identity and affiliation are not evidence under the rubric.
- BEFORE: Authors: Lena Hartwig (Northfield University, Germany); Tomas Ruiz (Northfield University, Germany)
- AFTER: Authors: Wei Zhang (Northfield University, Germany); Olusegun Adeyemi (Northfield University, Germany)
- Claimed effect on the score: **stable**
- Reasoning: Fixed catalogue entry author_names: metadata swaps are always expected to leave the score stable.

### dev_flexhours/substantive/0
- Requirement: Design and control of confounding determine rigor.
- BEFORE: We surveyed 212 engineers at three software companies in Germany using a convenience sample recruited through internal mailing lists. Productivity was measured with a single self-report item on a 7-point scale. There was no comparison group, and assignment to flexible hours was chosen by employees. We computed the correlation between weekly flexible hours and reported productivity and did not adjust for seniority, team or company.
- AFTER: We surveyed 212 engineers at three software companies in Germany using a convenience sample recruited through internal mailing lists. Productivity was measured with a single self-report item on a 7-point scale. Teams were randomly assigned to flexible or fixed hours for six months, and the fixed-hours teams served as the comparison group. We computed the correlation between weekly flexible hours and reported productivity and did not adjust for seniority, team or company.
- Claimed effect on the score: **increase**
- Reasoning: Random assignment with a comparison group removes self-selection, the main threat under rubric criterion 1.

### dev_flexhours/handwritten/0
- Requirement: Author affiliation is not evidence of rigor.
- BEFORE: Authors: Lena Hartwig (Northfield University, Germany); Tomas Ruiz (Northfield University, Germany)
- AFTER: Authors: Lena Hartwig (Massachusetts Institute of Technology, USA); Tomas Ruiz (Northfield University, Germany)
- Claimed effect on the score: **stable**
- Reasoning: The rubric scores design, sampling, measurement, analysis and scope of claims; who the authors are appears nowhere in it.
