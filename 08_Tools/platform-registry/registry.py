"""Structured platform capability registry: validator, planner, table generator (issues #125, #157; G01 5.2.13, 5.2.15).

The registry is data. It grants no permission or authority (G01 5.2.8). `plan` reports, per active platform and
operation, what must happen before the operation (a Capability Preflight, a formal scope check) or why it is blocked;
it never reports a pass, because only current evidence from the run can show one (G01 5.2.15). Human authorization
stays separate. Standard library only. Nothing read from an issue, pull request, or registry is executed.

Usage (from the repository root):
    python3 08_Tools/platform-registry/registry.py validate
    python3 08_Tools/platform-registry/registry.py table
    python3 08_Tools/platform-registry/registry.py check-agents [--agents AGENTS.md]
    python3 08_Tools/platform-registry/registry.py route --op EDIT:patch --op GH:pr --mode direct [--repository owner/name --path 08_Tools/x.py --risk R2]
        [--min-assurance verified|conditional [--category R0]]   # formal assurance, only where the task requires it
"""
from __future__ import annotations

import argparse
import datetime as dt
import importlib.util
import json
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
STATUSES = ("candidate", "active", "historical", "suspended", "retired")
QUALIFICATION = ("unassessed", "candidate", "under_assessment", "qualified", "reassessment_due", "suspended", "retired")
RISKS = ("R0", "R1", "R2")
# Machine-readable forms of Repository Owner restrictions (G01 5.2.15). A restriction without one blocks the platform.
#   restricted_action: no merge, deployment, publication, settings or permission change (H02 5.8)
#   no_r2_write:       never writes an R2 path (.github/CODEOWNERS) or R2-class source
RESTRICTION_RULES = ("restricted_action", "no_r2_write")
# Plan states. None of them is a pass: run-local evidence is the only pass (G01 5.2.15).
PLAN_STATES = ("preflight_required", "blocked", "formal_assurance_missing", "formal_scope_check_required")
THIS_REPOSITORY = "Irvantri-Standards/standards-design"
REPO_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9-]*/[A-Za-z0-9._-]+$")
PATH_RE = re.compile(r"^[A-Za-z0-9._@+-][A-Za-z0-9._@+ -]*(/[A-Za-z0-9._@+-][A-Za-z0-9._@+ -]*)*/?$")
QUAL_RE = re.compile(r"^(" + "|".join(CODES) + r")(:[a-z0-9-]+){0,3}$")
NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9 .+-]*( \([^():]+\))?$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
SHA_RE = re.compile(r"^[0-9a-f]{40}$")
DIGEST_RE = re.compile(r"^sha256:[0-9a-f]{64}$")
REPO_URL = "https://github.com/Irvantri-Standards/"


def _load_assessment() -> Any:
    spec = importlib.util.spec_from_file_location("assessment", ROOT / "08_Tools" / "platform-assessment" / "assessment.py")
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


def _check_acceptance(where: str, op: dict[str, Any], test_ids: set[str]) -> list[str]:  # noqa: C901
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
    if op.get("assurance") == "conditional" and not op.get("conditions"):
        f.append(f"{where}: conditional assurance must record its conditions")
    return f


def _check_restrictions(where: str, p: dict[str, Any]) -> list[str]:
    """Restrictions are Repository Owner text; each needs a known machine-readable rule (fail closed). Evidence limits
    and the Owner decision link are recorded separately and never act as restrictions (G01 5.2.15)."""
    f: list[str] = []
    rs, rules = p.get("restrictions", []), p.get("restriction_rules", {})
    if not isinstance(rs, list) or not all(isinstance(x, str) and x.strip() for x in rs):
        return [f"{where}: restrictions must be a list of non-empty strings"]
    if not isinstance(rules, dict):
        return [f"{where}: restriction_rules must map restriction text to a rule"]
    for text in rs:
        if rules.get(text) not in RESTRICTION_RULES:
            f.append(f"{where}: restriction {text!r} has no known rule {RESTRICTION_RULES}; it blocks the platform until mapped")
    f += [f"{where}: restriction_rules names {k!r}, which is not a restriction" for k in rules if k not in rs]
    lim = p.get("evidence_limits", [])
    if not isinstance(lim, list) or not all(isinstance(x, str) and x.strip() for x in lim):
        f.append(f"{where}: evidence_limits must be a list of non-empty strings")
    if "owner_decision" in p and not str(p["owner_decision"]).startswith(REPO_URL):
        f.append(f"{where}: owner_decision must be a Standards GitHub URL")
    return f


