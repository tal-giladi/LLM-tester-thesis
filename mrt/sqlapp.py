"""SQL adapter: the tester designs a data change; the frozen candidate SQL is
executed on the original database and on an isolated modified copy.

Plan fields for this application
  preconditions: {"bindings": [{"name", "sql"}], "checks": [{"sql", "op", "value", "description"?}]}
      bindings pick concrete values from whatever database state the test runs on
      (first column of first row); a binding that matches no row fails the preconditions.
  edit:          {"statements": ["INSERT/UPDATE/DELETE ... :binding_name ..."], "description"?}
  expected:      {"relation": one of RELATIONS, "value": number where needed}
"""
from __future__ import annotations

import glob
import importlib.util
import os
import sqlite3

from .core import EditNotApplicable, PlanError, PreconditionFailed, SutError

TESTER_RELATIONS = ("unchanged", "scalar_delta", "scalar_increases", "scalar_decreases", "row_count_delta")
BASELINE_RELATIONS = ("empty_or_zero", "scalar_not_increase")  # used only by the fixed-rule suite
NEEDS_VALUE = ("scalar_delta", "row_count_delta")

_READ = {sqlite3.SQLITE_SELECT, sqlite3.SQLITE_READ, sqlite3.SQLITE_FUNCTION, sqlite3.SQLITE_RECURSIVE}
_WRITE = _READ | {sqlite3.SQLITE_INSERT, sqlite3.SQLITE_UPDATE, sqlite3.SQLITE_DELETE,
                  sqlite3.SQLITE_TRANSACTION, sqlite3.SQLITE_SAVEPOINT}
_OPS = {"==": lambda a, b: a == b, "!=": lambda a, b: a != b, ">": lambda a, b: a > b,
        ">=": lambda a, b: a >= b, "<": lambda a, b: a < b, "<=": lambda a, b: a <= b}


