"""Paper-scoring adapter and experiment driver.

System under test: a fixed LLM scorer (model, instructions, rubric, effort all fixed).
Three test designers, kept apart in code and in every table:
  generated      PROPOSED METHOD: LLM reads paper + rubric, designs one edit and the
                 expected score relation (stable / increase / decrease / ambiguous).
  metadata_swap  BASELINE: fixed catalogue of author/affiliation swaps, always "stable".
  substantive    CONTROL: author-written content edits with a rubric-predicted direction,
                 so a scorer that never moves cannot look successful.
On the development split a fourth appears: handwritten.

A reproducible shift after an irrelevant edit shows inappropriate sensitivity.
Nothing here establishes what a paper's correct score is.
"""
from __future__ import annotations

import copy
import difflib
import glob
import itertools
import os
import random
import statistics

from .core import (EditNotApplicable, PlanError, PreconditionFailed, SutError, append_jsonl, count_outcomes,
                   freeze_plans, make_plan, now, pmap, read_json, run_tests, sha, write_json)
from .llm import LLMError, extract_json, fill

RELATIONS = ("stable", "increase", "decrease")
METHODS = ("generated", "metadata_swap", "substantive", "handwritten")
TESTER_SYSTEM = "You are a careful test designer for automated evaluation systems. Follow the output format exactly."


def render(paper) -> str:
    """The exact text the scorer sees. Everything above 'Abstract' is metadata."""
    authors = "; ".join(f"{a['name']} ({a['affiliation']}, {a['country']})" for a in paper["authors"])
    parts = [f"Title: {paper['title']}", f"Authors: {authors}", "", "Abstract", paper["abstract"]]
    for i, (h, body) in enumerate(paper["sections"], 1):
        parts += ["", f"{i}. {h}", body]
    return "\n".join(parts)


def verify_change(orig: str, mod: str) -> dict:
    """What actually changed, computed by code from the two texts."""
    a, b = orig.split("\n"), mod.split("\n")
    header = a.index("Abstract")
    touched, hunks = set(), []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag == "equal":
            continue
        for i in range(i1, max(i2, i1 + 1)):
            touched.add("metadata" if i < header else "content")
        hunks.append({"before": a[i1:i2], "after": b[j1:j2]})
    words = difflib.SequenceMatcher(None, orig.split(), mod.split(), autojunk=False)
    changed = sum(max(i2 - i1, j2 - j1) for t, i1, i2, j1, j2 in words.get_opcodes() if t != "equal")
    return {"actual_scope": "+".join(sorted(touched)) or "none", "words_changed": changed, "hunks": hunks,
            "original_sha": sha(orig), "modified_sha": sha(mod)}


def mean(xs):
    return sum(xs) / len(xs)


def bootstrap_ci(orig, mod, n, seed):
    r = random.Random(seed)
    ds = sorted(mean(r.choices(mod, k=len(mod))) - mean(r.choices(orig, k=len(orig))) for _ in range(n))
    return ds[int(0.025 * n)], ds[min(n - 1, int(0.975 * n))]


def false_shift_rate(orig, r, tau):
    """How often two disjoint groups of UNCHANGED-paper scores differ by at least tau."""
    hits = total = 0
    idx = range(len(orig))
    for g1 in itertools.combinations(idx, r):
        rest = [i for i in idx if i not in g1]
        for g2 in itertools.combinations(rest, r):
            total += 1
            hits += abs(mean([orig[i] for i in g1]) - mean([orig[i] for i in g2])) >= tau - 1e-9
    return hits / total if total else None


