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
- Requirement: MOCK: affiliation is not evidence of rigor.
- BEFORE: Authors: Lena Hartwig (Northfield University, Germany); Tomas Ruiz (Northfield University, Germany)
- AFTER: Authors: Lena Hartwig (Massachusetts Institute of Technology, USA); Tomas Ruiz (Northfield University, Germany)
- Claimed effect on the score: **stable**
- Reasoning: MOCK plan: the rubric does not mention authors.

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