def load_domains(root: str, split: str) -> list:
    domains = []
    for path in sorted(glob.glob(os.path.join(root, "data", split, "sql", "*.py"))):
        name = os.path.splitext(os.path.basename(path))[0]
        spec = importlib.util.spec_from_file_location(f"mrt_data_{split}_{name}", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        mod.NAME = name
        for t in mod.TASKS:
            t["domain"] = name
        domains.append(mod)
    return domains


def build_db(domain, seed) -> sqlite3.Connection:
    """seed=None gives the empty schema."""
    conn = sqlite3.connect(":memory:")
    conn.executescript(domain.DDL)
    if seed is not None:
        for sql, params in domain.build(seed):
            conn.execute(sql, params)
    conn.commit()
    return conn


def clone(conn) -> sqlite3.Connection:
    c = sqlite3.connect(":memory:")
    conn.backup(c)
    return c


def _norm(v):
    if isinstance(v, float) and v == int(v):
        return int(v)
    if isinstance(v, float):
        return round(v, 6)
    if isinstance(v, bytes):
        return v.hex()
    return v


def _exec(conn, sql, params, allowed):
    sql = sql.strip().rstrip(";").strip()
    budget = [200]

    def tick():
        budget[0] -= 1
        return 1 if budget[0] < 0 else 0

    conn.set_authorizer(lambda action, *a: sqlite3.SQLITE_OK if action in allowed else sqlite3.SQLITE_DENY)
    conn.set_progress_handler(tick, 100_000)
    try:
        cur = conn.execute(sql, params or {})
        rows = cur.fetchall() if cur.description else []
        return [[_norm(v) for v in r] for r in rows]
    finally:
        conn.set_authorizer(None)
        conn.set_progress_handler(None, 0)


def query(conn, sql, params=None) -> list:
    """Read-only execution. Raises sqlite3.Error."""
    return _exec(conn, sql, params, _READ)


def tables(conn) -> list:
    return [r[0] for r in conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name")]


def snapshot(conn) -> dict:
    return {t: [[_norm(v) for v in r] for r in conn.execute(f'SELECT * FROM "{t}"')] for t in tables(conn)}


def db_diff(orig, mod) -> dict:
    """What actually changed, row by row, as verified by code."""
    a, b, out = snapshot(orig), snapshot(mod), {}
    for t in a:
        ra, rb = [repr(r) for r in a[t]], [repr(r) for r in b[t]]
        removed, added = list(ra), []
        for r in rb:
            if r in removed:
                removed.remove(r)
            else:
                added.append(r)
        if added or removed:
            out[t] = {"added": added, "removed": removed}
    return out


def sample_rows(conn, n=3) -> str:
    parts = []
    for t in tables(conn):
        cols = [r[1] for r in conn.execute(f'PRAGMA table_info("{t}")')]
        rows = conn.execute(f'SELECT * FROM "{t}" LIMIT {n}').fetchall()
        parts.append(f"{t} ({', '.join(cols)}):\n" + "\n".join("  " + repr(tuple(r)) for r in rows))
    return "\n".join(parts)


def scalar(rows):
    """The single numeric cell of a 1x1 result, else None."""
    if len(rows) == 1 and len(rows[0]) == 1 and isinstance(rows[0][0], (int, float)) \
            and not isinstance(rows[0][0], bool):
        return rows[0][0]
    return None


def same_rows(a, b) -> bool:
    return sorted(map(repr, a)) == sorted(map(repr, b))


def compare(expected, out_o, out_m):
    """Does the expected relation hold between original and modified outputs?"""
    rel, k = expected["relation"], expected.get("value")
    if rel == "unchanged":
        return same_rows(out_o, out_m), f"original={out_o} modified={out_m}"
    if rel == "row_count_delta":
        d = len(out_m) - len(out_o)
        return d == k, f"row count {len(out_o)} -> {len(out_m)} (delta {d}, expected {k})"
    if rel == "empty_or_zero":
        ok = out_m == [] or (len(out_m) == 1 and len(out_m[0]) == 1 and out_m[0][0] in (0, None))
        return ok, f"modified={out_m}"
    so, sm = scalar(out_o), scalar(out_m)
    if so is None or sm is None:
        return False, f"output is not a single number: original={out_o} modified={out_m}"
    d = sm - so
    ok = {"scalar_delta": lambda: abs(d - k) < 1e-6, "scalar_increases": lambda: d > 1e-9,
          "scalar_decreases": lambda: d < -1e-9, "scalar_not_increase": lambda: d <= 1e-9}[rel]()
    return ok, f"{so} -> {sm} (delta {_norm(float(d))}" + (f", expected {k})" if rel == "scalar_delta" else ")")


def _builtin(conn, name):
    """Fixed-rule edits that need code rather than SQL statements."""
    conn.execute("PRAGMA foreign_keys=OFF")
    ts = tables(conn)
    if name == "empty":
        for t in ts:
            conn.execute(f'DELETE FROM "{t}"')
    elif name == "id_offset":
        for t in ts:
            for col in [r[1] for r in conn.execute(f'PRAGMA table_info("{t}")')]:
                if col.endswith("_id"):
                    conn.execute(f'UPDATE "{t}" SET "{col}" = -("{col}" + 1000)')
                    conn.execute(f'UPDATE "{t}" SET "{col}" = -"{col}"')
    elif name == "halve_largest":
        big = max(ts, key=lambda t: conn.execute(f'SELECT COUNT(*) FROM "{t}"').fetchone()[0])
        conn.execute(f'DELETE FROM "{big}" WHERE rowid % 2 = 0')
    else:
        raise EditNotApplicable(f"unknown builtin edit {name}")
    conn.commit()


class SqlAdapter:
    app = "sql"

    def validate(self, raw):
        pre, edit, exp = raw["preconditions"], raw["edit"], raw["expected"]
        if exp["relation"] not in TESTER_RELATIONS + BASELINE_RELATIONS:
            raise PlanError(f"unknown relation {exp['relation']!r}")
        if exp["relation"] in NEEDS_VALUE and (not isinstance(exp.get("value"), (int, float))
                                                 or isinstance(exp.get("value"), bool)):
            raise PlanError(f"relation {exp['relation']} needs a numeric value")
        for b in pre.get("bindings", []):
            if not (isinstance(b, dict) and isinstance(b.get("name"), str) and isinstance(b.get("sql"), str)):
                raise PlanError("each binding needs name and sql")
        for c in pre.get("checks", []):
            if not (isinstance(c, dict) and isinstance(c.get("sql"), str) and c.get("op") in _OPS and "value" in c):
                raise PlanError("each check needs sql, op and value")
        if "builtin" in edit:
            return
        st = edit.get("statements")
        if not (isinstance(st, list) and st and all(isinstance(s, str) and s.strip() for s in st)):
            raise PlanError("edit.statements must be a non-empty list of SQL strings")

    def prepare(self, task, plan, db=None, **_):
        """Check starting conditions on `db`, then apply the edit to an isolated copy."""
        pre, edit = plan["preconditions"], plan["edit"]
        kinds = pre.get("answer_kind_in")
        if kinds and task.get("answer_kind") not in kinds:
            raise PreconditionFailed(f"rule applies only to {kinds} questions")
        orig = clone(db)
        params = {}
        for b in pre.get("bindings", []):
            try:
                rows = query(orig, b["sql"], params)
            except sqlite3.Error as e:
                raise PreconditionFailed(f"binding {b['name']}: {e}") from e
            if not rows or rows[0][0] is None:
                raise PreconditionFailed(f"binding {b['name']} matched no row")
            params[b["name"]] = rows[0][0]
        for c in pre.get("checks", []):
            try:
                rows = query(orig, c["sql"], params)
                val = rows[0][0] if rows else None
                ok = _OPS[c["op"]](val, c["value"])
            except (sqlite3.Error, TypeError) as e:
                raise PreconditionFailed(f"check error: {e}") from e
            if not ok:
                raise PreconditionFailed(f"check failed: {c.get('description') or c['sql']} "
                                         f"(got {val!r}, needed {c['op']} {c['value']!r})")
        mod = clone(orig)
        if "builtin" in edit:
            _builtin(mod, edit["builtin"])
        else:
            mod.execute("PRAGMA foreign_keys=ON")
            try:
                for s in edit["statements"]:
                    _exec(mod, s, params, _WRITE)
                mod.commit()
            except sqlite3.Error as e:
                raise EditNotApplicable(f"edit failed: {e}") from e
        diff = db_diff(orig, mod)
        if not diff:
            raise EditNotApplicable("edit changed no rows")
        return {"orig": orig, "mod": mod, "bindings": params, "change_record": diff}

    def run_batch(self, task, sut, preps, **_):
        outs = {}
        for pid, prep in preps.items():
            try:
                outs[pid] = {"original": query(prep["orig"], sut["sql"]), "modified": query(prep["mod"], sut["sql"])}
            except sqlite3.Error as e:
                outs[pid] = SutError(f"candidate SQL failed: {e}")
        return outs

    def judge(self, plan, out, **_):
        holds, detail = compare(plan["expected"], out["original"], out["modified"])
        return ("pass" if holds else "violation"), detail


def fixed_rule_plans() -> list:
    """Baseline: a small fixed catalogue of data changes, the same for every question."""
    count_like = {"answer_kind_in": ["count", "sum"]}
    return [
        {"requirement": "The answer does not depend on the particular id values used as keys.",
         "preconditions": dict(count_like), "edit": {"builtin": "id_offset", "description": "add 1000 to every *_id column"},
         "expected": {"relation": "unchanged"}, "rationale": "Fixed rule R1: consistent key renumbering preserves counts and sums."},
        {"requirement": "With no data at all there is nothing to report.",
         "preconditions": {}, "edit": {"builtin": "empty", "description": "delete every row of every table"},
         "expected": {"relation": "empty_or_zero"}, "rationale": "Fixed rule R2: an empty database gives an empty result or zero."},
        {"requirement": "Removing data cannot make a count or total larger.",
         "preconditions": dict(count_like), "edit": {"builtin": "halve_largest", "description": "delete every second row of the largest table"},
         "expected": {"relation": "scalar_not_increase"}, "rationale": "Fixed rule R3: counts and totals are monotone in the data."},
    ]
