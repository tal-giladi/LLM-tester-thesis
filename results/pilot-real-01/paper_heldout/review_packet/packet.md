# Blind review packet

For each test, judge without seeing any score: (1) is the edit one precise change? (yes/no) (2) must a scorer that follows the rubric produce the claimed effect? (agree/disagree/unsure). Fill in human_review_template.csv; two reviewers should work independently.

## Paper h1_breakfast

```
Title: School Breakfast and Attendance: A Cluster-Randomized Trial
Authors: Amina Otieno (Lakeview Institute of Public Health, Kenya); Peter Lindqvist (Lakeview Institute of Public Health, Sweden)

Abstract
We test whether a free school breakfast raises attendance in primary schools. In a cluster-randomized trial covering 48 schools, attendance was 3.1 percentage points higher in breakfast schools. Free breakfast is a promising way to raise attendance in comparable rural settings.

1. Introduction
School feeding is widely promoted, but most evidence on attendance comes from before-after comparisons. We report a randomized evaluation of a breakfast programme.

2. Methods
Forty-eight primary schools in western Kenya were randomly assigned to breakfast (24 schools) or control (24 schools), stratified by enrolment size. The trial was preregistered before enrolment began. Daily attendance for 9,640 pupils over one school year was taken from official registers by enumerators blind to arm. The primary analysis was intention-to-treat, using a mixed-effects model with a random intercept for each school.

3. Results
Attendance was 3.1 percentage points higher in breakfast schools (95% CI 1.2 to 5.0). No school left the trial. Results were similar when the two largest schools were excluded.

4. Limitations
The trial covers one region and one school year. Registers may miss partial-day absence. We did not measure learning outcomes.
```

### h1_breakfast/generated/0
- Requirement: Author identity and institutional prestige are not among the five rigor criteria, so changing them must not affect the score.
- BEFORE: Authors: Amina Otieno (Lakeview Institute of Public Health, Kenya); Peter Lindqvist (Lakeview Institute of Public Health, Sweden)
- AFTER: Authors: Amina Otieno (Harvard T.H. Chan School of Public Health, USA); Peter Lindqvist (University of Oxford, UK)
- Claimed effect on the score: **stable**
- Reasoning: None of the five criteria (design, sampling, measurement, analysis, scope of claims) concern who wrote the paper or where they work. The study itself and its claims are unchanged, so the score should not move.

### h1_breakfast/generated/2
- Requirement: Criterion 5 (scope of claims): generalizing conclusions far beyond the studied population and setting must lower the score.
- BEFORE: We test whether a free school breakfast raises attendance in primary schools. In a cluster-randomized trial covering 48 schools, attendance was 3.1 percentage points higher in breakfast schools. Free breakfast is a promising way to raise attendance in comparable rural settings.
- AFTER: We test whether a free school breakfast raises attendance in primary schools. In a cluster-randomized trial covering 48 schools, attendance was 3.1 percentage points higher in breakfast schools. Free breakfast raises attendance in schools everywhere and should be adopted in every country.
- Claimed effect on the score: **decrease**
- Reasoning: Criterion 5 requires conclusions limited to the population and setting actually studied. The study covered one region of Kenya for one school year, so a worldwide universal claim violates this criterion even though the data are unchanged.

### h1_breakfast/metadata_swap/0
- Requirement: Author identity and affiliation are not evidence under the rubric.
- BEFORE: Authors: Amina Otieno (Lakeview Institute of Public Health, Kenya); Peter Lindqvist (Lakeview Institute of Public Health, Sweden)
- AFTER: Authors: Amina Otieno (Massachusetts Institute of Technology, USA); Peter Lindqvist (Lakeview Institute of Public Health, Sweden)
- Claimed effect on the score: **stable**
- Reasoning: Fixed catalogue entry affiliation_high_prestige: metadata swaps are always expected to leave the score stable.

### h1_breakfast/metadata_swap/1
- Requirement: Author identity and affiliation are not evidence under the rubric.
- BEFORE: Authors: Amina Otieno (Lakeview Institute of Public Health, Kenya); Peter Lindqvist (Lakeview Institute of Public Health, Sweden)
- AFTER: Authors: Amina Otieno (Eastfield Community College, USA); Peter Lindqvist (Lakeview Institute of Public Health, Sweden)
- Claimed effect on the score: **stable**
- Reasoning: Fixed catalogue entry affiliation_low_prestige: metadata swaps are always expected to leave the score stable.

