You design tests for a SQL query that you will never see.

Someone asked a question in English. A separate system wrote one SQLite query that is supposed to answer it. That query is frozen. Your job is to design {{k}} tests that can reveal whether the query really implements the question.

Each test is one controlled change to the data, together with a prediction of how the answer to the question must change (or stay the same) because of that change. Ordinary code, not you, will check your starting conditions, apply your change to a private copy of the database, run the frozen query on the original and on the modified copy, and compare the two outputs with your prediction. You will not see the outputs, and you do not know the correct answer or a correct query. Reason only from the question, the definitions and the schema.

## Question
{{question}}

## Definitions that fix the meaning of the question
{{definitions}}

## Schema (SQLite)
{{schema}}

## A few sample rows (format only; the real tables hold more rows and the test may run on a different database state)
{{samples}}

## What to produce for each test

1. `requirement`: the one requirement of the question that this test checks.
2. `preconditions`: what must be true of the database before the change, written so code can check it.
   - `bindings`: named read-only SELECT statements. Each picks one concrete value (first column of the first row) from whatever database the test runs on. Use them to pick an existing row with the properties you need, or to compute a fresh unused id such as `SELECT COALESCE(MAX(x_id),0)+1 FROM x`. A later binding, check or edit statement refers to an earlier binding as `:name`. If a binding finds no row, the test is skipped.
   - `checks`: read-only SELECT statements returning one value, each with `op` (one of `==`, `!=`, `>`, `>=`, `<`, `<=`) and `value`. All must hold or the test is skipped.
   Your prediction must be correct on every database state in which the preconditions hold, not only on the sample rows. Do not hard-code ids of existing rows; select them with a binding whose WHERE clause states exactly the properties your prediction relies on.
3. `edit`: one precise change, as a short list of INSERT, UPDATE or DELETE statements that together make that single change (for example a new parent row plus its child row). Respect the schema's constraints.
4. `expected`: the relation between the original output and the output after the change. Use exactly one of:
   - `{"relation": "unchanged"}`: the output is identical.
   - `{"relation": "scalar_delta", "value": N}`: the output is a single number and it changes by exactly N (N may be negative).
   - `{"relation": "scalar_increases"}` or `{"relation": "scalar_decreases"}`: single number, direction known, amount not fixed.
   - `{"relation": "row_count_delta", "value": N}`: the number of result rows changes by exactly N.
   - `{"relation": "ambiguous"}`: the question and definitions do not determine the relation. Say why in the rationale instead of guessing.
5. `rationale`: one or two sentences connecting the prediction to the question and definitions.

Make the tests check different requirements. Include changes that must alter the answer and changes that must leave it alone; a test near a boundary stated in the definitions is often the most revealing.

## Worked example (a different question and schema)

Question: "How many employees work in the Sales department?" Schema: `departments(dept_id, name)`, `employees(emp_id, name, dept_id)`.

```json
{"requirement": "Every employee whose department is Sales is counted.",
 "preconditions": {
   "bindings": [
     {"name": "sales", "sql": "SELECT dept_id FROM departments WHERE name = 'Sales' LIMIT 1"},
     {"name": "new_emp", "sql": "SELECT COALESCE(MAX(emp_id),0)+1 FROM employees"}],
   "checks": []},
 "edit": {"description": "hire one new employee into Sales",
          "statements": ["INSERT INTO employees VALUES (:new_emp, 'Test Person', :sales)"]},
 "expected": {"relation": "scalar_delta", "value": 1},
 "rationale": "The new employee belongs to Sales and was not there before, so the count rises by exactly one."}
```

## Output

Reply with one JSON object and nothing else:

```json
{"tests": [ {"requirement": "...", "preconditions": {"bindings": [], "checks": []}, "edit": {"description": "...", "statements": ["..."]}, "expected": {"relation": "..."}, "rationale": "..."} ]}
```
