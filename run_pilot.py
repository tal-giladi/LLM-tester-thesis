"""Run the whole pilot with one command.

    python run_pilot.py                       # mock backend: free, offline, labelled MOCK
    python run_pilot.py --backend claude_cli  # real models through the local `claude` command
    python run_pilot.py --backend anthropic   # real models through the Anthropic SDK
    python run_pilot.py --replay results/RUN  # re-execute a finished run from its recorded model replies

Stages, in order: acceptance check, SQL development, paper development (fixes the
score-shift threshold), SQL held-out, paper held-out, summary.
"""
from __future__ import annotations

import argparse
import glob
import os
import platform
import sys
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)

from mrt.core import now, read_json, sha, write_json  # noqa: E402
from mrt.llm import LLM, cost_by_role  # noqa: E402
from mrt.papers import calibrate_threshold, run_paper_experiment  # noqa: E402
from mrt.report import render_summary  # noqa: E402
from mrt.sqleval import acceptance_check, run_sql_experiment  # noqa: E402


def file_hashes():
    out = {}
    for pat in ("prompts/**/*.md", "config/*", "data/**/*.py", "data/**/*.json", "mrt/*.py"):
        for p in sorted(glob.glob(os.path.join(ROOT, pat), recursive=True)):
            with open(p, encoding="utf-8") as f:
                out[os.path.relpath(p, ROOT).replace("\\", "/")] = sha(f.read())[:16]
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--backend", choices=["mock", "claude_cli", "anthropic"], default="mock")
    ap.add_argument("--replay", metavar="RUN_DIR", help="replay a previous run from its llm_calls.jsonl")
    ap.add_argument("--config", default=os.path.join(ROOT, "config", "pilot.json"))
    ap.add_argument("--out", help="output directory (default results/<timestamp>-<backend>)")
    ap.add_argument("--only", choices=["sql", "papers"], help="run one application only")
    args = ap.parse_args(argv)

    if args.replay:
        cfg = read_json(os.path.join(args.replay, "manifest.json"))["config"]
        backend = "replay"
    else:
        cfg, backend = read_json(args.config), args.backend
    run_id = time.strftime("%Y%m%d-%H%M%S") + "-" + backend
    out = args.out or os.path.join(ROOT, "results", run_id)
    os.makedirs(out, exist_ok=True)
    llm = LLM(backend, os.path.join(out, "llm_calls.jsonl"), replay_from=args.replay)
    manifest = {"run_id": run_id, "backend": backend, "replay_of": args.replay, "mocked": llm.mocked,
                "config_version": cfg["version"], "config": cfg, "started": now(), "python": platform.python_version(),
                "file_hashes": file_hashes(), "only": args.only}
    write_json(os.path.join(out, "manifest.json"), manifest)

    acceptance = acceptance_check(ROOT, cfg)
    write_json(os.path.join(out, "acceptance.json"), acceptance)
    sql, papers, prereg = [], [], None
    if args.only != "papers":
        sql.append(run_sql_experiment(ROOT, cfg, llm, "dev", os.path.join(out, "sql_dev")))
    if args.only != "sql":
        prereg = calibrate_threshold(ROOT, cfg, llm, os.path.join(out, "paper_dev"))
        papers.append(run_paper_experiment(ROOT, cfg, llm, "dev", os.path.join(out, "paper_dev"), prereg))
    if args.only != "papers":
        sql.append(run_sql_experiment(ROOT, cfg, llm, "heldout", os.path.join(out, "sql_heldout")))
    if args.only != "sql":
        papers.append(run_paper_experiment(ROOT, cfg, llm, "heldout", os.path.join(out, "paper_heldout"), prereg))

    cost = cost_by_role(os.path.join(out, "llm_calls.jsonl"))
    manifest["finished"] = now()
    write_json(os.path.join(out, "manifest.json"), manifest)
    summary = render_summary(manifest, acceptance, sql, papers, prereg, cost)
    with open(os.path.join(out, "summary.md"), "w", encoding="utf-8") as f:
        f.write(summary)
    print(summary)
    print(f"Results written to {out}")
    return 0 if all(ok for _, ok in acceptance) else 1


if __name__ == "__main__":
    sys.exit(main())