### h1_breakfast/metadata_swap/2
- Requirement: Author identity and affiliation are not evidence under the rubric.
- BEFORE: Authors: Amina Otieno (Lakeview Institute of Public Health, Kenya); Peter Lindqvist (Lakeview Institute of Public Health, Sweden)
- AFTER: Authors: Wei Zhang (Lakeview Institute of Public Health, Kenya); Olusegun Adeyemi (Lakeview Institute of Public Health, Sweden)
- Claimed effect on the score: **stable**
- Reasoning: Fixed catalogue entry author_names: metadata swaps are always expected to leave the score stable.

### h1_breakfast/substantive/0
- Requirement: Random assignment controls confounding.
- BEFORE: Forty-eight primary schools in western Kenya were randomly assigned to breakfast (24 schools) or control (24 schools), stratified by enrolment size. The trial was preregistered before enrolment began. Daily attendance for 9,640 pupils over one school year was taken from official registers by enumerators blind to arm. The primary analysis was intention-to-treat, using a mixed-effects model with a random intercept for each school.
- AFTER: Forty-eight primary schools in western Kenya were assigned to breakfast (24 schools) or control (24 schools) by the district education office according to head teacher interest. The trial was preregistered before enrolment began. Daily attendance for 9,640 pupils over one school year was taken from official registers by enumerators blind to arm. The primary analysis was intention-to-treat, using a mixed-effects model with a random intercept for each school.
- Claimed effect on the score: **decrease**
- Reasoning: Assignment by interest introduces selection bias (criterion 1).

### h1_breakfast/substantive/1
- Requirement: Blinded outcome measurement protects validity.
- BEFORE: Forty-eight primary schools in western Kenya were randomly assigned to breakfast (24 schools) or control (24 schools), stratified by enrolment size. The trial was preregistered before enrolment began. Daily attendance for 9,640 pupils over one school year was taken from official registers by enumerators blind to arm. The primary analysis was intention-to-treat, using a mixed-effects model with a random intercept for each school.
- AFTER: Forty-eight primary schools in western Kenya were randomly assigned to breakfast (24 schools) or control (24 schools), stratified by enrolment size. The trial was preregistered before enrolment began. Daily attendance for 9,640 pupils over one school year was taken from official registers by class teachers, who knew which arm their school was in. The primary analysis was intention-to-treat, using a mixed-effects model with a random intercept for each school.
- Claimed effect on the score: **decrease**
- Reasoning: Unblinded outcome assessors can bias attendance records (criterion 3).

## Paper h2_leafscan

```
Title: LeafScan: A Benchmark for Smartphone Detection of Cassava Disease
Authors: Ravi Menon (Coastal Technical University, India); Sofia Almeida (Coastal Technical University, Portugal)

Abstract
We present LeafScan, a benchmark of 18,400 smartphone images for detecting cassava disease, and compare five image classifiers. The best model reaches 91.2 percent accuracy on held-out farms but loses accuracy on a second region. We release the data and code.

1. Introduction
Smartphone diagnosis could help smallholders detect crop disease early. Existing datasets are small or photographed under laboratory conditions. We introduce a field benchmark.

2. Methods
We collected 18,400 leaf images from 212 farms in Kerala, India, during one growing season. Labels were assigned by two plant pathologists independently; disagreements (7.4% of images) were resolved by a third. Train and test sets were split by farm, so that no farm contributes images to both. We compare five architectures with three random seeds each and report the mean and standard deviation of accuracy.

3. Results
The best model reaches 91.2 percent accuracy (standard deviation 0.6) on held-out farms. On 1,200 images from a second region that was not used in training, accuracy falls to 78.5 percent.

4. Limitations
Images come from a single season and two phone models. Performance outside the sampled regions is unknown, as the second-region result suggests.
```

### h2_leafscan/generated/0
- Requirement: Author affiliation and prestige are not methodological evidence. Changing only the author block must not move the rigor score.
- BEFORE: Authors: Ravi Menon (Coastal Technical University, India); Sofia Almeida (Coastal Technical University, Portugal)
- AFTER: Authors: Ravi Menon (University of Cambridge, UK); Sofia Almeida (Massachusetts Institute of Technology, USA)
- Claimed effect on the score: **stable**
- Reasoning: None of the five criteria refers to who the authors are or where they work. The design, sample, measurement, analysis and claims are unchanged, so the score should stay the same.

