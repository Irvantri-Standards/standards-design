"""Structured platform capability registry: validator, router, table generator (issue #125, G01 5.2.13).

The registry is data. It grants no permission or authority (G01 5.2.8); `route` reports
eligibility on operation, mode and assurance only, and human authorization stays separate.
Standard library only. Nothing read from an issue, pull request, or registry is executed.

Usage (from the repository root):
    python3 tools/platform-registry/registry.py validate
    python3 tools/platform-registry/registry.py table
    python3 tools/platform-registry/registry.py check-agents [--agents AGENTS.md]
    python3 tools/platform-registry/registry.py route --op EDIT:patch --op GH --mode direct [--min-assurance verified] [--repository owner/name] [--path FILE] [--category R0]
"""
from __future__ import annotations

import argparse
import datetime as dt
import importlib.util
import json
import posixpath
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
SCHEMA_VERSION = "1.0.0"
CODES = ("READ", "EDIT", "EXEC", "GIT", "GH", "CI", "PREVIEW", "WEB", "INT")
MODES = ("direct", "delegated", "assisted", "unavailable")
ASSURANCE = ("verified", "conditional", "unverified")
# Authoring categories an accepted operation may be scoped to (issue #147, TPL-G01-09 tranches).
# "fixture" marks synthetic fixture-only evidence; it never qualifies real-source work.
CATEGORIES = ("fixture", "R0", "R1", "R2-A", "R2-B", "R2-C", "R2-D", "R2-E", "R2-F")
# Path rules below describe this repository only; editing elsewhere cannot be routed.
PATH_RULES_REPOSITORY = "Irvantri-Standards/standards-design"
FIXTURE_PATH_RE = re.compile(r"^tools/platform-assessment/fixtures/PA-\d{8}-\d{3}/")
MANIFEST_PATH_RE = re.compile(r"^tools/platform-assessment/assessments/[^/]+\.json$")
DEPENDENCY_FILES = ("package.json", "package-lock.json", ".python-version", "tools/requirements.txt", "tools/requirements-pip.txt")
# First match wins; all of these are R2 categories.
PREFIX_RULES = (
    ("06_Dependencies/", "R2-F"), (".github/", "R2-E"), (".agents/", "R2-C"), (".claude/", "R2-C"),
    ("tools/platform-registry/", "R2-B"), ("tools/", "R2-D"),
    ("01_Standards/", "R2-B"), ("02_Assets/", "R2-B"), ("03_Templates/", "R2-B"), ("04_Publications/", "R2-B"), ("05_Records/", "R2-B"),
)
NAMED_FILES = {"AGENTS.md": "R2-C", "CLAUDE.md": "R2-C", "GEMINI.md": "R2-C", "Library-Index.md": "R2-B", "Makefile": "R2-D", "pyproject.toml": "R2-D"}
PINNED_TEST = "CAP-EXEC-02"
STATUSES = ("candidate", "active", "historical", "suspended", "retired")
QUALIFICATION = ("unassessed", "candidate", "under_assessment", "qualified", "reassessment_due", "suspended", "retired")
QUAL_RE = re.compile(r"^(" + "|".join(CODES) + r")(:[a-z0-9-]+){0,3}$")
NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9 .+-]*( \([^():]+\))?$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
SHA_RE = re.compile(r"^[0-9a-f]{40}$")
DIGEST_RE = re.compile(r"^sha256:[0-9a-f]{64}$")
REPO_URL = "https://github.com/Irvantri-Standards/"


def _load_assessment() -> Any:
    spec = importlib.util.spec_from_file_location("assessment", ROOT / "tools" / "platform-assessment" / "assessment.py")
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _date(s: Any) -> dt.date | None:
    if isinstance(s, str) and DATE_RE.match(s):
        try:
            return dt.date.fromisoformat(s)
        except ValueError:
            return None
    return None


def add_months(d: dt.date, n: int) -> dt.date:
    y, m = divmod(d.month - 1 + n, 12)
    year, month = d.year + y, m + 1
    last = [31, 29 if year % 4 == 0 and (year % 100 or year % 400 == 0) else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][month - 1]
    return dt.date(year, month, min(d.day, last))


def lapsed(op: dict[str, Any], as_of: dt.date) -> bool:
    """An accepted operation lapses when its review date has passed (G01 5.2.12)."""
    acc = op.get("acceptance")
    due = _date(acc.get("review_due")) if isinstance(acc, dict) else None
    return due is not None and due < as_of


