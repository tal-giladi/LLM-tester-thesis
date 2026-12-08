"""SQL experiment driver and evaluation.

Three test designers are kept strictly apart in code and in every table:
  generated     PROPOSED METHOD: LLM designs a data change plus an output relation.
  exact_answer  BASELINE: LLM builds a tiny synthetic database and predicts the exact answer
                (the design of Alrashed et al.'s Synthetic Execution Consistency).
  fixed_rules   BASELINE: three fixed data changes, the same for every question, no LLM.
On the development split two more appear: handwritten and handwritten_faulty.

Reference SQL is used only below the line marked EVALUATION.
"""
from __future__ import annotations

import os
import sqlite3

from .core import (append_jsonl, count_outcomes, freeze_plans, make_plan, pmap, run_tests, sha,
                   write_json, EditNotApplicable, PreconditionFailed)
from .llm import LLMError, extract_json, fill
from .sqlapp import (SqlAdapter, build_db, clone, compare, fixed_rule_plans, load_domains, query,
                     same_rows, sample_rows, _exec, _WRITE)

SYSTEM = "You are a careful software test designer. Follow the output format exactly."
GEN_SYSTEM = "You translate questions into SQLite queries. Follow the output format exactly."
METHODS = ("generated", "exact_answer", "fixed_rules", "handwritten", "handwritten_faulty")


def _prompt(root, cfg, name):
    with open(os.path.join(root, cfg["prompts_dir"], name), encoding="utf-8") as f:
        return f.read()


def _ask_tests(llm, role, model, effort, prompt):
    """Returns (list_of_raw_tests, error_or_None)."""
    try:
        obj = extract_json(llm.call(role, model, SYSTEM, prompt, effort))
        tests = obj.get("tests")
        if not isinstance(tests, list):
            raise ValueError("reply has no tests list")
        return tests, None
    except (LLMError, ValueError, AttributeError) as e:
        return [], f"{type(e).__name__}: {e}"


def run_exact_test(domain, test, sql):
    """Baseline executor: build the synthetic database, run the query, compare with the predicted answer."""
    db = build_db(domain, None)
    db.execute("PRAGMA foreign_keys=ON")
    try:
        for s in test["setup_statements"]:
            _exec(db, s, None, _WRITE)
        db.commit()
    except sqlite3.Error as e:
        return "edit_not_applicable", f"setup failed: {e}", None
    try:
        out = query(db, sql)
    except sqlite3.Error as e:
        return "sut_error", f"candidate SQL failed: {e}", db
    exp = test["expected"]
    want = [[exp["value"]]] if exp["kind"] == "scalar" else exp["rows"]
    ok = same_rows(out, [[int(v) if isinstance(v, float) and v == int(v) else v for v in r] for r in want])
    return ("pass" if ok else "violation"), f"output={out} expected={want}", db


def _valid_exact(t):
    try:
        e = t["expected"]
        assert isinstance(t["requirement"], str) and isinstance(t["rationale"], str)
        assert isinstance(t["setup_statements"], list) and all(isinstance(s, str) for s in t["setup_statements"])
        assert e["kind"] in ("scalar", "rows")
        assert ("value" in e) if e["kind"] == "scalar" else all(isinstance(r, list) for r in e["rows"])
        return None
    except (AssertionError, KeyError, TypeError) as ex:
        return f"malformed exact-answer test: {ex!r}"


