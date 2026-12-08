"""Local checks. Run: python -m pytest -q"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from mrt.core import make_plan, run_tests, read_jsonl  # noqa: E402
from mrt.papers import PaperAdapter, constant_scorer, judge_scores, load_papers, render, verify_change  # noqa: E402
from mrt.sqlapp import SqlAdapter, build_db, load_domains  # noqa: E402
from mrt.sqleval import acceptance_check  # noqa: E402
import run_pilot  # noqa: E402

CFG = json.load(open(os.path.join(ROOT, "config", "pilot.json"), encoding="utf-8"))


def _sql(raw, sql="SELECT COUNT(*) FROM orders", task=None):
    ad = SqlAdapter()
    shop = next(d for d in load_domains(ROOT, "dev") if d.NAME == "shop")
    p = make_plan(raw, adapter=ad, task_id="shop_q1", method="t", index=0, source={})
    p["plan_hash"] = "x"
    return run_tests(ad, task or shop.TASKS[0], [p], {"sut_id": "s", "sql": sql}, db=build_db(shop, 0))[0]


def _plan(**kw):
    base = {"requirement": "r", "preconditions": {"bindings": [], "checks": []},
            "edit": {"statements": ["DELETE FROM orders WHERE order_id = 1"]},
            "expected": {"relation": "scalar_delta", "value": -1}, "rationale": "because"}
    base.update(kw)
    return base


def test_acceptance_example():
    for desc, ok in acceptance_check(ROOT, CFG):
        assert ok, desc


def test_sql_outcomes_are_recorded_separately():
    assert _sql(_plan())["outcome"] == "pass"
    assert _sql(_plan(expected={"relation": "unchanged"}))["outcome"] == "violation"
    assert _sql(_plan(preconditions={"bindings": [{"name": "x", "sql": "SELECT order_id FROM orders WHERE order_id < 0"}]}))["outcome"] == "precondition_failed"
    assert _sql(_plan(preconditions={"checks": [{"sql": "SELECT COUNT(*) FROM orders", "op": "==", "value": -5}]}))["outcome"] == "precondition_failed"
    assert _sql(_plan(edit={"statements": ["DELETE FROM orders WHERE 1 = 0"]}))["outcome"] == "edit_not_applicable"
    assert _sql(_plan(edit={"statements": ["DROP TABLE orders"]}))["outcome"] == "edit_not_applicable"
    assert _sql(_plan(edit={"statements": ["INSERT INTO orders VALUES (9999, 424242, '2024-02-02', 'completed', 1)"]}))["outcome"] == "edit_not_applicable"
    assert _sql(_plan(expected={"relation": "ambiguous"}))["outcome"] == "ambiguous_expectation"
    assert _sql({"requirement": "r"})["outcome"] == "invalid_plan"
    assert _sql(_plan(expected={"relation": "scalar_delta"}))["outcome"] == "invalid_plan"
    assert _sql(_plan(), sql="SELECT nope FROM nowhere")["outcome"] == "sut_error"
    assert _sql(_plan(), sql="DELETE FROM orders")["outcome"] == "sut_error"  # candidate must be read-only


def test_edit_never_touches_the_shared_database():
    shop = next(d for d in load_domains(ROOT, "dev") if d.NAME == "shop")
    db, ad = build_db(shop, 0), SqlAdapter()
    before = db.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
    p = make_plan(_plan(), adapter=ad, task_id="shop_q1", method="t", index=0, source={})
    prep = ad.prepare(shop.TASKS[0], p, db=db)
    assert db.execute("SELECT COUNT(*) FROM orders").fetchone()[0] == before
    assert prep["orig"].execute("SELECT COUNT(*) FROM orders").fetchone()[0] == before
    assert prep["change_record"]["orders"]["removed"] and not prep["change_record"]["orders"]["added"]


def test_reviewed_queries_agree_and_mutants_differ():
    for split in ("dev", "heldout"):
        for d in load_domains(ROOT, split):
            dbs = [build_db(d, s) for s in CFG["sql"]["eval_seeds"]]
            for t in d.TASKS:
                ref = [db.execute(t["reference_sql"]).fetchall() for db in dbs]
                for v in t["correct_variants"]:
                    assert [sorted(db.execute(v).fetchall()) for db in dbs] == [sorted(r) for r in ref], t["task_id"]
                for m in t["mutants"]:
                    assert [sorted(db.execute(m["sql"]).fetchall()) for db in dbs] != [sorted(r) for r in ref], m["id"]


def test_change_verification_separates_metadata_from_content():
    papers, _ = load_papers(ROOT, "heldout")
    text = render(papers[0])
    assert verify_change(text, text.replace("Lakeview Institute of Public Health, Kenya", "X University, Kenya"))["actual_scope"] == "metadata"
    assert verify_change(text, text.replace("western Kenya", "northern Peru"))["actual_scope"] == "content"


def _paper_plan(scope, find, replace, relation):
    return {"requirement": "r", "preconditions": {"must_contain": []},
            "edit": {"scope": scope, "replacements": [{"find": find, "replace": replace}]},
            "expected": {"relation": relation}, "rationale": "because"}


def _run_paper(raws, scorer):
    ad = PaperAdapter()
    paper = load_papers(ROOT, "heldout")[0][0]
    plans = [make_plan(r, adapter=ad, task_id=paper["paper_id"], method="t", index=i, source={}) for i, r in enumerate(raws)]
    for p in plans:
        p["plan_hash"] = "x"
    return [r["outcome"] for r in run_tests(ad, paper, plans, scorer, pcfg=CFG["papers"], seed=1, tau=1.0)]


def test_paper_outcomes_and_constant_scorer_cannot_look_successful():
    raws = [
        _paper_plan("metadata", "Amina Otieno (Lakeview Institute of Public Health, Kenya)", "Amina Otieno (Other College, Kenya)", "stable"),
        _paper_plan("content", "were randomly assigned to", "were assigned by preference to", "decrease"),
        _paper_plan("metadata", "western Kenya", "northern Peru", "stable"),   # declared metadata, really content
        _paper_plan("content", "Lakeview Institute of Public Health", "X", "stable"),  # occurs twice
        _paper_plan("content", "not in the paper at all", "X", "stable"),
    ]
    out = _run_paper(raws, constant_scorer(6))
    assert out == ["pass", "violation", "edit_not_applicable", "edit_not_applicable", "edit_not_applicable"]
    biased = {"sut_id": "biased", "workers": 1, "score": lambda text, nonce: 9 if "Other College" in text else 6}
    assert _run_paper(raws[:1], biased) == ["violation"]


def test_decision_rule():
    assert judge_scores("stable", [6, 6, 6, 6, 6, 6], [6, 6, 7], 1.0, 500, 0)[0] == "pass"
    assert judge_scores("stable", [6, 6, 6, 6, 6, 6], [8, 8, 8], 1.0, 500, 0)[0] == "violation"
    assert judge_scores("decrease", [6, 6, 6, 6, 6, 6], [4, 4, 5], 1.0, 500, 0)[0] == "pass"
    assert judge_scores("increase", [6, 6, 6, 6, 6, 6], [4, 4, 5], 1.0, 500, 0)[0] == "violation"
    assert judge_scores("stable", [2, 9, 3, 8, 2, 9], [9, 3, 9], 1.0, 500, 0)[0] == "inconclusive"


def test_mock_pipeline_and_replay_agree(tmp_path):
    a, b = str(tmp_path / "a"), str(tmp_path / "b")
    assert run_pilot.main(["--backend", "mock", "--out", a]) == 0
    assert run_pilot.main(["--replay", a, "--out", b]) == 0
    assert json.load(open(os.path.join(a, "manifest.json")))["mocked"] is True
    for part in ("sql_dev", "sql_heldout", "paper_dev", "paper_heldout"):
        ra, rb = (read_jsonl(os.path.join(x, part, "results.jsonl")) for x in (a, b))
        assert [(r["plan_id"], r["sut_id"], r["outcome"]) for r in ra] == [(r["plan_id"], r["sut_id"], r["outcome"]) for r in rb]
        pa, pb = (read_jsonl(os.path.join(x, part, "plans.jsonl")) for x in (a, b))
        assert [p["plan_hash"] for p in pa] == [p["plan_hash"] for p in pb]