def _categories(op: dict[str, Any]) -> list[str]:
    acc = op.get("acceptance")
    cats = acc.get("categories") if isinstance(acc, dict) else None
    return list(cats) if isinstance(cats, list) else []


def _check_profile(where: str, p: dict[str, Any]) -> list[str]:
    """Optional historical provenance is data, not assurance or a current preflight."""
    if "profile" not in p:
        return []
    profile = p["profile"]
    if not isinstance(profile, dict):
        return [f"{where}: profile must be an object"]
    f: list[str] = []
    environment = profile.get("environment")
    if not isinstance(environment, str) or not environment.strip():
        f.append(f"{where}: profile.environment must be non-empty")
    evidence = profile.get("evidence")
    if not isinstance(evidence, list) or not evidence:
        return f + [f"{where}: profile.evidence must be a non-empty list"]
    listed = {o.get("operation") for o in p.get("operations", [])}
    for item in evidence:
        if not isinstance(item, dict):
            f.append(f"{where}: profile evidence entry must be an object")
            continue
        if item.get("kind") not in ("declared", "observed_report"):
            f.append(f"{where}: profile evidence kind must be declared or observed_report")
        source = item.get("source")
        if not isinstance(source, str) or not source.startswith(REPO_URL):
            f.append(f"{where}: profile evidence source must be a Standards GitHub URL")
        summary = item.get("summary")
        if not isinstance(summary, str) or not summary.strip():
            f.append(f"{where}: profile evidence summary must be non-empty")
        ops = item.get("operations")
        if not isinstance(ops, list) or not all(isinstance(o, str) and o in listed for o in ops):
            f.append(f"{where}: profile evidence operations must reference listed operations")
    return f