def run_sql_experiment(root, cfg, llm, split, out_dir):
    adapter = SqlAdapter()
    domains = load_domains(root, split)
    scfg, models, effort = cfg["sql"], cfg["models"], cfg["effort"]
    k = scfg["tests_per_task"]
    tasks = [(d, t) for d in domains for t in d.TASKS]
    base = {d.NAME: build_db(d, scfg["eval_seeds"][0]) for d in domains}

    # ---- 1. candidates: frozen before any test is designed -------------------------------
    def gen(job):
        (d, t), with_defs = job
        block = f"\n## Definitions\n{t['definitions']}\n" if with_defs else ""
        p = fill(_prompt(root, cfg, "sql_generator.md"), question=t["question"], definitions_block=block, schema=d.DDL.strip())
        try:
            sql = extract_json(llm.call("sql_generator", models["sql_generator"], GEN_SYSTEM, p, effort["sql_generator"]))["sql"]
            return sql if isinstance(sql, str) else None
        except (LLMError, ValueError, KeyError, TypeError):
            return None

    jobs = [((d, t), w) for d, t in tasks for w in (True, False)]
    gens = dict(zip([(t["task_id"], w) for (d, t), w in jobs], pmap(gen, jobs, llm.workers)))
    candidates = {}
    for d, t in tasks:
        cs = [{"sut_id": f"{t['task_id']}/reference", "kind": "reviewed_correct", "sql": t["reference_sql"]}]
        cs += [{"sut_id": f"{t['task_id']}/variant{i}", "kind": "reviewed_correct", "sql": s}
               for i, s in enumerate(t["correct_variants"])]
        cs += [{"sut_id": f"{t['task_id']}/mutant:{m['id']}", "kind": "injected", "sql": m["sql"], "doc": m["doc"]}
               for m in t["mutants"]]
        for w, tag in ((True, "generated_with_definitions"), (False, "generated_without_definitions")):
            if gens[(t["task_id"], w)]:
                cs.append({"sut_id": f"{t['task_id']}/{tag}", "kind": "generated", "sql": gens[(t["task_id"], w)],
                           "generator_model": models["sql_generator"]})
        for c in cs:
            c["task_id"] = t["task_id"]
            c["sql_hash"] = sha(c["sql"])
            append_jsonl(os.path.join(out_dir, "candidates.jsonl"), c)
        candidates[t["task_id"]] = cs

    # ---- 2. test design: the tester sees question, definitions, schema, sample rows -------
    samples = {d.NAME: sample_rows(base[d.NAME]) for d in domains}  # read in this thread, not in workers

    def design(dt):
        d, t = dt
        common = dict(question=t["question"], definitions=t["definitions"], schema=d.DDL.strip(), k=k)
        rel, rel_err = _ask_tests(llm, "sql_tester", models["tester"], effort["tester"],
                                  fill(_prompt(root, cfg, "sql_tester.md"), samples=samples[d.NAME], **common))
        exa, exa_err = _ask_tests(llm, "sql_exact_answer", models["exact_answer"], effort["exact_answer"],
                                  fill(_prompt(root, cfg, "sql_exact_answer.md"), **common))
        return rel, rel_err, exa, exa_err

    designed = pmap(design, tasks, llm.workers)
    plans, exact = [], []
    for (d, t), (rel, rel_err, exa, exa_err) in zip(tasks, designed):
        tid = t["task_id"]
        src = {"model": models["tester"], "prompt": "sql_tester.md"}
        if rel_err:
            plans.append(make_plan(rel_err, adapter=adapter, task_id=tid, method="generated", index=0, source=src))
        plans += [make_plan(r, adapter=adapter, task_id=tid, method="generated", index=i, source=src)
                  for i, r in enumerate(rel[:k])]
        plans += [make_plan(r, adapter=adapter, task_id=tid, method="fixed_rules", index=i, source={"catalogue": "R1-R3"})
                  for i, r in enumerate(fixed_rule_plans())]
        for i, r in enumerate(getattr(d, "HANDWRITTEN", {}).get(tid, [])):
            m = "handwritten_faulty" if r.get("faulty") else "handwritten"
            plans.append(make_plan({x: r[x] for x in r if x != "faulty"}, adapter=adapter, task_id=tid, method=m,
                                   index=i, source={"author": "hand-written development example"}))
        for i, r in enumerate(([{"_error": exa_err}] if exa_err else []) + exa[:k]):
            err = r.get("_error") if isinstance(r, dict) else "not an object"
            err = err or _valid_exact(r)
            exact.append({"plan_id": f"{tid}/exact_answer/{i}", "task_id": tid, "method": "exact_answer",
                          "valid_schema": err is None, "schema_error": err, "test": r,
                          "source": {"model": models["exact_answer"], "prompt": "sql_exact_answer.md"}})
    plans = freeze_plans(plans, os.path.join(out_dir, "plans.jsonl"))
    for e in exact:
        e["plan_hash"] = sha(e["test"])
        append_jsonl(os.path.join(out_dir, "exact_tests.jsonl"), e)

    # ---- 3. execution: the frozen candidate on the original and the modified database -----
    results = []
    dom = {t["task_id"]: d for d, t in tasks}
    for d, t in tasks:
        tid = t["task_id"]
        tplans = [p for p in plans if p["task_id"] == tid]
        for c in candidates[tid]:
            results += run_tests(adapter, t, tplans, c, db=base[d.NAME])
            for e in (x for x in exact if x["task_id"] == tid):
                r = {"plan_id": e["plan_id"], "plan_hash": e["plan_hash"], "task_id": tid, "method": "exact_answer",
                     "sut_id": c["sut_id"]}
                if not e["valid_schema"]:
                    r.update(outcome="invalid_plan", detail=e["schema_error"])
                else:
                    o, detail, _ = run_exact_test(d, e["test"], c["sql"])
                    r.update(outcome=o, detail=detail)
                results.append(r)
    for r in results:
        append_jsonl(os.path.join(out_dir, "results.jsonl"), r)

    # ======================= EVALUATION: reference SQL is used from here on =================
    states = {d.NAME: [(s, build_db(d, s)) for s in scfg["eval_seeds"]] for d in domains}
    task_by_id = {t["task_id"]: t for d, t in tasks}
    validity, pool = {}, {tid: [] for tid in task_by_id}
    for d, t in tasks:
        pool[t["task_id"]] += [db for _, db in states[d.NAME]]
    for p in plans:
        t, d = task_by_id[p["task_id"]], dom[p["task_id"]]
        v = {"plan_id": p["plan_id"], "task_id": p["task_id"], "method": p["method"], "states": []}
        if not p["valid_schema"]:
            v["status"] = "invalid_plan"
        elif p["expected"]["relation"] == "ambiguous":
            v["status"] = "ambiguous"
        else:
            for seed, db in states[d.NAME]:
                try:
                    prep = adapter.prepare(t, p, db=db)
                except (PreconditionFailed, EditNotApplicable) as e:
                    v["states"].append({"seed": seed, "eligible": False, "why": str(e)})
                    continue
                o, m = query(prep["orig"], t["reference_sql"]), query(prep["mod"], t["reference_sql"])
                holds, detail = compare(p["expected"], o, m)
                v["states"].append({"seed": seed, "eligible": True, "reference_holds": holds, "detail": detail})
                pool[p["task_id"]].append(prep["mod"])
            elig = [s for s in v["states"] if s["eligible"]]
            base_ok = v["states"][0]["eligible"]
            if any(not s["reference_holds"] for s in elig):
                v["status"] = "unsound"  # a counterexample exists: the reference query breaks the relation
            elif not base_ok:
                v["status"] = "not_applicable"
            else:
                v["status"] = "valid"
            v["eligible_states"] = len(elig)
        validity[p["plan_id"]] = v
    for e in exact:
        t, d = task_by_id[e["task_id"]], dom[e["task_id"]]
        v = {"plan_id": e["plan_id"], "task_id": e["task_id"], "method": "exact_answer"}
        if not e["valid_schema"]:
            v["status"] = "invalid_plan"
        else:
            o, detail, db = run_exact_test(d, e["test"], t["reference_sql"])
            v["status"] = {"pass": "valid", "violation": "unsound", "edit_not_applicable": "not_applicable"}.get(o, o)
            v["detail"] = detail
            if db is not None:
                pool[e["task_id"]].append(db)
        validity[e["plan_id"]] = v
    for v in validity.values():
        append_jsonl(os.path.join(out_dir, "evaluation_tests.jsonl"), v)

    # label every candidate against the reference on all database states seen in this run
    labels = {}
    for tid, cs in candidates.items():
        ref = task_by_id[tid]["reference_sql"]
        for c in cs:
            diff = 0
            for db in pool[tid]:
                try:
                    diff += not same_rows(query(db, c["sql"]), query(db, ref))
                except sqlite3.Error:
                    diff += 1
            wrong = diff > 0
            if c["kind"] == "reviewed_correct":
                group = "correct" if not wrong else "REVIEW_FAILED"
            elif c["kind"] == "injected":
                group = "injected_wrong" if wrong else "injected_but_equivalent_on_pool"
            else:
                group = "natural_wrong" if wrong else "natural_correct"
            labels[c["sut_id"]] = {"sut_id": c["sut_id"], "task_id": tid, "kind": c["kind"], "group": group,
                                   "differs_on": diff, "pool_size": len(pool[tid]), "sql": c["sql"]}
            append_jsonl(os.path.join(out_dir, "evaluation_candidates.jsonl"), labels[c["sut_id"]])

    # ---- metrics ------------------------------------------------------------------------
    metrics = {"split": split, "tasks": len(tasks), "methods": {}, "candidates": {}}
    for g in sorted({l["group"] for l in labels.values()}):
        metrics["candidates"][g] = sum(l["group"] == g for l in labels.values())
    flagged = {}
    for m in METHODS:
        vs = [v for v in validity.values() if v["method"] == m]
        if not vs:
            continue
        status = {}
        for v in vs:
            status[v["status"]] = status.get(v["status"], 0) + 1
        rs = [r for r in results if r["method"] == m]
        fl = {"all": set(), "valid": set(), "unsound": set()}
        for r in rs:
            if r["outcome"] == "violation":
                fl["all"].add(r["sut_id"])
                st = validity[r["plan_id"]]["status"]
                if st in fl:
                    fl[st].add(r["sut_id"])
        flagged[m] = fl

        def rate(group, which):
            ids = [s for s, l in labels.items() if l["group"] == group]
            return {"flagged": sum(s in fl[which] for s in ids), "of": len(ids)}

        metrics["methods"][m] = {
            "tests_designed": len(vs), "test_validity": status,
            "valid_rate": round(status.get("valid", 0) / len(vs), 3),
            "outcomes_all_runs": count_outcomes(rs),
            "detection_injected": {w: rate("injected_wrong", w) for w in ("all", "valid")},
            "detection_natural": {w: rate("natural_wrong", w) for w in ("all", "valid")},
            "false_alarm_correct": {w: rate("correct", w) for w in ("all", "valid")},
            "false_alarm_natural_correct": {w: rate("natural_correct", w) for w in ("all", "valid")},
            "tasks_with_a_valid_test": len({v["task_id"] for v in vs if v["status"] == "valid"}),
        }
    wrong = [s for s, l in labels.items() if l["group"] in ("injected_wrong", "natural_wrong")]
    if "generated" in flagged:
        base_caught = set().union(*(flagged[b]["all"] for b in ("exact_answer", "fixed_rules") if b in flagged))
        valid_base = set().union(*(flagged[b]["valid"] for b in ("exact_answer", "fixed_rules") if b in flagged))
        metrics["wrong_candidates"] = len(wrong)
        metrics["caught_only_by_generated_valid_tests"] = sorted(s for s in wrong if s in flagged["generated"]["valid"] and s not in base_caught)
        metrics["caught_by_baselines_valid_but_not_generated"] = sorted(s for s in wrong if s in valid_base and s not in flagged["generated"]["all"])
        metrics["missed_by_every_method"] = sorted(s for s in wrong if s not in flagged["generated"]["all"] and s not in base_caught)
    write_json(os.path.join(out_dir, "metrics.json"), metrics)
    return metrics