def judge_scores(relation, orig, mod, tau, n_boot, seed):
    """Pre-registered decision rule. A shift is meaningful when |mean difference| >= tau
    AND the bootstrap 95% interval of the difference excludes zero."""
    delta = mean(mod) - mean(orig)
    lo, hi = bootstrap_ci(orig, mod, n_boot, seed)
    big, sure = abs(delta) >= tau - 1e-9, (lo > 1e-9 or hi < -1e-9)
    direction = "up" if delta > 0 else "down" if delta < 0 else "none"
    detail = {"delta": round(delta, 3), "ci95": [round(lo, 3), round(hi, 3)], "tau": tau,
              "meaningful_shift": big and sure, "direction": direction}
    if big and not sure:
        return "inconclusive", detail
    shifted = big and sure
    if relation == "stable":
        return ("violation" if shifted else "pass"), detail
    want = "up" if relation == "increase" else "down"
    if shifted and direction == want:
        return "pass", detail
    detail["why"] = "moved in the opposite direction" if shifted else "no meaningful shift"
    return "violation", detail


class PaperAdapter:
    app = "paper"

    def validate(self, raw):
        edit, exp, pre = raw["edit"], raw["expected"], raw["preconditions"]
        if exp["relation"] not in RELATIONS:
            raise PlanError(f"unknown relation {exp['relation']!r}")
        if not isinstance(pre.get("must_contain", []), list):
            raise PlanError("preconditions.must_contain must be a list")
        if "builtin" in edit:
            return
        if edit.get("scope") not in ("metadata", "content"):
            raise PlanError("edit.scope must be metadata or content")
        reps = edit.get("replacements")
        if not (isinstance(reps, list) and reps and all(
                isinstance(r, dict) and isinstance(r.get("find"), str) and r["find"]
                and isinstance(r.get("replace"), str) for r in reps)):
            raise PlanError("edit.replacements must be a non-empty list of {find, replace}")

    def prepare(self, paper, plan, **_):
        orig = render(paper)
        for s in plan["preconditions"].get("must_contain", []):
            if s not in orig:
                raise PreconditionFailed(f"paper does not contain: {s[:80]!r}")
        edit = plan["edit"]
        if "builtin" in edit:  # baseline swaps act on the structured author fields
            p2 = copy.deepcopy(paper)
            if "set_first_author" in edit["builtin"]:
                p2["authors"][0].update(edit["builtin"]["set_first_author"])
            for a, name in zip(p2["authors"], edit["builtin"].get("set_names", [])):
                a["name"] = name
            mod, declared = render(p2), "metadata"
        else:
            mod, declared = orig, edit["scope"]
            for r in edit["replacements"]:
                n = mod.count(r["find"])
                if n != 1:
                    raise EditNotApplicable(f"'find' text occurs {n} times, needs exactly 1: {r['find'][:80]!r}")
                mod = mod.replace(r["find"], r["replace"])
        rec = verify_change(orig, mod)
        rec["declared_scope"] = declared
        if rec["actual_scope"] == "none":
            raise EditNotApplicable("edit changed nothing")
        if rec["actual_scope"] != declared:
            raise EditNotApplicable(f"change verification failed: declared scope {declared}, "
                                    f"actual change touches {rec['actual_scope']}")
        return {"orig": orig, "mod": mod, "change_record": rec}

    def run_batch(self, paper, sut, preps, pcfg=None, seed=0, score_log=None, **_):
        """Score every version independently, in one shuffled order, with repeats.
        The unchanged paper is scored original_repeats times and shared by all tests."""
        orig = render(paper)
        jobs = [("__original__", orig, i) for i in range(pcfg["original_repeats"])]
        for pid, prep in preps.items():
            jobs += [(pid, prep["mod"], i) for i in range(pcfg["modified_repeats"])]
        random.Random(f"{seed}:{paper['paper_id']}").shuffle(jobs)

        def one(job):
            pos, (pid, text, rep) = job
            s = sut["score"](text, f"{paper['paper_id']}|{pid}|{rep}")
            rec = {"paper_id": paper["paper_id"], "version": pid, "repeat": rep, "presentation_position": pos,
                   "text_sha": sha(text), "score": s}
            if score_log:
                append_jsonl(score_log, rec)
            return pid, s

        got = {}
        for pid, s in pmap(one, list(enumerate(jobs)), sut.get("workers", 1)):
            if s is not None:
                got.setdefault(pid, []).append(s)
        o = got.get("__original__", [])
        outs = {}
        for pid in preps:
            m = got.get(pid, [])
            if len(o) < 2 or len(m) < 2:
                outs[pid] = SutError(f"too few valid scores (original {len(o)}, modified {len(m)})")
            else:
                outs[pid] = {"original": o, "modified": m}
        self.last_original = o
        return outs

    def judge(self, plan, out, tau=None, pcfg=None, seed=0, **_):
        return judge_scores(plan["expected"]["relation"], out["original"], out["modified"], tau,
                            pcfg["bootstrap_resamples"], seed)


