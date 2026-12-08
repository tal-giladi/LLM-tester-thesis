"""LLM access with a full call log, so every run can be replayed.

Backends:
  anthropic   official SDK (needs ANTHROPIC_API_KEY or an `ant auth login` profile)
  claude_cli  the local `claude -p` command (uses the Claude Code sign-in)
  mock        deterministic canned behaviour, no network; every output is labelled MOCK
  replay      serves responses from a previous run's llm_calls.jsonl

No server-side model fallback is enabled on purpose: the scorer and generator
must stay one fixed model version, so a refusal is recorded as an error
instead of being silently answered by a different model.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import tempfile

from .core import append_jsonl, now, read_jsonl, sha


class LLMError(Exception):
    pass


def fill(template: str, **kw) -> str:
    for k, v in kw.items():
        template = template.replace("{{" + k + "}}", str(v))
    return template


def extract_json(text: str):
    """Parse the first JSON object in a model reply. Raises ValueError."""
    text = text.strip()
    try:
        return json.loads(text)
    except ValueError:
        pass
    m = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.S)
    if m:
        try:
            return json.loads(m.group(1))
        except ValueError:
            pass
    i = text.find("{")
    if i < 0:
        raise ValueError("no JSON object in reply")
    obj, _ = json.JSONDecoder().raw_decode(text[i:])
    return obj


def _anthropic_backend():
    import anthropic

    client = anthropic.Anthropic()

    def call(model, system, prompt, effort):
        try:
            resp = client.messages.create(
                model=model,
                max_tokens=16000,
                system=system,
                messages=[{"role": "user", "content": prompt}],
                output_config={"effort": effort},
            )
        except anthropic.RateLimitError as e:
            raise LLMError(f"rate limited: {e}") from e
        except anthropic.APIStatusError as e:
            raise LLMError(f"api error {e.status_code}: {e.message}") from e
        except anthropic.APIConnectionError as e:
            raise LLMError(f"connection error: {e}") from e
        if resp.stop_reason == "refusal":
            raise LLMError("model refused the request")
        text = "".join(b.text for b in resp.content if b.type == "text")
        usage = {"input_tokens": resp.usage.input_tokens, "output_tokens": resp.usage.output_tokens}
        return text, {"usage": usage, "cost_usd": None, "served_model": resp.model}

    return call


def _claude_cli_backend():
    exe = shutil.which("claude")
    if not exe:
        raise LLMError("`claude` command not found on PATH")
    workdir = tempfile.mkdtemp(prefix="mrt_cli_")  # empty dir: no project instructions leak in

    def call(model, system, prompt, effort):
        cmd = [exe, "-p", "--model", model, "--system-prompt", system, "--tools", "",
               "--output-format", "json", "--no-session-persistence",
               "--setting-sources", "", "--effort", effort]
        last = None
        for _ in range(3):
            try:
                proc = subprocess.run(cmd, input=prompt.encode("utf-8"), capture_output=True,
                                      cwd=workdir, timeout=600)
                out = json.loads(proc.stdout.decode("utf-8", "replace"))
                if out.get("is_error") or "result" not in out:
                    raise LLMError(str(out.get("result") or out)[:300])
                served = ",".join(sorted(out.get("modelUsage", {}))) or model
                u = out.get("usage", {})
                usage = {"input_tokens": u.get("input_tokens", 0) + u.get("cache_creation_input_tokens", 0)
                         + u.get("cache_read_input_tokens", 0), "output_tokens": u.get("output_tokens", 0)}
                return out["result"], {"usage": usage, "cost_usd": out.get("total_cost_usd"),
                                       "served_model": served}
            except (subprocess.TimeoutExpired, ValueError, LLMError) as e:
                last = e
        raise LLMError(f"claude cli failed: {last}")

    return call


class LLM:
    def __init__(self, backend: str, log_path: str, replay_from: str | None = None, workers: int = 6):
        self.backend_name = backend
        self.log_path = log_path
        self.workers = workers if backend in ("claude_cli", "anthropic") else 1
        self.mocked = backend == "mock"
        self._replay = None
        if backend == "replay":
            self._replay = {r["key"]: r for r in read_jsonl(os.path.join(replay_from, "llm_calls.jsonl"))}
            self.mocked = any(r.get("backend") == "mock" for r in self._replay.values())
        elif backend == "mock":
            from .mock import mock_call
            self._call = mock_call
        elif backend == "anthropic":
            self._call = _anthropic_backend()
        elif backend == "claude_cli":
            self._call = _claude_cli_backend()
        else:
            raise ValueError(f"unknown backend {backend}")

    def call(self, role: str, model: str, system: str, prompt: str, effort: str = "medium", nonce: str = "") -> str:
        """One model call. `nonce` distinguishes intentional repeats of the same request."""
        key = sha({"role": role, "model": model, "system": system, "prompt": prompt,
                   "effort": effort, "nonce": nonce})
        if self._replay is not None:
            if key not in self._replay:
                raise LLMError(f"replay: no recorded call for role={role} nonce={nonce}")
            src = self._replay[key]
            rec = {**src, "replayed": True}
            append_jsonl(self.log_path, rec)
            if src.get("error"):
                raise LLMError(src["error"])
            return src["response"]
        rec = {"key": key, "ts": now(), "backend": self.backend_name, "role": role, "model": model,
               "effort": effort, "nonce": nonce, "system": system, "prompt": prompt}
        try:
            if self.mocked:
                text, meta = self._call(role, model, system, prompt, effort, nonce)
            else:
                text, meta = self._call(model, system, prompt, effort)
        except LLMError as e:
            append_jsonl(self.log_path, {**rec, "response": None, "error": str(e)})
            raise
        append_jsonl(self.log_path, {**rec, "response": text, **meta})
        return text


def cost_by_role(log_path: str) -> dict:
    out = {}
    for r in read_jsonl(log_path):
        d = out.setdefault(r["role"], {"calls": 0, "cost_usd": 0.0, "input_tokens": 0, "output_tokens": 0,
                                       "errors": 0, "models": set()})
        d["calls"] += 1
        d["cost_usd"] += r.get("cost_usd") or 0.0
        u = r.get("usage") or {}
        d["input_tokens"] += u.get("input_tokens", 0)
        d["output_tokens"] += u.get("output_tokens", 0)
        d["errors"] += 1 if r.get("error") else 0
        d["models"].add(r.get("served_model") or r["model"])
    for d in out.values():
        d["models"] = sorted(d["models"])
        d["cost_usd"] = round(d["cost_usd"], 4)
    return out