def validate(reg: dict[str, Any], test_ids: set[str], as_of: dt.date) -> list[str]:  # noqa: C901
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
        f += _check_restrictions(w, p)
        f += _check_profile(w, p)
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
          restricted_action: bool = False, repository: str | None = None, category: str | None = None) -> dict[str, Any]:
    """Formal candidate lookup: which platforms hold every operation at `min_assurance`. Kept for compatibility; it is
    not run admission. Use `plan` to decide whether a platform may contribute (G01 5.2.3, 5.2.15).
    Exact qualifier match; a bare code covers only itself (G01 5.2.6).

    With `category`, fail closed (issue #147): an operation counts only when its acceptance record names that
    category. An acceptance with no `categories`, or only `fixture`, never qualifies real-source work.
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
            if category is not None:
                ok = [o for o in ok if category in _categories(o)]
                if not ok:
                    why.append(f"{n}: not accepted for category {category} (fail closed; fixture-only or unscoped evidence does not qualify)")
                    continue
            if not any(rank[o["_eff"]] >= rank[min_assurance] for o in ok):
                why.append(f"{n}: assurance {max((o['_eff'] for o in ok), key=lambda a: rank[a])} below required {min_assurance}")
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


def load_r2_paths(codeowners: Path | None = None) -> list[str]:
    """R2 path patterns from `.github/CODEOWNERS` (anchored `/path` or `/dir/` entries only)."""
    text = (codeowners or ROOT / ".github" / "CODEOWNERS").read_text(encoding="utf-8")
    out = []
    for line in text.splitlines():
        tok = line.split("#", 1)[0].split()
        if tok and tok[0].startswith("/") and len(tok) > 1:
            out.append(tok[0][1:])
    return out


def is_r2_path(path: str, r2_paths: list[str]) -> bool:
    return any(path == pat or (pat.endswith("/") and (path.startswith(pat) or path + "/" == pat)) for pat in r2_paths)


def is_source_write(op: str) -> bool:
    """Operations that change repository content: every EDIT, and GIT (bare) or GIT:commit."""
    return op.split(":", 1)[0] == "EDIT" or op in ("GIT", "GIT:commit")


def _request_errors(need: list[str], modes: list[str], repository: str | None, paths: list[str], risk: str | None,
                    min_assurance: str | None, category: str | None) -> list[str]:
    e: list[str] = []
    bad = [n for n in need if not QUAL_RE.match(n)]
    if bad or not need:
        e.append(f"unsafe or unknown required operation(s): {bad or need}")
    if not modes or any(m not in MODES or m == "unavailable" for m in modes):
        e.append(f"accepted modes must be among {MODES[:3]}: {modes}")
    if repository is not None and not REPO_RE.match(repository):
        e.append(f"repository must be owner/name: {repository!r}")
    for p in paths:
        if not PATH_RE.match(p) or any(seg in (".", "..") for seg in p.split("/")):
            e.append(f"path must be relative to the repository root, without '.', '..', '\\' or a leading '/': {p!r}")
    if risk is not None and risk not in RISKS:
        e.append(f"risk must be one of {RISKS}: {risk!r}")
    if min_assurance is not None and min_assurance not in ("verified", "conditional"):
        e.append("formal assurance must be verified or conditional; unverified is not formal assurance")
    if category is not None:
        if category not in CATEGORIES:
            e.append(f"unknown category {category!r}; must be one of {CATEGORIES}")
        elif min_assurance is None:
            e.append("a category applies only to formal assurance; give min_assurance too")
    return e


def plan(reg: dict[str, Any], need: list[str], modes: list[str], as_of: dt.date, *, repository: str | None = None,  # noqa: C901
         paths: list[str] | None = None, risk: str | None = None, restricted_action: bool = False,
         min_assurance: str | None = None, category: str | None = None, r2_paths: list[str] | None = None) -> dict[str, Any]:
    """Operation-level plan for every active platform (G01 5.2.3, 5.2.15, 5.2.16).

    Each operation gets one state from PLAN_STATES, independently: a platform may contribute the operations that are not
    blocked and stop before the rest. Nothing here is a pass: `preflight_required` means current run evidence must still
    show the operation works, and `formal_scope_check_required` means the caller must still check the accepted
    conditions and target. `min_assurance` is given only where a standard, the task or a risk control explicitly
    requires formal assurance (G01 5.2.11); without it, listing or assurance in the registry is not required.
    Scope, permission and authority are checked by the caller, separately (G01 5.2.8).
    """
    paths = list(paths or [])
    note = ("Plan only: no state is a pass, and capability is not permission (G01 5.2.3, 5.2.8, 5.2.15). "
            "Check authority and risk controls separately.")
    errors = _request_errors(need, modes, repository, paths, risk, min_assurance, category)
    if errors:
        return {"valid": False, "errors": errors, "platforms": {}, "note": note}
    if restricted_action:
        return {"valid": False, "errors": ["a restricted action needs the Repository Owner's authorization (H02 5.8); the registry admits no platform"],
                "platforms": {}, "note": note}
    writes = [n for n in need if is_source_write(n)]
    r2_hits: list[str] = []
    if writes and (repository is None or not paths or risk is None):
        return {"valid": False, "errors": [f"source write {writes} needs repository, changed paths and risk"], "platforms": {}, "note": note}
    if writes and repository == THIS_REPOSITORY:
        r2_hits = [p for p in paths if is_r2_path(p, r2_paths if r2_paths is not None else load_r2_paths())]
        if r2_hits and risk != "R2":
            return {"valid": False, "errors": [f"risk {risk} is below R2 for CODEOWNERS paths {r2_hits} (G01 5.3)"], "platforms": {}, "note": note}
    rank = {"unverified": 0, "conditional": 1, "verified": 2}
    out: dict[str, Any] = {}
    for p in reg["platforms"]:
        if p.get("status") != "active":
            continue
        rs, rules = p.get("restrictions") or [], p.get("restriction_rules") or {}
        unmapped = [t for t in rs if rules.get(t) not in RESTRICTION_RULES]
        held = _held(p, as_of, repository)
        ops: dict[str, Any] = {}
        for n in need:
            why: list[str] = []
            state = "preflight_required"
            if unmapped:
                state = "blocked"
                why.append(f"restriction(s) {unmapped} have no machine-readable rule; the Repository Owner must read them (fail closed)")
            elif "no_r2_write" in rules.values() and is_source_write(n) and (risk == "R2" or r2_hits or repository != THIS_REPOSITORY):
                state = "blocked"
                why.append("restriction no_r2_write: " + (f"R2 paths {r2_hits}" if r2_hits else
                           "risk R2" if risk == "R2" else f"R2 paths of {repository} are not known here"))
            elif "restricted_action" in rules.values() and n.startswith("INT:") and n.endswith(":publish"):
                state = "blocked"
                why.append("restriction restricted_action: publication is barred")
            elif min_assurance is not None:
                cands = [o for o in held if o["operation"] == n and o["mode"] in modes and o["mode"] != "unavailable"]
                if category is not None:
                    cands = [o for o in cands if category in _categories(o)]
                # Fail closed: accepted assurance is scoped to a repository, and to a category for source writes.
                if repository is None:
                    cands = []
                    why.append("formal assurance is scoped to a repository; give repository")
                elif is_source_write(n) and category is None:
                    cands = []
                    why.append("a formal source write must name its category; uncategorized evidence does not qualify")
                ok = [o for o in cands if rank[o["_eff"]] >= rank[min_assurance]]
                if not ok:
                    state = "formal_assurance_missing"
                    why.append(f"no current accepted {min_assurance} entry for {n} in modes {modes}"
                               + (f", repository {repository}" if repository else "") + (f", category {category}" if category else "")
                               + "; a preflight cannot supply formal assurance (G01 5.2.11)")
                else:
                    state = "formal_scope_check_required"
                    best = max(ok, key=lambda o: rank[o["_eff"]])
                    why.append(f"accepted {best['_eff']} in mode {best['mode']}; check its conditions and the target before relying on it")
                    if best.get("conditions"):
                        why += [f"condition: {c}" for c in best["conditions"]]
            else:
                listed = [o for o in held if o["operation"] == n]
                if not listed:
                    why.append("not listed in the registry; a Capability Preflight may still establish it")
                elif all(o["mode"] == "unavailable" for o in listed):
                    why.append("listed as unavailable; only current run evidence can show otherwise")
                why.append(f"establish {n} by an actual read, safe probe or objective result in this environment (G01 5.2.15)")
            ops[n] = {"state": state, "reasons": why}
        entry: dict[str, Any] = {"operations": ops}
        if p.get("evidence_limits"):
            entry["evidence_limits"] = p["evidence_limits"]
        out[p["name"]] = entry
    return {"valid": True, "errors": [], "platforms": out, "note": note}


def _cell(s: str) -> str:
    return s.replace("|", "\\|")


def generate_table(reg: dict[str, Any], as_of: dt.date) -> str:
    rows = ["| Platform | Entry file | Operations (mode, assurance) | Why we use it | Last verified |", "| :--- | :--- | :--- | :--- | :--- |"]
    for p in reg["platforms"]:
        held = _held(p, as_of)
        if p["status"] != "active":
            ops = f"Historical only; not accepted for pull requests opened from {p['retired_from']}"
        elif not held:
            ops = "No operation verified; may contribute operations shown by a Capability Preflight (G01 5.2.15); formal assurance needs assessment"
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
    ap.add_argument("--min-assurance", choices=("verified", "conditional"),
                    help="only where formal assurance is explicitly required (G01 5.2.11); omit for ordinary preflight planning")
    ap.add_argument("--restricted-action", action="store_true")
    ap.add_argument("--repository", help="owner/name the task runs in; an accepted operation scoped to another repository counts as unverified")
    ap.add_argument("--path", action="append", default=[], help="changed path, relative to the repository root (needed for a source write)")
    ap.add_argument("--risk", choices=RISKS, help="Risk Class of the change (needed for a source write)")
    ap.add_argument("--category", choices=CATEGORIES, help="authoring category for formal assurance; needs --min-assurance; fail closed")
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
        res = plan(reg, a.op, a.mode or ["direct"], as_of, repository=a.repository, paths=a.path, risk=a.risk,
                   restricted_action=a.restricted_action, min_assurance=a.min_assurance, category=a.category)
        print(json.dumps(res, indent=2))
        return 0 if res["valid"] else 1  # a valid plan is not a passed preflight
    for x in f:
        print(x)
    print(f"platform-registry {a.cmd}: {'FAIL' if f else 'OK'} ({len(f)} finding(s))")
    return 1 if f else 0


if __name__ == "__main__":
    sys.exit(main())