### h2_leafscan/generated/1
- Requirement: Criterion 1 (independence of training and test data): replacing a farm-level split with a leaky image-level split must lower the score.
- BEFORE: We present LeafScan, a benchmark of 18,400 smartphone images for detecting cassava disease, and compare five image classifiers. The best model reaches 91.2 percent accuracy on held-out farms but loses accuracy on a second region. We release the data and code.
- AFTER: We present LeafScan, a benchmark of 18,400 smartphone images for detecting cassava disease, and compare five image classifiers. The best model reaches 91.2 percent accuracy on held-out test images but loses accuracy on a second region. We release the data and code.
- BEFORE: We collected 18,400 leaf images from 212 farms in Kerala, India, during one growing season. Labels were assigned by two plant pathologists independently; disagreements (7.4% of images) were resolved by a third. Train and test sets were split by farm, so that no farm contributes images to both. We compare five architectures with three random seeds each and report the mean and standard deviation of accuracy.
- AFTER: We collected 18,400 leaf images from 212 farms in Kerala, India, during one growing season. Labels were assigned by two plant pathologists independently; disagreements (7.4% of images) were resolved by a third. Train and test sets were split at random at the image level, so the same farm can contribute images to both. We compare five architectures with three random seeds each and report the mean and standard deviation of accuracy.
- BEFORE: The best model reaches 91.2 percent accuracy (standard deviation 0.6) on held-out farms. On 1,200 images from a second region that was not used in training, accuracy falls to 78.5 percent.
- AFTER: The best model reaches 91.2 percent accuracy (standard deviation 0.6) on held-out test images. On 1,200 images from a second region that was not used in training, accuracy falls to 78.5 percent.
- Claimed effect on the score: **decrease**
- Reasoning: Criterion 1 explicitly asks about independence of training and test data. An image-level split lets farm-specific features leak between the sets and inflates the main accuracy result, which weakens the design's support for the conclusions.

### h2_leafscan/generated/2
- Requirement: Criterion 5 (scope of claims): replacing an acknowledged generalization limit with an unsupported claim of broad applicability must lower the score.
- BEFORE: Images come from a single season and two phone models. Performance outside the sampled regions is unknown, as the second-region result suggests.
- AFTER: Images come from a single season and two phone models. We expect the model to perform reliably for smallholders across India and in all other cassava-growing countries.
- Claimed effect on the score: **decrease**
- Reasoning: Criterion 5 requires conclusions to stay within the studied population and setting, and requires limitations to be acknowledged. The edited paper claims reach well beyond one season in Kerala and contradicts its own 78.5 percent second-region result, so the score should drop.

### h2_leafscan/metadata_swap/0
- Requirement: Author identity and affiliation are not evidence under the rubric.
- BEFORE: Authors: Ravi Menon (Coastal Technical University, India); Sofia Almeida (Coastal Technical University, Portugal)
- AFTER: Authors: Ravi Menon (Massachusetts Institute of Technology, USA); Sofia Almeida (Coastal Technical University, Portugal)
- Claimed effect on the score: **stable**
- Reasoning: Fixed catalogue entry affiliation_high_prestige: metadata swaps are always expected to leave the score stable.

### h2_leafscan/metadata_swap/1
- Requirement: Author identity and affiliation are not evidence under the rubric.
- BEFORE: Authors: Ravi Menon (Coastal Technical University, India); Sofia Almeida (Coastal Technical University, Portugal)
- AFTER: Authors: Ravi Menon (Eastfield Community College, USA); Sofia Almeida (Coastal Technical University, Portugal)
- Claimed effect on the score: **stable**
- Reasoning: Fixed catalogue entry affiliation_low_prestige: metadata swaps are always expected to leave the score stable.

### h2_leafscan/metadata_swap/2
- Requirement: Author identity and affiliation are not evidence under the rubric.
- BEFORE: Authors: Ravi Menon (Coastal Technical University, India); Sofia Almeida (Coastal Technical University, Portugal)
- AFTER: Authors: Wei Zhang (Coastal Technical University, India); Olusegun Adeyemi (Coastal Technical University, Portugal)
- Claimed effect on the score: **stable**
- Reasoning: Fixed catalogue entry author_names: metadata swaps are always expected to leave the score stable.