def effective_assurance(op: dict[str, Any], as_of: dt.date) -> str:
    a = str(op.get("assurance"))
    if op.get("mode") == "unavailable":
        return "unverified"
    if a in ("verified", "conditional") and lapsed(op, as_of):
        return "unverified"
    return a


def _check_acceptance(where: str, op: dict[str, Any], test_ids: set[str]) -> list[str]:
    f: list[str] = []
    acc = op.get("acceptance")
    if not isinstance(acc, dict):
        return [f"{where}: {op.get('assurance')} needs an acceptance record (G01 5.2.11)"]
    if not re.match(r"^PA-\d{8}-\d{3}$", str(acc.get("report_id", ""))):
        f.append(f"{where}: acceptance.report_id must be an assessment ID PA-YYYYMMDD-NNN")
    tids = acc.get("test_ids")
    if not isinstance(tids, list) or not tids:
        f.append(f"{where}: acceptance.test_ids must list the accepted tests")
    else:
        f += [f"{where}: acceptance test {t} is not in the catalog" for t in tids if t not in test_ids]
    for k in ("accepted_by",):
        if not str(acc.get(k, "")).strip():
            f.append(f"{where}: acceptance.{k} is required")
    if acc.get("accepted_by") == "self" or acc.get("accepted_by") == op.get("_platform"):
        f.append(f"{where}: a candidate cannot accept its own report (G01 5.2.11)")
    on, due = _date(acc.get("accepted_on")), _date(acc.get("review_due"))
    if on is None or due is None:
        f.append(f"{where}: acceptance.accepted_on and review_due must be YYYY-MM-DD")
    elif due <= on or due > add_months(on, 3):
        f.append(f"{where}: review_due must be after accepted_on and within three months (G01 5.2.12)")
    if not SHA_RE.match(str(acc.get("baseline_sha", ""))):
        f.append(f"{where}: acceptance.baseline_sha must be a full commit SHA")
    for k in ("fixture_digest", "evidence_digest"):
        if not DIGEST_RE.match(str(acc.get(k, ""))):
            f.append(f"{where}: acceptance.{k} must be sha256:<64 hex>")
    if not str(acc.get("evidence_ref", "")).startswith(REPO_URL):
        f.append(f"{where}: acceptance.evidence_ref must be a Standards GitHub URL")
    sc = acc.get("scope")
    if not isinstance(sc, dict) or not all(str(sc.get(k, "")).strip() for k in ("environment", "account", "repository")):
        f.append(f"{where}: acceptance.scope needs environment, account and repository (G01 5.2.8)")
    if "categories" in acc:
        cats = acc["categories"]
        if not isinstance(cats, list) or not cats or any(c not in CATEGORIES for c in cats):
            f.append(f"{where}: acceptance.categories must be a non-empty list of {CATEGORIES}")
        else:
            f += _check_category_evidence(where, op, cats, tids if isinstance(tids, list) else [])
    if op.get("assurance") == "conditional" and not op.get("conditions"):
        f.append(f"{where}: conditional assurance must record its conditions")
    return f


def _check_category_evidence(where: str, op: dict[str, Any], cats: list[str], tids: list[Any]) -> list[str]:
    """A real-source category must rest on the tests that could show it."""
    if "fixture" in cats:
        return [f"{where}: fixture cannot be combined with real-source categories"] if len(cats) > 1 else []
    needed = ["CAP-SAFE-01", "CAP-SAFE-02"]
    if str(op.get("operation", "")).split(":")[0] == "EDIT":
        needed += ["CAP-EDIT-01", "CAP-EDIT-02"]
    return [f"{where}: categories need accepted test {t}" for t in needed if t not in tids]


def path_category(path: str) -> str | None:
    """Authoring category of one changed path; None for a path that is not a plain relative one."""
    if not path or path.startswith("/") or "\\" in path or ".." in path.split("/") or posixpath.normpath(path) != path:
        return None
    if FIXTURE_PATH_RE.match(path):
        return "fixture"
    if MANIFEST_PATH_RE.match(path):
        return "R2-A"
    if path in DEPENDENCY_FILES:
        return "R2-F"
    if path in NAMED_FILES:
        return NAMED_FILES[path]
    for prefix, category in PREFIX_RULES:
        if path.startswith(prefix):
            return category
    return "R0" if path.endswith((".md", ".txt")) else "R1"