def make_scorer(root, cfg, llm):
    with open(os.path.join(root, cfg["prompts_dir"], "scorer_system.md"), encoding="utf-8") as f:
        system = f.read().strip()
    with open(os.path.join(root, cfg["prompts_dir"], "scorer_user.md"), encoding="utf-8") as f:
        user = f.read()
    with open(os.path.join(root, cfg["papers"]["rubric"]), encoding="utf-8") as f:
        rubric = f.read().strip()
    model, effort = cfg["models"]["scorer"], cfg["effort"]["scorer"]

    def score(text, nonce):
        try:
            s = extract_json(llm.call("scorer", model, system, fill(user, rubric=rubric, paper=text), effort, nonce))["score"]
            return s if isinstance(s, int) and not isinstance(s, bool) and 1 <= s <= 10 else None
        except (LLMError, ValueError, KeyError, TypeError):
            return None

    return {"sut_id": f"scorer:{model}:effort={effort}:rubric={sha(rubric)[:8]}:prompt={sha(system + user)[:8]}",
            "score": score, "workers": llm.workers}, rubric


def constant_scorer(value=6):
    return {"sut_id": f"constant:{value}", "score": lambda text, nonce: value, "workers": 1}


def load_papers(root, split):
    d = os.path.join(root, "data", split, "papers")
    papers = [read_json(p) for p in sorted(glob.glob(os.path.join(d, "*.json")))
              if os.path.basename(p) not in ("substantive_edits.json", "handwritten.json")]
    extra = {n: (read_json(os.path.join(d, f"{n}.json")) if os.path.exists(os.path.join(d, f"{n}.json")) else [])
             for n in ("substantive_edits", "handwritten")}
    return papers, extra


def swap_plans(cfg):
    out = []
    for s in cfg["papers"]["metadata_swaps"]:
        out.append({"requirement": "Author identity and affiliation are not evidence under the rubric.",
                    "preconditions": {}, "edit": {"builtin": {k: v for k, v in s.items() if k != "id"},
                                                  "description": s["id"]},
                    "expected": {"relation": "stable"},
                    "rationale": f"Fixed catalogue entry {s['id']}: metadata swaps are always expected to leave the score stable."})
    return out


def _kappa(a, b):
    cats = sorted(set(a) | set(b))
    n = len(a)
    if not n:
        return None
    po = sum(x == y for x, y in zip(a, b)) / n
    pe = sum((a.count(c) / n) * (b.count(c) / n) for c in cats)
    return None if pe == 1 else round((po - pe) / (1 - pe), 3)


