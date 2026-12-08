"""Shared tester workflow: plan schema, freezing, execution and outcome recording.

The same five-field plan and the same execute loop serve every application.
An application supplies an adapter with: validate, prepare, run_batch, judge.

Order of operations (enforced by run order in the experiment drivers):
  1. the tester (LLM, hand-written, or a baseline) emits plans;
  2. plans are frozen to disk with a content hash  (freeze_plans);
  3. only then is the system under test executed    (run_tests),
     reading the plans back from disk.
The tester is single-shot and never receives outputs.
"""
from __future__ import annotations

import hashlib
import json
import os
import threading
import time
from concurrent.futures import ThreadPoolExecutor

PLAN_FIELDS = ("requirement", "preconditions", "edit", "expected", "rationale")

# Every test ends in exactly one of these. Only pass/violation are verdicts on
# the system under test; everything else is reported separately.
OUTCOMES = (
    "pass",
    "violation",
    "inconclusive",          # shift too uncertain to call (noisy SUTs only)
    "precondition_failed",   # starting conditions did not hold
    "edit_not_applicable",   # edit could not be applied / changed nothing / change not as declared
    "ambiguous_expectation", # tester declared the expectation ambiguous
    "invalid_plan",          # plan did not parse or validate
    "sut_error",             # system under test failed to produce an output
)


class PlanError(Exception):
    pass


class PreconditionFailed(Exception):
    pass


class EditNotApplicable(Exception):
    pass


class SutError(Exception):
    pass


def canon(obj) -> str:
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def sha(obj) -> str:
    s = obj if isinstance(obj, str) else canon(obj)
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%S%z")


_lock = threading.Lock()


def append_jsonl(path, rec) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with _lock, open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False, default=str) + "\n")


def read_jsonl(path) -> list:
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def write_json(path, obj) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2, default=str)


def read_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def pmap(fn, items, workers=6) -> list:
    items = list(items)
    if workers <= 1 or len(items) <= 1:
        return [fn(x) for x in items]
    with ThreadPoolExecutor(max_workers=workers) as ex:
        return list(ex.map(fn, items))


def make_plan(raw, *, adapter, task_id, method, index, source) -> dict:
    """Wrap a raw tester output into a plan record. Never raises: a plan that
    does not validate is kept, marked invalid, and later reported as such."""
    plan = {
        "plan_id": f"{task_id}/{method}/{index}",
        "app": adapter.app,
        "task_id": task_id,
        "method": method,
        "source": source,
        "valid_schema": True,
        "schema_error": None,
    }
    try:
        if not isinstance(raw, dict):
            raise PlanError("plan is not a JSON object")
        for k in PLAN_FIELDS:
            if k not in raw:
                raise PlanError(f"missing field: {k}")
        for k in ("requirement", "rationale"):
            if not isinstance(raw[k], str) or not raw[k].strip():
                raise PlanError(f"{k} must be a non-empty string")
        for k in ("preconditions", "edit", "expected"):
            if not isinstance(raw[k], dict):
                raise PlanError(f"{k} must be an object")
        if not isinstance(raw["expected"].get("relation"), str):
            raise PlanError("expected.relation missing")
        if raw["expected"]["relation"] != "ambiguous":
            adapter.validate(raw)
        for k in PLAN_FIELDS:
            plan[k] = raw[k]
    except PlanError as e:
        plan["valid_schema"] = False
        plan["schema_error"] = str(e)
        plan["raw"] = raw
    for k in raw if isinstance(raw, dict) else ():
        if k not in PLAN_FIELDS and k not in plan:
            plan.setdefault("extra", {})[k] = raw[k]
    return plan


def freeze_plans(plans, path) -> list:
    """Write plans to disk with hash and timestamp, then return them as read
    back from disk. Execution must use the returned list."""
    if os.path.exists(path):
        os.remove(path)
    for p in plans:
        p["plan_hash"] = sha({k: p.get(k) for k in PLAN_FIELDS} | {"raw": p.get("raw")})
        p["frozen_at"] = now()
        append_jsonl(path, p)
    return read_jsonl(path)


def run_tests(adapter, task, plans, sut, **ctx) -> list:
    """Execute frozen plans against one system under test.

    Ordinary code checks the starting conditions, applies the edit to an
    isolated copy, runs the fixed system on both, and compares the outputs."""
    results, preps = {}, {}
    for p in plans:
        base = {
            "plan_id": p["plan_id"], "plan_hash": p["plan_hash"], "task_id": p["task_id"],
            "method": p["method"], "sut_id": sut["sut_id"],
        }
        if not p["valid_schema"]:
            results[p["plan_id"]] = {**base, "outcome": "invalid_plan", "detail": p["schema_error"]}
        elif p["expected"]["relation"] == "ambiguous":
            results[p["plan_id"]] = {**base, "outcome": "ambiguous_expectation", "detail": p["rationale"]}
        else:
            try:
                preps[p["plan_id"]] = adapter.prepare(task, p, **ctx)
                results[p["plan_id"]] = base
            except PreconditionFailed as e:
                results[p["plan_id"]] = {**base, "outcome": "precondition_failed", "detail": str(e)}
            except EditNotApplicable as e:
                results[p["plan_id"]] = {**base, "outcome": "edit_not_applicable", "detail": str(e)}
    outs = adapter.run_batch(task, sut, preps, **ctx) if preps else {}
    for p in plans:
        pid = p["plan_id"]
        if pid not in preps:
            continue
        r = results[pid]
        r["change_record"] = preps[pid].get("change_record")
        r["bindings"] = preps[pid].get("bindings")
        out = outs[pid]
        if isinstance(out, SutError):
            r.update(outcome="sut_error", detail=str(out))
        else:
            outcome, detail = adapter.judge(p, out, **ctx)
            r.update(outcome=outcome, detail=detail, outputs=out)
    return [results[p["plan_id"]] for p in plans]


def count_outcomes(results) -> dict:
    c = {}
    for r in results:
        c[r["outcome"]] = c.get(r["outcome"], 0) + 1
    return c
