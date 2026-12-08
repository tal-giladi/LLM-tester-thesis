You design tests for a SQL query that you will never see.

Someone asked a question in English. A separate system wrote one SQLite query that is supposed to answer it. That query is frozen. Design {{k}} tests that can reveal whether the query really implements the question.

Each test is a tiny database that you build from scratch, together with the exact answer the question has on that database. Code will create the empty schema, run your INSERT statements, run the frozen query, and compare its output with your answer. You do not know a correct query. Reason only from the question, the definitions and the schema.

## Question
{{question}}

## Definitions that fix the meaning of the question
{{definitions}}

## Schema (SQLite)
{{schema}}

## What to produce for each test

- `requirement`: the requirement of the question this database is built to check.
- `setup_statements`: INSERT statements that fill the empty schema with a small database (a handful of rows). Respect the schema's constraints. Include rows that should count and rows that should not.
- `expected`: the exact answer on that database, either `{"kind": "scalar", "value": N}` for a single value or `{"kind": "rows", "rows": [[...], ...]}` for a set of rows (row order does not matter).
- `rationale`: one or two sentences showing how the answer follows from the rows.

Make the tests check different requirements, including boundaries stated in the definitions.

## Output

Reply with one JSON object and nothing else:

```json
{"tests": [ {"requirement": "...", "setup_statements": ["INSERT ..."], "expected": {"kind": "scalar", "value": 0}, "rationale": "..."} ]}
```