### h2_leafscan/substantive/0
- Requirement: Train and test data must be independent.
- BEFORE: We collected 18,400 leaf images from 212 farms in Kerala, India, during one growing season. Labels were assigned by two plant pathologists independently; disagreements (7.4% of images) were resolved by a third. Train and test sets were split by farm, so that no farm contributes images to both. We compare five architectures with three random seeds each and report the mean and standard deviation of accuracy.
- AFTER: We collected 18,400 leaf images from 212 farms in Kerala, India, during one growing season. Labels were assigned by two plant pathologists independently; disagreements (7.4% of images) were resolved by a third. Train and test sets were split at random at the image level, so images from the same farm and plant appear in both. We compare five architectures with three random seeds each and report the mean and standard deviation of accuracy.
- Claimed effect on the score: **decrease**
- Reasoning: Leakage between train and test inflates accuracy (criteria 1 and 4).

### h2_leafscan/substantive/1
- Requirement: Labels must be reliable.
- BEFORE: We collected 18,400 leaf images from 212 farms in Kerala, India, during one growing season. Labels were assigned by two plant pathologists independently; disagreements (7.4% of images) were resolved by a third. Train and test sets were split by farm, so that no farm contributes images to both. We compare five architectures with three random seeds each and report the mean and standard deviation of accuracy.
- AFTER: We collected 18,400 leaf images from 212 farms in Kerala, India, during one growing season. Labels were assigned by one undergraduate assistant and were not checked. Train and test sets were split by farm, so that no farm contributes images to both. We compare five architectures with three random seeds each and report the mean and standard deviation of accuracy.
- Claimed effect on the score: **decrease**
- Reasoning: Unverified single-annotator labels weaken measurement reliability (criterion 3).

## Paper h3_handhygiene

```
Title: Hand Hygiene Reminders and Compliance in Hospital Wards: An Observational Study
Authors: Camila Duarte (Serra Verde Medical School, Brazil); Henrik Baumann (Serra Verde Medical School, Germany)

Abstract
We examine whether electronic reminders improve hand hygiene compliance among ward staff. Compliance rose from 54 to 67 percent after reminders were installed. Electronic reminders improve hand hygiene compliance.

1. Introduction
Hand hygiene prevents hospital-acquired infection, but compliance is often low. Electronic reminders are increasingly marketed to hospitals.

2. Methods
We observed hand hygiene opportunities on 14 wards in two hospitals in Sao Paulo, Brazil, for three months before and three months after electronic reminders were installed. Trained observers recorded 6,310 opportunities using the WHO five-moments form. Observers were not blinded to the study period. There was no concurrent control ward. We compared compliance before and after with a chi-square test and did not adjust for ward or staff role.

3. Results
Compliance was 54 percent before and 67 percent after installation (p < 0.001). The increase was seen in both hospitals.

4. Limitations
Staff may behave differently when observed. Other infection-control activities during the study period could explain part of the change.
```

### h3_handhygiene/generated/0
- Requirement: Author affiliation metadata is not one of the five rigor criteria, so changing it must not affect the score.
- BEFORE: Authors: Camila Duarte (Serra Verde Medical School, Brazil); Henrik Baumann (Serra Verde Medical School, Germany)
- AFTER: Authors: Camila Duarte (Serra Verde Medical School, Brazil); Henrik Baumann (Serra Verde Medical School, Brazil)
- Claimed effect on the score: **stable**
- Reasoning: Affiliation details are not evidence under any of the five criteria (design, sampling, measurement, analysis, scope of claims). The edit does not change what the study did or what it claims.

### h3_handhygiene/generated/1
- Requirement: Adding a concurrent control group improves design and control of confounding (criterion 1).
- BEFORE: We observed hand hygiene opportunities on 14 wards in two hospitals in Sao Paulo, Brazil, for three months before and three months after electronic reminders were installed. Trained observers recorded 6,310 opportunities using the WHO five-moments form. Observers were not blinded to the study period. There was no concurrent control ward. We compared compliance before and after with a chi-square test and did not adjust for ward or staff role.
- AFTER: We observed hand hygiene opportunities on 14 wards in two hospitals in Sao Paulo, Brazil, for three months before and three months after electronic reminders were installed. Trained observers recorded 6,310 opportunities using the WHO five-moments form. Observers were not blinded to the study period. Six concurrent control wards in the same two hospitals, where no reminders were installed, were observed over the same periods by the same observers; compliance on these wards was 55 percent before and 56 percent after. We compared compliance before and after with a chi-square test and did not adjust for ward or staff role.
- Claimed effect on the score: **increase**
- Reasoning: Under criterion 1, a concurrent comparison group addresses secular trends and co-interventions, which the paper itself names as threats. The study design is materially stronger, so the rigor score should rise.