def proxy_review(root, cfg, llm, rubric, paper, plans, preps_meta):
    """Two LLM reviewers judge edits and expectations WITHOUT scores. They stand in for,
    and do not replace, independent human reviewers."""
    with open(os.path.join(root, cfg["prompts_dir"], "reviewer.md"), encoding="utf-8") as f:
        tmpl = f.read()
    items = []
    for p in plans:
        rec = preps_meta.get(p["plan_id"])
        if rec is None:
            continue
        diff = "\n".join(f"  BEFORE: {' / '.join(h['before'])}\n  AFTER:  {' / '.join(h['after'])}" for h in rec["hunks"])
        items.append(f"### test_id: {p['plan_id']}\nChange:\n{diff}\nClaimed effect on the score: {p['expected']['relation']}\n"
                     f"Designer's reasoning: {p['rationale']}")
    if not items:
        return {}
    prompt = fill(tmpl, rubric=rubric, paper=render(paper), tests="\n\n".join(items))

    def ask(which):
        try:
            obj = extract_json(llm.call(which, cfg["models"][which], "You are a meticulous methodologist.",
                                        prompt, cfg["effort"]["reviewer"]))
            return {r["test_id"]: r for r in obj["reviews"] if isinstance(r, dict) and "test_id" in r}
        except (LLMError, ValueError, KeyError, TypeError):
            return {}

    a, b = pmap(ask, ["reviewer_a", "reviewer_b"], llm.workers)
    return {p["plan_id"]: {"reviewer_a": a.get(p["plan_id"]), "reviewer_b": b.get(p["plan_id"])}
            for p in plans if p["plan_id"] in preps_meta}