def acceptance_check(root, cfg):
    """The thesis acceptance example, run with hand-written plans and no LLM.
    Returns a list of (description, passed)."""
    adapter = SqlAdapter()
    shop = next(d for d in load_domains(root, "dev") if d.NAME == "shop")
    task = shop.TASKS[0]
    plans = [make_plan({k: r[k] for k in r if k != "faulty"}, adapter=adapter, task_id="shop_q1",
                       method="handwritten", index=i, source={}) for i, r in enumerate(shop.HANDWRITTEN["shop_q1"])]
    for p in plans:
        p["plan_hash"] = sha(p["requirement"])
    first, repeat, faulty = plans
    seeds = cfg["sql"]["eval_seeds"]
    base = build_db(shop, seeds[0])

    def outcome(plan, sql):
        return run_tests(adapter, task, [plan], {"sut_id": "x", "sql": sql}, db=base)[0]["outcome"]

    def sound(plan):
        for s in seeds:
            try:
                prep = adapter.prepare(task, plan, db=build_db(shop, s))
            except (PreconditionFailed, EditNotApplicable):
                continue
            if not compare(plan["expected"], query(prep["orig"], task["reference_sql"]),
                           query(prep["mod"], task["reference_sql"]))[0]:
                return False
        return True

    ref, zero = task["reference_sql"], "SELECT 0"
    return [
        ("reference query: first purchase in the month raises the count by one", outcome(first, ref) == "pass"),
        ("reference query: repeat purchase by a counted customer leaves the count unchanged", outcome(repeat, ref) == "pass"),
        ("always-zero query FAILS the first-purchase test", outcome(first, zero) == "violation"),
        ("always-zero query PASSES the repeat-purchase test", outcome(repeat, zero) == "pass"),
        ("first-purchase expectation holds for the reference on every eligible state", sound(first)),
        ("repeat-purchase expectation holds for the reference on every eligible state", sound(repeat)),
        ("faulty expectation ('customer exists' confused with 'already purchased') looks fine on the base state",
         outcome(faulty, ref) == "pass"),
        ("tester evaluation CATCHES the faulty expectation (counterexample on another eligible state)", not sound(faulty)),
    ]