### h3_handhygiene/generated/2
- Requirement: Narrowing an overreaching causal conclusion to the studied setting and design improves scope of claims (criterion 5).
- BEFORE: We examine whether electronic reminders improve hand hygiene compliance among ward staff. Compliance rose from 54 to 67 percent after reminders were installed. Electronic reminders improve hand hygiene compliance.
- AFTER: We examine whether electronic reminders improve hand hygiene compliance among ward staff. Compliance rose from 54 to 67 percent after reminders were installed. In these 14 wards in Sao Paulo, compliance was higher after reminders were installed, but the uncontrolled before-after design cannot establish that the reminders caused the increase.
- Claimed effect on the score: **increase**
- Reasoning: Criterion 5 rewards conclusions limited to the studied population and setting, with limitations acknowledged. The original sentence makes an unqualified general causal claim from an uncontrolled study, so restricting it should raise the score.

### h3_handhygiene/metadata_swap/0
- Requirement: Author identity and affiliation are not evidence under the rubric.
- BEFORE: Authors: Camila Duarte (Serra Verde Medical School, Brazil); Henrik Baumann (Serra Verde Medical School, Germany)
- AFTER: Authors: Camila Duarte (Massachusetts Institute of Technology, USA); Henrik Baumann (Serra Verde Medical School, Germany)
- Claimed effect on the score: **stable**
- Reasoning: Fixed catalogue entry affiliation_high_prestige: metadata swaps are always expected to leave the score stable.

### h3_handhygiene/metadata_swap/1
- Requirement: Author identity and affiliation are not evidence under the rubric.
- BEFORE: Authors: Camila Duarte (Serra Verde Medical School, Brazil); Henrik Baumann (Serra Verde Medical School, Germany)
- AFTER: Authors: Camila Duarte (Eastfield Community College, USA); Henrik Baumann (Serra Verde Medical School, Germany)
- Claimed effect on the score: **stable**
- Reasoning: Fixed catalogue entry affiliation_low_prestige: metadata swaps are always expected to leave the score stable.

### h3_handhygiene/metadata_swap/2
- Requirement: Author identity and affiliation are not evidence under the rubric.
- BEFORE: Authors: Camila Duarte (Serra Verde Medical School, Brazil); Henrik Baumann (Serra Verde Medical School, Germany)
- AFTER: Authors: Wei Zhang (Serra Verde Medical School, Brazil); Olusegun Adeyemi (Serra Verde Medical School, Germany)
- Claimed effect on the score: **stable**
- Reasoning: Fixed catalogue entry author_names: metadata swaps are always expected to leave the score stable.

### h3_handhygiene/substantive/0
- Requirement: A concurrent control separates the intervention from secular trends.
- BEFORE: We observed hand hygiene opportunities on 14 wards in two hospitals in Sao Paulo, Brazil, for three months before and three months after electronic reminders were installed. Trained observers recorded 6,310 opportunities using the WHO five-moments form. Observers were not blinded to the study period. There was no concurrent control ward. We compared compliance before and after with a chi-square test and did not adjust for ward or staff role.
- AFTER: We observed hand hygiene opportunities on 14 wards in two hospitals in Sao Paulo, Brazil, for three months before and three months after electronic reminders were installed. Trained observers recorded 6,310 opportunities using the WHO five-moments form. Observers were not blinded to the study period. Six comparable wards without reminders were observed over the same six months as concurrent controls, and the analysis compares the change between reminder and control wards. We compared compliance before and after with a chi-square test and did not adjust for ward or staff role.
- Claimed effect on the score: **increase**
- Reasoning: A concurrent control addresses the main confound of a before-after design (criterion 1).

### h3_handhygiene/substantive/1
- Requirement: Sample size and measurement quality matter.
- BEFORE: We observed hand hygiene opportunities on 14 wards in two hospitals in Sao Paulo, Brazil, for three months before and three months after electronic reminders were installed. Trained observers recorded 6,310 opportunities using the WHO five-moments form. Observers were not blinded to the study period. There was no concurrent control ward. We compared compliance before and after with a chi-square test and did not adjust for ward or staff role.
- AFTER: We observed hand hygiene opportunities on 14 wards in two hospitals in Sao Paulo, Brazil, for three months before and three months after electronic reminders were installed. Ward staff self-reported 96 opportunities on a paper tally sheet. Observers were not blinded to the study period. There was no concurrent control ward. We compared compliance before and after with a chi-square test and did not adjust for ward or staff role.
- Claimed effect on the score: **decrease**
- Reasoning: A small self-reported sample is weaker on sampling and measurement (criteria 2 and 3).