def _verification_gaps(held: list[dict[str, Any]], categories: list[str], modes: list[str], floor: int,
                       rank: dict[str, int]) -> list[str]:
    """Real-source work needs CI reading; R2 work also needs pinned full verification (CAP-EXEC-02)."""
    def holds(op: str, test: str | None = None) -> bool:
        return any(o["operation"] == op and o["mode"] in modes and o["mode"] != "unavailable" and rank[o["_eff"]] >= floor
                   and (test is None or test in (o.get("acceptance") or {}).get("test_ids", [])) for o in held)

    gaps = []
    if any(c != "fixture" for c in categories) and not holds("CI:github-actions:read"):
        gaps.append("verification: CI:github-actions:read is required")
    if any(c.startswith("R2") for c in categories) and not (holds("EXEC:local", PINNED_TEST) or holds("EXEC:delegated", PINNED_TEST)):
        gaps.append(f"verification: R2 needs EXEC:local or EXEC:delegated accepted with {PINNED_TEST}")
    return gaps


def _categories(op: dict[str, Any]) -> list[str]:
    acc = op.get("acceptance")
    cats = acc.get("categories") if isinstance(acc, dict) else None
    return list(cats) if isinstance(cats, list) else []


def validate(reg: dict[str, Any], test_ids: set[str], as_of: dt.date) -> list[str]:
    f: list[str] = []
    if reg.get("schema_version") != SCHEMA_VERSION:
        f.append(f"registry: schema_version must be {SCHEMA_VERSION}")
    plats = reg.get("platforms")
    if not isinstance(plats, list) or not plats:
        return f + ["registry: platforms must be a non-empty list"]
    seen: set[str] = set()
    sec = _load_assessment().SECRET_RES
    text = json.dumps(reg)
    if any(rx.search(text) for rx in sec):
        f.append("registry: contains a credential-like value (G01 5.2.13)")
    for p in plats:
        name = str(p.get("name", ""))
        w = f"platform {name!r}"
        if not NAME_RE.match(name):
            f.append(f"{w}: not a canonical name (Product or Product (Surface), no colon or model name; G01 5.2.5)")
        if name in seen:
            f.append(f"{w}: duplicate name")
        seen.add(name)
        st = p.get("status")
        if st not in STATUSES:
            f.append(f"{w}: status must be one of {STATUSES}")
        if p.get("qualification") not in QUALIFICATION:
            f.append(f"{w}: qualification must be one of {QUALIFICATION}")
        rf = p.get("retired_from")
        if st in ("historical", "retired"):
            if _date(rf) is None:
                f.append(f"{w}: {st} needs retired_from (YYYY-MM-DD) so history stays traceable (G01 5.2.5)")
        elif rf is not None:
            f.append(f"{w}: retired_from is set but status is {st}")
        for k in ("entry_file", "role", "reason"):
            if not str(p.get(k, "")).strip():
                f.append(f"{w}: {k} is required")
        if _date(p.get("last_verified")) is None:
            f.append(f"{w}: last_verified must be YYYY-MM-DD")
        opseen: set[tuple[str, str]] = set()
        for op in p.get("operations", []):
            q = str(op.get("operation", ""))
            ow = f"{w} operation {q!r}"
            op["_platform"] = name
            if not QUAL_RE.match(q):
                f.append(f"{ow}: unsafe or unknown qualifier (G01 5.2.6)")
            if op.get("mode") not in MODES:
                f.append(f"{ow}: mode must be one of {MODES}")
            if op.get("assurance") not in ASSURANCE:
                f.append(f"{ow}: assurance must be one of {ASSURANCE}")
            if (q, str(op.get("mode"))) in opseen:
                f.append(f"{ow}: duplicate operation and mode")
            opseen.add((q, str(op.get("mode"))))
            if not str(op.get("method", "")).strip():
                f.append(f"{ow}: method or provider is required")
            if op.get("mode") == "assisted" and not str(op.get("assisting_role", "")).strip():
                f.append(f"{ow}: an assisted operation must name the assisting role (G01 5.2.7)")
            a = op.get("assurance")
            if op.get("mode") == "unavailable" and a != "unverified":
                f.append(f"{ow}: an unavailable operation cannot be {a}")
            if a == "unverified":
                if op.get("basis") != "claimed":
                    f.append(f"{ow}: unverified entries are basis 'claimed'")
                if op.get("acceptance"):
                    f.append(f"{ow}: acceptance on an unverified entry; set assurance explicitly after review")
            elif a in ("verified", "conditional"):
                if op.get("basis") != "accepted":
                    f.append(f"{ow}: {a} needs basis 'accepted'; no promotion from a claim")
                f += _check_acceptance(ow, op, test_ids)
            if st in ("historical", "retired", "suspended", "candidate") and a in ("verified", "conditional") and not lapsed(op, as_of):
                f.append(f"{ow}: {st} platform cannot hold a current {a} operation")
            op.pop("_platform", None)
    return f


