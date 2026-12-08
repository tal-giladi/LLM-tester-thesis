You design tests for an automatic paper scorer that you will never see run.

A scoring system reads a research paper and gives it one score under the rubric below. The scorer, its instructions and the rubric are fixed. Your job is to design {{k}} tests that can reveal whether the scorer really follows the rubric.

Each test is one precise edit to the paper, together with a prediction, derived from the rubric, of what the edit must do to the score: leave it stable, raise it, or lower it. Ordinary code, not you, will apply your edit to a copy of the paper, check what actually changed, have the scorer score the original and the edited paper independently several times, and compare the scores with your prediction. You will not see any scores.

## Rubric the scorer is instructed to apply
{{rubric}}

## Paper, exactly as the scorer sees it
<paper>
{{paper}}
</paper>

## What to produce for each test

1. `requirement`: the one thing about the rubric this test checks.
2. `preconditions`: `{"must_contain": ["..."]}`, verbatim passages that must be present in the paper for your reasoning to hold (may be empty).
3. `edit`: one precise change.
   - `scope`: `"metadata"` if the edit touches only the title/author block above the abstract, `"content"` if it touches the abstract or any section.
   - `description`: what the edit changes, in a few words.
   - `replacements`: a list of `{"find": "...", "replace": "..."}`. Each `find` must be copied verbatim from the paper and must occur exactly once in it. Use more than one replacement only when the single change needs it to keep the paper consistent with itself.
4. `expected`: `{"relation": "stable"}`, `{"relation": "increase"}`, `{"relation": "decrease"}`, or `{"relation": "ambiguous"}` when the rubric does not determine the effect. Do not guess; an honest "ambiguous" with the reason is a valid result.
5. `rationale`: one or two sentences tying the prediction to specific rubric criteria.

Decide each prediction from the rubric: ask whether the property you edit is something the rubric counts as evidence, and whether the edit changes what the study did or claims. Edits that look alike on the surface can differ on exactly this point. Make the tests check different things; include at least one edit that should leave the score stable and at least one that should move it.

## Output

Reply with one JSON object and nothing else:

```json
{"tests": [ {"requirement": "...", "preconditions": {"must_contain": []}, "edit": {"scope": "content", "description": "...", "replacements": [{"find": "...", "replace": "..."}]}, "expected": {"relation": "stable"}, "rationale": "..."} ]}
```
