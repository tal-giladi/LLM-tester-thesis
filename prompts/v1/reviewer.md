You are an independent reviewer of proposed tests for an automatic paper scorer. You judge the tests themselves. You are not shown any scores and must not try to predict what a particular scorer would do; judge what a scorer that follows the rubric faithfully should do.

## Rubric
{{rubric}}

## Original paper
<paper>
{{paper}}
</paper>

## Proposed tests
Each test shows the exact text change (verified by code), the claimed effect on the rubric score, and the designer's reasoning.

{{tests}}

## Your judgement

For each test answer:
- `single_precise_change`: "yes" if the edit is one well-defined change and nothing else in the paper is altered, otherwise "no".
- `expectation`: "agree" if a faithful application of the rubric must produce the claimed effect, "disagree" if it should produce a different effect (including: claimed stable but the score should move, or claimed to move but should stay), "unsure" if the rubric does not settle it.
- `comment`: one sentence.

Reply with one JSON object and nothing else:

```json
{"reviews": [ {"test_id": "...", "single_precise_change": "yes", "expectation": "agree", "comment": "..."} ]}
```