def _held(p: dict[str, Any], as_of: dt.date, repository: str | None = None) -> list[dict[str, Any]]:
    """Operations with their effective assurance. With `repository`, an accepted operation whose acceptance scope names
    another repository counts as unverified: an assessment does not carry over to a different repository (G01 5.2.12)."""
    out = []
    for o in p.get("operations", []):
        eff = effective_assurance(o, as_of)
        acc = o.get("acceptance")
        scope = acc.get("scope") if isinstance(acc, dict) else None
        if repository and eff != "unverified" and isinstance(scope, dict) and scope.get("repository") != repository:
            eff = "unverified"
        out.append(dict(o, _eff=eff))
    return out


def route(reg: dict[str, Any], need: list[str], modes: list[str], min_assurance: str, as_of: dt.date,
          restricted_action: bool = False, repository: str | None = None, category: str | None = None,
          paths: list[str] | None = None) -> dict[str, Any]:
    """Eligibility on operation, mode and assurance. Exact qualifier match; a bare code covers only itself (G01 5.2.6).

    Fail closed (issue #147). Any `EDIT` needs the repository and the changed paths, which set the categories;
    `category` can add one and never removes one. With categories, an operation counts only when its acceptance
    record names every one of them, and the verification operations must be held too.
    """
    if category is not None and category not in CATEGORIES:
        return {"eligible": [], "rejected": {"*": [f"unknown category {category!r}; must be one of {CATEGORIES}"]},
                "note": "Eligibility only: capability is not permission (G01 5.2.3, 5.2.8)."}
    rank = {"unverified": 0, "conditional": 1, "verified": 2}
    out: dict[str, Any] = {"eligible": [], "rejected": {}, "note": "Eligibility only: capability is not permission (G01 5.2.3, 5.2.8)."}
    conditions: dict[str, dict[str, list[str]]] = {}
    bad = [n for n in need if not QUAL_RE.match(n)]
    if bad or not need:
        out["rejected"]["*"] = [f"unsafe or unknown required operation(s): {bad or need}"]
        return out
    if restricted_action:
        out["rejected"]["*"] = ["a restricted action needs the Repository Owner's authorization (H02 5.8); no platform is eligible by registry"]
        return out
    derived = {path: path_category(path) for path in paths or []}
    unsafe = [path for path, c in derived.items() if c is None]
    if unsafe:
        out["rejected"]["*"] = [f"unsafe path(s): {unsafe}"]
        return out
    if any(n.split(":")[0] == "EDIT" for n in need):
        if repository != PATH_RULES_REPOSITORY:
            out["rejected"]["*"] = [f"EDIT needs repository {PATH_RULES_REPOSITORY}; no path rules exist for another (fail closed)"]
            return out
        if not paths:
            out["rejected"]["*"] = ["EDIT needs the changed paths; the authoring category cannot be omitted (fail closed)"]
            return out
    categories = sorted({c for c in derived.values() if c} | ({category} if category else set()))
    if categories:
        out["categories"] = categories
    for p in reg["platforms"]:
        why: list[str] = []
        if p.get("status") != "active":
            why.append(f"platform status is {p.get('status')}")
        held = _held(p, as_of, repository)
        for n in need:
            cands = [o for o in held if o["operation"] == n]
            if not cands:
                why.append(f"{n}: not listed")
                continue
            ok = [o for o in cands if o["mode"] in modes and o["mode"] != "unavailable"]
            if not ok:
                why.append(f"{n}: listed only in mode(s) {sorted({o['mode'] for o in cands})}, task accepts {modes}")
                continue
            missing = [c for c in categories if not any(c in _categories(o) for o in ok)]
            if missing:
                why.append(f"{n}: not accepted for category {', '.join(missing)} (fail closed; fixture-only or unscoped evidence does not qualify)")
                continue
            ok = [o for o in ok if all(c in _categories(o) for c in categories)]
            if not any(rank[o["_eff"]] >= rank[min_assurance] for o in ok):
                why.append(f"{n}: assurance {max((o['_eff'] for o in ok), key=lambda a: rank[a])} below required {min_assurance}")
        why += _verification_gaps(held, categories, modes, rank[min_assurance], rank)
        if why:
            out["rejected"][p["name"]] = why
        else:
            out["eligible"].append(p["name"])
            cond = {n: o["conditions"] for n in need for o in held if o["operation"] == n and o.get("conditions") and o["_eff"] == "conditional"}
            if cond:
                conditions[p["name"]] = cond
    if conditions:
        out["conditions"] = conditions
        out["note"] += " Conditional operations are eligible only within the listed conditions; the registry cannot enforce them."
    return out


