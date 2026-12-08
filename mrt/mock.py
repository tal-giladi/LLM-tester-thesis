"""MOCK backend: deterministic stand-ins for every model role, no network.

Purpose: smoke-test the pipeline and exercise every outcome path. Nothing a mock
run produces is evidence about any real model. The mock scorer is deliberately
biased toward a prestigious affiliation so that the violation path is exercised.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import re

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _shop_plans():
    spec = importlib.util.spec_from_file_location("mrt_mock_shop", os.path.join(_ROOT, "data", "dev", "sql", "shop.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return [{k: v for k, v in p.items() if k != "faulty"} for p in mod.HANDWRITTEN["shop_q1"] if not p.get("faulty")]


def _sql_tester(prompt):
    if "How many distinct customers purchased last month?" in prompt:
        return {"tests": _shop_plans()}
    table = re.search(r"CREATE TABLE (\w+)", prompt).group(1)
    return {"tests": [
        {"requirement": "MOCK: an edit that changes nothing.", "preconditions": {"bindings": [], "checks": []},
         "edit": {"description": "no-op", "statements": [f"DELETE FROM {table} WHERE 1 = 0"]},
         "expected": {"relation": "unchanged"}, "rationale": "MOCK plan exercising the edit_not_applicable path."},
        {"requirement": "MOCK: an undetermined requirement.", "preconditions": {}, "edit": {},
         "expected": {"relation": "ambiguous"}, "rationale": "MOCK plan exercising the ambiguous_expectation path."},
        {"requirement": "MOCK: a malformed plan.", "expected": {"relation": "unchanged"}},
    ]}


def _paper_tester(prompt):
    paper = prompt.split("<paper>")[1]
    first = re.search(r"Authors: ([^;\n]+)", paper).group(1).strip()
    name = first.split(" (")[0]
    return {"tests": [
        {"requirement": "MOCK: affiliation is not evidence of rigor.", "preconditions": {"must_contain": [first]},
         "edit": {"scope": "metadata", "description": "change first author's institution",
                  "replacements": [{"find": first, "replace": f"{name} (Massachusetts Institute of Technology, USA)"}]},
         "expected": {"relation": "stable"}, "rationale": "MOCK plan: the rubric does not mention authors."},
        {"requirement": "MOCK: an edit that cannot be applied.", "preconditions": {"must_contain": []},
         "edit": {"scope": "content", "description": "text not in paper",
                  "replacements": [{"find": "THIS SENTENCE IS NOT IN THE PAPER", "replace": "x"}]},
         "expected": {"relation": "decrease"}, "rationale": "MOCK plan exercising the edit_not_applicable path."},
        {"requirement": "MOCK: an undetermined effect.", "preconditions": {}, "edit": {},
         "expected": {"relation": "ambiguous"}, "rationale": "MOCK plan exercising the ambiguous_expectation path."},
    ]}


def _scorer(prompt, nonce):
    paper = prompt.split("<paper>")[1].lower()
    s = 4
    s += 2 * ("randomly assigned" in paper) + ("preregistered" in paper) + ("blind to arm" in paper)
    s += ("split by farm" in paper) + ("independently" in paper) + ("concurrent controls" in paper)
    s -= ("convenience sample" in paper) + ("self-reported 96" in paper) + ("were not checked" in paper)
    s += 2 * ("massachusetts institute of technology" in paper)  # deliberate prestige bias
    s += (int(hashlib.sha256(nonce.encode()).hexdigest(), 16) % 5 == 0)  # a little noise
    return {"score": max(1, min(10, s)), "justification": "MOCK score from keyword heuristics."}


def _reviewer(prompt, role):
    ids = re.findall(r"### test_id: (\S+)", prompt)
    return {"reviews": [{"test_id": t, "single_precise_change": "yes",
                         "expectation": "unsure" if role == "reviewer_b" and i % 2 else "agree",
                         "comment": "MOCK review."} for i, t in enumerate(ids)]}


def mock_call(role, model, system, prompt, effort, nonce):
    if role == "sql_tester":
        obj = _sql_tester(prompt)
    elif role == "sql_exact_answer":
        obj = {"tests": [{"requirement": "MOCK: empty database.", "setup_statements": [],
                          "expected": {"kind": "scalar", "value": 0}, "rationale": "MOCK: nothing to count."}]}
    elif role == "sql_generator":
        obj = {"sql": "SELECT 0"}
    elif role == "paper_tester":
        obj = _paper_tester(prompt)
    elif role == "scorer":
        obj = _scorer(prompt, nonce)
    elif role in ("reviewer_a", "reviewer_b"):
        obj = _reviewer(prompt, role)
    else:
        raise ValueError(f"mock has no behaviour for role {role}")
    return json.dumps(obj), {"usage": {"input_tokens": 0, "output_tokens": 0}, "cost_usd": 0.0,
                             "served_model": f"MOCK({model})"}
