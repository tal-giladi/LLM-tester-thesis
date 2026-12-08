"""Render results/<run>/summary.md from the metrics files. Numbers only; interpretation lives in REPORT.md."""
from __future__ import annotations

SQL_LABEL = {"generated": "generated relation tests (PROPOSED)", "exact_answer": "exact-answer synthetic data (baseline)",
             "fixed_rules": "fixed rule suite (baseline)", "handwritten": "hand-written (development)",
             "handwritten_faulty": "hand-written FAULTY expectation (development)"}
PAPER_LABEL = {"generated": "generated edits (PROPOSED)", "metadata_swap": "fixed metadata swaps (baseline)",
               "substantive": "substantive edits (directional control)", "handwritten": "hand-written (development)"}


def _frac(d):
    return f"{d['flagged']}/{d['of']}"


def _table(head, rows):
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    return out + ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]


def sql_section(m, cost):
    L = [f"### SQL, {m['split']} split ({m['tasks']} questions)", "",
         "Candidate queries by label: " + ", ".join(f"{k} {v}" for k, v in m["candidates"].items()), ""]
    rows = []
    for k, d in m["methods"].items():
        v = d["test_validity"]
        rows.append([SQL_LABEL[k], d["tests_designed"], v.get("valid", 0), v.get("unsound", 0), v.get("not_applicable", 0),
                     v.get("ambiguous", 0), v.get("invalid_plan", 0), f"{d['tasks_with_a_valid_test']}/{m['tasks']}"])
    L += ["Did the tester design a valid test? (validity judged with the reference query on several database states)", ""]
    L += _table(["designer", "tests", "valid", "unsound", "not applicable", "declared ambiguous", "malformed", "questions with a valid test"], rows)
    rows = []
    for k, d in m["methods"].items():
        rows.append([SQL_LABEL[k], _frac(d["detection_injected"]["all"]), _frac(d["detection_injected"]["valid"]),
                     _frac(d["detection_natural"]["all"]), _frac(d["false_alarm_correct"]["all"]),
                     _frac(d["false_alarm_correct"]["valid"]), _frac(d["false_alarm_natural_correct"]["all"])])
    L += ["", "Wrong queries flagged and correct queries falsely flagged (a query is flagged when any test reports a violation)", ""]
    L += _table(["designer", "injected wrong flagged (all tests)", "injected wrong flagged (valid tests only)",
                 "natural wrong flagged", "reviewed-correct falsely flagged (all tests)",
                 "reviewed-correct falsely flagged (valid tests only)", "generated-correct falsely flagged"], rows)
    if "wrong_candidates" in m:
        L += ["", f"Wrong queries caught only by valid generated tests, missed by both baselines: {len(m['caught_only_by_generated_valid_tests'])} "
                  f"of {m['wrong_candidates']} {m['caught_only_by_generated_valid_tests']}",
              f"Wrong queries caught by a valid baseline test but by no generated test: {len(m['caught_by_baselines_valid_but_not_generated'])} "
              f"{m['caught_by_baselines_valid_but_not_generated']}",
              f"Wrong queries missed by every method: {len(m['missed_by_every_method'])} {m['missed_by_every_method']}"]
    return L + [""]


def paper_section(m):
    L = [f"### Paper scoring, {m['split']} split ({m['papers']} papers)", "",
         f"Scorer: `{m['scorer']}`. Pre-registered threshold tau = {m['tau']} score points.", ""]
    L += _table(["paper", "unchanged-paper scores", "mean", "SD", "false-shift rate at tau"],
                [[p, n["unchanged_scores"], n["mean"], n["sd"], n["false_shift_rate_at_tau"]] for p, n in m["noise"].items()])
    rows = []
    for k, d in m["methods"].items():
        o = d["outcomes"]
        rows.append([PAPER_LABEL[k], d["tests_designed"], d["mechanically_valid"], o.get("ambiguous_expectation", 0),
                     o.get("edit_not_applicable", 0) + o.get("precondition_failed", 0), o.get("invalid_plan", 0),
                     f"{d['expectation_endorsed_by_both']}/{d['reviewed_by_both_proxies']}",
                     d["expectation_rejected_by_at_least_one"], d["proxy_kappa"]])
    L += ["", "Did the tester design a valid test? (reviewers are two LLM PROXIES, not humans)", ""]
    L += _table(["designer", "tests", "applied and verified", "declared ambiguous", "not applicable", "malformed",
                 "endorsed by both proxy reviewers", "rejected by at least one", "proxy kappa"], rows)
    rows = []
    for k, d in m["methods"].items():
        o = d["outcomes"]
        rows.append([PAPER_LABEL[k], o.get("pass", 0), o.get("violation", 0), o.get("inconclusive", 0), o.get("sut_error", 0),
                     d["violations_on_endorsed_tests"], d["constant_scorer_outcomes"]])
    L += ["", "Did the scorer violate an expectation?", ""]
    L += _table(["designer", "pass", "violation", "inconclusive", "scorer error", "violations on endorsed tests",
                 "same tests against a constant scorer"], rows)
    L += ["", "Every test", ""]
    L += _table(["test", "edit", "verified scope", "expected", "outcome", "mean shift", "95% CI", "proxy reviewers"],
                [[t["plan_id"], t["edit"], t["actual_scope"], t["expected"], t["outcome"], t["delta"], t["ci95"],
                  "/".join(str(x) for x in t["reviewers_expectation"])] for t in m["tests"]])
    return L + [""]


def render_summary(manifest, acceptance, sql, papers, prereg, cost):
    L = [f"# Pilot run {manifest['run_id']}", ""]
    if manifest["mocked"]:
        L += ["> **MOCKED RUN.** Every model reply in this run came from the deterministic mock backend. "
              "These numbers test the pipeline only and say nothing about any real model.", ""]
    L += [f"Backend: `{manifest['backend']}`. Config: `{manifest['config_version']}`. Started {manifest['started']}.", ""]
    L += ["## Acceptance check (hand-written plans, no model)", ""]
    L += [f"- {'PASS' if ok else 'FAIL'}: {d}" for d, ok in acceptance]
    L += ["", "## SQL", ""]
    for m in sql:
        L += sql_section(m, cost)
    L += ["## Paper scoring", ""]
    if prereg:
        L += [f"Threshold fixed at {prereg['fixed_at']} from development data only: tau = {prereg['tau']} "
              f"(development unchanged-paper scores {prereg['dev_unchanged_scores']}, pooled SD {prereg['dev_pooled_sd']}).", ""]
    for m in papers:
        L += paper_section(m)
    L += ["## Model calls and cost", ""]
    L += _table(["role", "model served", "calls", "errors", "input tokens", "output tokens", "cost USD"],
                [[r, ", ".join(d["models"]), d["calls"], d["errors"], d["input_tokens"], d["output_tokens"], d["cost_usd"]]
                 for r, d in sorted(cost.items())])
    return "\n".join(L) + "\n"