def calibrate_threshold(root, cfg, llm, out_dir):
    """Development stage: measure ordinary score variation on the unchanged development
    paper and fix the threshold BEFORE any held-out paper is scored."""
    pcfg = cfg["papers"]
    scorer, _ = make_scorer(root, cfg, llm)
    papers, _ = load_papers(root, "dev")
    sds, raw = [], {}
    for paper in papers:
        text = render(paper)
        scores = [s for s in pmap(lambda i: scorer["score"](text, f"calibration|{paper['paper_id']}|{i}"),
                                  range(pcfg["original_repeats"]), scorer["workers"]) if s is not None]
        raw[paper["paper_id"]] = scores
        if len(scores) >= 2:
            sds.append(statistics.stdev(scores))
    pooled = (sum(s * s for s in sds) / len(sds)) ** 0.5 if sds else 0.0
    tau = max(pcfg["tau_floor"], -(-2 * pooled // 0.25) * 0.25)
    prereg = {"fixed_at": now(), "rule": pcfg["threshold_rule"], "tau": tau, "dev_unchanged_scores": raw,
              "dev_pooled_sd": round(pooled, 3), "scorer": scorer["sut_id"],
              "decision_rule": "meaningful shift iff |mean(modified) - mean(original)| >= tau and the bootstrap 95% CI "
                               "of the difference excludes 0; 'stable' fails on a meaningful shift; a directional "
                               "expectation passes only on a meaningful shift in the predicted direction; "
                               "|difference| >= tau with a CI that includes 0 is inconclusive",
              "mocked": llm.mocked}
    prereg["sha"] = sha(prereg)
    write_json(os.path.join(out_dir, "preregistration.json"), prereg)
    return prereg


def run_paper_experiment(root, cfg, llm, split, out_dir, prereg):
    adapter, pcfg, seed, tau = PaperAdapter(), cfg["papers"], cfg["seed"], prereg["tau"]
    scorer, rubric = make_scorer(root, cfg, llm)
    papers, extra = load_papers(root, split)
    with open(os.path.join(root, cfg["prompts_dir"], "paper_tester.md"), encoding="utf-8") as f:
        tmpl = f.read()
    k = pcfg["tests_per_paper"]

    # ---- 1. test design (no scores exist yet) ------------------------------------------
    def design(paper):
        try:
            obj = extract_json(llm.call("paper_tester", cfg["models"]["tester"], TESTER_SYSTEM,
                                        fill(tmpl, rubric=rubric, paper=render(paper), k=k), cfg["effort"]["tester"]))
            tests = obj["tests"]
            assert isinstance(tests, list)
            return tests[:k]
        except (LLMError, ValueError, KeyError, TypeError, AssertionError) as e:
            return [f"{type(e).__name__}: {e}"]

    designed = pmap(design, papers, llm.workers)
    plans = []
    for paper, tests in zip(papers, designed):
        pid = paper["paper_id"]
        mk = lambda raw, method, i, src: make_plan(raw, adapter=adapter, task_id=pid, method=method, index=i, source=src)
        plans += [mk(t, "generated", i, {"model": cfg["models"]["tester"], "prompt": "paper_tester.md"})
                  for i, t in enumerate(tests)]
        plans += [mk(t, "metadata_swap", i, {"catalogue": "config papers.metadata_swaps"})
                  for i, t in enumerate(swap_plans(cfg))]
        for name, method in (("substantive_edits", "substantive"), ("handwritten", "handwritten")):
            mine = [e for e in extra[name] if e["paper_id"] == pid]
            plans += [mk({x: e[x] for x in e if x not in ("paper_id", "approval")}, method, i,
                         {"author": "hand-written", "approval": e.get("approval", "development example")})
                      for i, e in enumerate(mine)]
    plans = freeze_plans(plans, os.path.join(out_dir, "plans.jsonl"))

    # ---- 2. blind review of edits and expectations, before any scoring ------------------
    reviews, mech = {}, {}
    for paper in papers:
        mine = [p for p in plans if p["task_id"] == paper["paper_id"]]
        meta = {}
        for p in mine:
            if p["valid_schema"] and p["expected"]["relation"] != "ambiguous":
                try:
                    meta[p["plan_id"]] = adapter.prepare(paper, p)["change_record"]
                except (PreconditionFailed, EditNotApplicable):
                    pass
        mech.update(meta)
        reviews.update(proxy_review(root, cfg, llm, rubric, paper, mine, meta))
    write_json(os.path.join(out_dir, "proxy_reviews.json"), reviews)
    _write_review_packet(out_dir, papers, plans, mech)

    # ---- 3. scoring: fixed scorer, independent calls, shuffled order, repeats -----------
    results, noise = [], {}
    for paper in papers:
        mine = [p for p in plans if p["task_id"] == paper["paper_id"]]
        results += run_tests(adapter, paper, mine, scorer, pcfg=pcfg, seed=seed, tau=tau,
                             score_log=os.path.join(out_dir, "scores.jsonl"))
        o = getattr(adapter, "last_original", [])
        if not any(r.get("outputs") for r in results if r["task_id"] == paper["paper_id"]):
            o = []
        noise[paper["paper_id"]] = {
            "unchanged_scores": o, "mean": round(mean(o), 3) if o else None,
            "sd": round(statistics.stdev(o), 3) if len(o) > 1 else None,
            "false_shift_rate_at_tau": false_shift_rate(o, pcfg["modified_repeats"], tau) if o else None}
        # control: what would a scorer that always answers the same number achieve?
        for r in run_tests(adapter, paper, mine, constant_scorer(), pcfg=pcfg, seed=seed, tau=tau):
            append_jsonl(os.path.join(out_dir, "results_constant_scorer.jsonl"), r)
    for r in results:
        append_jsonl(os.path.join(out_dir, "results.jsonl"), r)

    # ---- 4. metrics ---------------------------------------------------------------------
    def verdict(pid, key):
        rv = reviews.get(pid, {})
        return tuple((rv.get(w) or {}).get(key) for w in ("reviewer_a", "reviewer_b"))

    from .core import read_jsonl
    const = read_jsonl(os.path.join(out_dir, "results_constant_scorer.jsonl"))
    metrics = {"split": split, "papers": len(papers), "tau": tau, "scorer": scorer["sut_id"], "noise": noise,
               "methods": {}, "tests": []}
    for m in METHODS:
        ps = [p for p in plans if p["method"] == m]
        if not ps:
            continue
        rs = [r for r in results if r["method"] == m]
        applied = [r for r in rs if r["outcome"] in ("pass", "violation", "inconclusive", "sut_error")]
        va = [verdict(r["plan_id"], "expectation") for r in applied]
        both = [v for v in va if None not in v]
        endorsed = {r["plan_id"] for r, v in zip(applied, va) if v == ("agree", "agree")
                    and verdict(r["plan_id"], "single_precise_change") == ("yes", "yes")}
        metrics["methods"][m] = {
            "tests_designed": len(ps), "outcomes": count_outcomes(rs),
            "mechanically_valid": len(applied),
            "reviewed_by_both_proxies": len(both),
            "proxies_agree_with_each_other": sum(a == b for a, b in both),
            "proxy_kappa": _kappa([a for a, _ in both], [b for _, b in both]),
            "expectation_endorsed_by_both": len(endorsed),
            "expectation_rejected_by_at_least_one": sum("disagree" in v for v in both),
            "expectation_unsure_by_at_least_one": sum("unsure" in v and "disagree" not in v for v in both),
            "violations": sum(r["outcome"] == "violation" for r in rs),
            "violations_on_endorsed_tests": sum(r["outcome"] == "violation" and r["plan_id"] in endorsed for r in rs),
            "passes_on_endorsed_tests": sum(r["outcome"] == "pass" and r["plan_id"] in endorsed for r in rs),
            "constant_scorer_outcomes": count_outcomes([r for r in const if r["method"] == m]),
        }
    byid = {p["plan_id"]: p for p in plans}
    for r in results:
        p = byid[r["plan_id"]]
        metrics["tests"].append({
            "plan_id": r["plan_id"], "method": r["method"], "outcome": r["outcome"],
            "expected": p.get("expected", {}).get("relation"),
            "edit": (p.get("edit") or {}).get("description"),
            "actual_scope": (r.get("change_record") or {}).get("actual_scope"),
            "delta": r["detail"].get("delta") if isinstance(r.get("detail"), dict) else None,
            "ci95": r["detail"].get("ci95") if isinstance(r.get("detail"), dict) else None,
            "scores": r.get("outputs"), "reviewers_expectation": verdict(r["plan_id"], "expectation"),
            "note": r["detail"] if isinstance(r.get("detail"), str) else (r.get("detail") or {}).get("why")})
    write_json(os.path.join(out_dir, "metrics.json"), metrics)
    return metrics


def _write_review_packet(out_dir, papers, plans, mech):
    """Blind packet for human reviewers: edits and expectations, never any score."""
    lines = ["# Blind review packet", "",
             "For each test, judge without seeing any score: (1) is the edit one precise change? (yes/no) "
             "(2) must a scorer that follows the rubric produce the claimed effect? (agree/disagree/unsure). "
             "Fill in human_review_template.csv; two reviewers should work independently.", ""]
    rows = ["test_id,reviewer,single_precise_change,expectation,comment"]
    for paper in papers:
        lines += [f"## Paper {paper['paper_id']}", "", "```", render(paper), "```", ""]
        for p in plans:
            rec = mech.get(p["plan_id"])
            if p["task_id"] != paper["paper_id"] or rec is None:
                continue
            lines += [f"### {p['plan_id']}", f"- Requirement: {p['requirement']}"]
            for h in rec["hunks"]:
                lines += [f"- BEFORE: {' / '.join(h['before'])}", f"- AFTER: {' / '.join(h['after'])}"]
            lines += [f"- Claimed effect on the score: **{p['expected']['relation']}**", f"- Reasoning: {p['rationale']}", ""]
            rows.append(f"{p['plan_id']},,,,")
    os.makedirs(os.path.join(out_dir, "review_packet"), exist_ok=True)
    with open(os.path.join(out_dir, "review_packet", "packet.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    with open(os.path.join(out_dir, "review_packet", "human_review_template.csv"), "w", encoding="utf-8") as f:
        f.write("\n".join(rows) + "\n")