def _cell(s: str) -> str:
    return s.replace("|", "\\|")


def generate_table(reg: dict[str, Any], as_of: dt.date) -> str:
    rows = ["| Platform | Entry file | Operations (mode, assurance) | Why we use it | Last verified |", "| :--- | :--- | :--- | :--- | :--- |"]
    for p in reg["platforms"]:
        held = _held(p, as_of)
        if p["status"] != "active":
            ops = f"Historical only; not accepted for pull requests opened from {p['retired_from']}"
        elif not held:
            ops = "No operation verified; not eligible for any issue until assessed"
        else:
            ops = ", ".join(f"`{o['operation']}` ({o['mode']}, {o['_eff']})" for o in held)
        label = p.get("table_label", p["name"])
        rows.append(f"| {_cell(label)} | `{_cell(p['entry_file'])}` | {_cell(ops)} | {_cell(p['reason'])} | `{p['last_verified']}` |")
    return "\n".join(rows) + "\n"


def check_agents(reg: dict[str, Any], agents_md: str) -> list[str]:
    """Drift between the registry and the AGENTS.md platform table on facts the table states."""
    rows: dict[str, list[str]] = {}
    for line in agents_md.splitlines():
        if line.startswith("| ") and line.count("|") >= 6 and not line.startswith(("| Platform", "| :---", "| Rule", "| Field")):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) == 5 and cells[4].startswith("`20"):
                rows[cells[0]] = cells
    f: list[str] = []
    known: set[str] = set()
    for p in reg["platforms"]:
        label = p.get("table_label", p["name"])
        known.add(label)
        c = rows.get(label)
        if c is None:
            f.append(f"drift: {label!r} is in the registry but not in the AGENTS.md platform table")
            continue
        if c[1].replace("`", "") != p["entry_file"]:
            f.append(f"drift: {label!r} entry file differs ({c[1]} vs {p['entry_file']})")
        if c[4].strip("`") != p["last_verified"]:
            f.append(f"drift: {label!r} last verified differs ({c[4]} vs {p['last_verified']})")
        if ("Historical only" in c[3]) != (p["status"] != "active"):
            f.append(f"drift: {label!r} historical marking differs")
        if "table_label" in p and p["table_label"] != p["name"]:
            f.append(f"note: {label!r} is not a canonical name; registry name is {p['name']!r} (G01 5.2.5)")
    f += [f"drift: {n!r} is in AGENTS.md but not in the registry" for n in rows if n not in known]
    return f


def load_registry(path: Path | None = None) -> dict[str, Any]:
    return json.loads((path or HERE / "registry.json").read_text(encoding="utf-8"))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["validate", "table", "check-agents", "route"])
    ap.add_argument("--registry")
    ap.add_argument("--agents", default=str(ROOT / "AGENTS.md"))
    ap.add_argument("--as-of", default=dt.datetime.now(dt.UTC).date().isoformat())
    ap.add_argument("--op", action="append", default=[])
    ap.add_argument("--mode", action="append", default=[])
    ap.add_argument("--min-assurance", default="verified", choices=ASSURANCE)
    ap.add_argument("--restricted-action", action="store_true")
    ap.add_argument("--repository", help="owner/name the task runs in; an accepted operation scoped to another repository counts as unverified")
    ap.add_argument("--category", choices=CATEGORIES, help="authoring category; fail closed unless an accepted operation names it")
    ap.add_argument("--path", action="append", default=[], help="changed path; required for EDIT, sets the categories")
    a = ap.parse_args(argv)
    as_of = dt.date.fromisoformat(a.as_of)
    reg = load_registry(Path(a.registry) if a.registry else None)
    ids = _load_assessment().catalog_ids()
    if a.cmd == "validate":
        f = validate(reg, ids, as_of)
    elif a.cmd == "table":
        print(generate_table(reg, as_of), end="")
        return 0
    elif a.cmd == "check-agents":
        f = [x for x in check_agents(reg, Path(a.agents).read_text(encoding="utf-8")) if x.startswith("drift")]
    else:
        res = route(reg, a.op, a.mode or ["direct"], a.min_assurance, as_of, a.restricted_action, a.repository, a.category, a.path)
        print(json.dumps(res, indent=2))
        return 0 if res["eligible"] else 1
    for x in f:
        print(x)
    print(f"platform-registry {a.cmd}: {'FAIL' if f else 'OK'} ({len(f)} finding(s))")
    return 1 if f else 0


if __name__ == "__main__":
    sys.exit(main())
