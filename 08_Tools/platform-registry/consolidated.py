"""Opt-in consolidated platform capability ledger validator and resolver (issue #267; G01 v4.2.0 §§5.2.17-5.2.21).

Read-only companion contract (`irvantri.platform-assessment-ledger`, schema 1.0.0) alongside the
existing single-repository registry (`registry.json` / `registry.py`). Standard library only.

Guarantees:
  * no network access, no subprocess execution, no repository mutation, no automatic promotion;
  * registry data grants no permission, merge authority, or G03 Inspector qualification (G01 §5.2.8);
  * separates historical acceptance/outcomes from current effective assurance and reasons;
  * fails closed on inactive pilot, missing/stale/conflicting pins, unverified context,
    revocations, dependency invalidation, missing safety snapshots, expiry, or local prohibitions;
  * ordinary Capability Preflight (G01 §5.2.15) stays separate from formal assurance.

Usage (from the repository root):
    python3 08_Tools/platform-registry/consolidated.py validate
    python3 08_Tools/platform-registry/consolidated.py inventory [--repository owner/name] [--surface name]
    python3 08_Tools/platform-registry/consolidated.py review-due [--as-of YYYY-MM-DD]
    python3 08_Tools/platform-registry/consolidated.py resolve \\
        --repository Irvantri-Standards/standards-array-framework --surface "ChatGPT (Web)" \\
        --op GH:issue --mode direct --target issue-6 --as-of 2026-12-16 \\
        --pin-sha <40-hex> --pin-decision saf.owner.7725929143 --current-sha <40-hex> --verified-context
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
DEFAULT_LEDGER = HERE / "consolidated.json"

SCHEMA_ID = "irvantri.platform-assessment-ledger"
SCHEMA_VERSION = "1.0.0"
G01_VERSION = "4.2.0"

PILOT_STATUSES = ("proposed", "inactive", "active")
ADOPTION_STATES = ("inactive", "pinned", "active")
LIFECYCLES = ("candidate", "active", "historical", "suspended", "retired")
CODES = ("READ", "EDIT", "EXEC", "GIT", "GH", "CI", "PREVIEW", "WEB", "INT")
MODES = ("direct", "delegated", "assisted", "unavailable")
ASSURANCES = ("verified", "conditional", "unverified")
OUTCOMES = ("PASS", "FAIL", "BLOCKED", "NOT_TESTED", "N/A")
DISPOSITIONS = ("accepted", "pending", "blocked")
SCOPE_CLASSES = ("platform", "environment", "repository", "service", "snapshot")
TIME_PRECISIONS = ("date", "utc_second", "bounded_window")
INTEGRITY_METHODS = (
    "sealed_report_sha256",
    "git_blob_sha",
    "reviewed_issue_comment_snapshot",
    "migration_capture_sha256",
    "none",
)
RESTRICTION_RULES = ("restricted_action", "no_r2_write", "scope_prohibition")
REVOCATION_TARGETS = ("evidence", "claim", "decision", "repository", "surface", "safety_snapshot")
REVOCATION_IMPACTS = ("shared_runtime_or_connector", "repository_toolchain", "single_target")
REVOCATION_STATUSES = ("active", "superseded")

PILOT_REPOSITORIES = frozenset({
    "Irvantri-Standards/standards-design",
    "Irvantri-Standards/standards-array-framework",
})
REPO_URL_PREFIX = "https://github.com/Irvantri-Standards/"

KEY_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,39}$")
TARGET_SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")
FORBIDDEN_TARGETS = frozenset({"all", "any", "wildcard", "global", "unrestricted"})
REPO_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9-]*/[A-Za-z0-9._-]+$")
QUAL_RE = re.compile(r"^(" + "|".join(CODES) + r")(:[a-z0-9-]+){0,3}$")
NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9 .+-]*( \([^():]+\))?$")
ASSESSMENT_ID_RE = re.compile(r"^PA-(?:[A-Z0-9]+-)?\d{8}-\d{3}$")
EVIDENCE_ID_RE = re.compile(r"^PA-(?:[A-Z0-9]+-)?\d{8}-\d{3}@v\d+\.\d+/[A-Za-z0-9._-]+$")
DECISION_ID_RE = re.compile(r"^[a-z0-9-]+\.[a-z0-9-]+\.[A-Za-z0-9_-]+$")
EVENT_ID_RE = re.compile(r"^rev\.[a-z0-9-]+\.\d{8}\.[0-9]{3}$")
SNAPSHOT_ID_RE = re.compile(r"^safe\.[a-z0-9-]+\.[a-z0-9-]+$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
UTC_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")
SHA40_RE = re.compile(r"^[0-9a-f]{40}$")
DIGEST_RE = re.compile(r"^sha256:[0-9a-f]{64}$")
SAFE_PATH_RE = re.compile(r"^[A-Za-z0-9._-]+(/[A-Za-z0-9._-]+)*$")


def _load_assessment() -> Any:
    spec = importlib.util.spec_from_file_location(
        "assessment", ROOT / "08_Tools" / "platform-assessment" / "assessment.py",
    )
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _parse_date(value: Any) -> dt.date | None:
    if isinstance(value, str) and DATE_RE.fullmatch(value):
        try:
            return dt.date.fromisoformat(value)
        except ValueError:
            return None
    return None


def _parse_utc_or_date(value: Any) -> bool:
    if not isinstance(value, str):
        return False
    if DATE_RE.fullmatch(value):
        return _parse_date(value) is not None
    if UTC_RE.fullmatch(value):
        return _parse_date(value[:10]) is not None
    return False


def add_months(d: dt.date, n: int) -> dt.date:
    y, m = divmod(d.month - 1 + n, 12)
    year, month = d.year + y, m + 1
    days = [31, 29 if year % 4 == 0 and (year % 100 or year % 400 == 0) else 28,
            31, 30, 31, 30, 31, 31, 30, 31, 30, 31][month - 1]
    return dt.date(year, month, min(d.day, days))


def op_slug(operation: str) -> str:
    return operation.lower().replace(":", "-")


def build_claim_id(
    repo_key: str,
    surface_key: str,
    assessment_id: str,
    operation: str,
    mode: str,
    target_slug: str,
) -> str:
    return f"{repo_key}.{surface_key}.{assessment_id.lower()}.{op_slug(operation)}.{mode}.{target_slug}"


def load_ledger(path: Path = DEFAULT_LEDGER) -> dict[str, Any]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise TypeError("consolidated ledger root must be a JSON object")
    return data


def _is_standards_url(value: Any) -> bool:
    return isinstance(value, str) and value.startswith(REPO_URL_PREFIX) and not any(c.isspace() for c in value)


def _check_restriction_mapping(where: str, restrictions: Any, rules: Any) -> list[str]:
    f: list[str] = []
    if not isinstance(restrictions, list) or not all(isinstance(x, str) and x.strip() for x in restrictions):
        return [f"{where}: restrictions must be a list of non-empty strings"]
    if not isinstance(rules, dict):
        return [f"{where}: restriction_rules must be a mapping"]
    for text in restrictions:
        if rules.get(text) not in RESTRICTION_RULES:
            f.append(f"{where}: restriction {text!r} has unknown rule {rules.get(text)!r}")
    for key in rules:
        if key not in restrictions:
            f.append(f"{where}: restriction_rules contains unreferenced restriction {key!r}")
    return f


def _validate_header(ledger: dict[str, Any]) -> list[str]:
    f: list[str] = []
    if ledger.get("schema_id") != SCHEMA_ID:
        f.append(f"ledger: schema_id must be {SCHEMA_ID!r}")
    if ledger.get("schema_version") != SCHEMA_VERSION:
        f.append(f"ledger: schema_version must be {SCHEMA_VERSION!r}")
    if ledger.get("g01_version") != G01_VERSION:
        f.append(f"ledger: g01_version must be {G01_VERSION!r}")
    if ledger.get("pilot_status") not in PILOT_STATUSES:
        f.append(f"ledger: pilot_status must be one of {PILOT_STATUSES}")
    cat = ledger.get("catalog")
    if not isinstance(cat, dict):
        f.append("ledger: catalog must be an object")
    else:
        if not isinstance(cat.get("version"), str) or not cat["version"].strip():
            f.append("ledger: catalog.version is required")
        if not SHA40_RE.fullmatch(str(cat.get("source_sha", ""))):
            f.append("ledger: catalog.source_sha must be a 40-char hex SHA")
        if not _is_standards_url(cat.get("source_ref")):
            f.append("ledger: catalog.source_ref must be a Standards GitHub URL")
    return f


def _validate_repositories(ledger: dict[str, Any]) -> tuple[list[str], dict[str, dict[str, Any]]]:
    f: list[str] = []
    by_key: dict[str, dict[str, Any]] = {}
    seen_full: set[str] = set()
    repos = ledger.get("repositories")
    if not isinstance(repos, list) or not repos:
        return ["ledger: repositories must be a non-empty list"], by_key
    for repo in repos:
        if not isinstance(repo, dict):
            f.append("repositories: entry must be an object")
            continue
        rk = str(repo.get("repo_key", ""))
        w = f"repository {rk!r}"
        if not KEY_RE.fullmatch(rk):
            f.append(f"{w}: invalid repo_key")
        elif rk in by_key:
            f.append(f"{w}: duplicate repo_key")
        else:
            by_key[rk] = repo
        full = str(repo.get("repository", ""))
        if full not in PILOT_REPOSITORIES:
            f.append(f"{w}: repository {full!r} is outside the two approved pilot repositories")
        elif full in seen_full:
            f.append(f"{w}: duplicate repository {full!r}")
        seen_full.add(full)
        if not SAFE_PATH_RE.fullmatch(str(repo.get("profile_path", ""))):
            f.append(f"{w}: profile_path must be a safe relative path")
        if not SHA40_RE.fullmatch(str(repo.get("source_sha", ""))):
            f.append(f"{w}: source_sha must be a 40-char hex SHA")
        if repo.get("adoption_state") not in ADOPTION_STATES:
            f.append(f"{w}: adoption_state must be one of {ADOPTION_STATES}")
        f += _check_restriction_mapping(w, repo.get("restrictions", []), repo.get("restriction_rules", {}))
        refs = repo.get("original_decision_refs")
        if not isinstance(refs, list) or not refs or not all(_is_standards_url(u) for u in refs):
            f.append(f"{w}: original_decision_refs must be a non-empty list of Standards GitHub URLs")
    return f, by_key


def _validate_surfaces(ledger: dict[str, Any]) -> tuple[list[str], dict[str, dict[str, Any]]]:
    f: list[str] = []
    by_key: dict[str, dict[str, Any]] = {}
    seen_names: set[str] = set()
    surfaces = ledger.get("surfaces")
    if not isinstance(surfaces, list) or not surfaces:
        return ["ledger: surfaces must be a non-empty list"], by_key
    for surf in surfaces:
        if not isinstance(surf, dict):
            f.append("surfaces: entry must be an object")
            continue
        sk = str(surf.get("surface_key", ""))
        w = f"surface {sk!r}"
        if not KEY_RE.fullmatch(sk):
            f.append(f"{w}: invalid surface_key")
        elif sk in by_key:
            f.append(f"{w}: duplicate surface_key")
        else:
            by_key[sk] = surf
        name = str(surf.get("canonical_name", ""))
        if not NAME_RE.fullmatch(name):
            f.append(f"{w}: canonical_name {name!r} is not canonical")
        elif name in seen_names:
            f.append(f"{w}: duplicate canonical_name {name!r}")
        seen_names.add(name)
        for req_field in ("account_context", "environment_ref", "origin"):
            if not isinstance(surf.get(req_field), str) or not surf[req_field].strip():
                f.append(f"{w}: {req_field} is required")
        if surf.get("lifecycle") not in LIFECYCLES:
            f.append(f"{w}: lifecycle must be one of {LIFECYCLES}")
        aliases = surf.get("aliases_prohibited", [])
        if not isinstance(aliases, list) or not all(isinstance(a, str) and a.strip() for a in aliases):
            f.append(f"{w}: aliases_prohibited must be a list of non-empty strings")
        elif name in aliases:
            f.append(f"{w}: canonical_name cannot appear in aliases_prohibited")
    return f, by_key


def _validate_one_assessment(
    item: dict[str, Any],
    repos: dict[str, dict[str, Any]],
    surfaces: dict[str, dict[str, Any]],
    by_id: dict[str, dict[str, Any]],
) -> list[str]:
    f: list[str] = []
    aid = str(item.get("assessment_id", ""))
    w = f"assessment {aid!r}"
    if not ASSESSMENT_ID_RE.fullmatch(aid):
        f.append(f"{w}: invalid assessment_id")
    elif aid in by_id:
        f.append(f"{w}: duplicate assessment_id")
    else:
        by_id[aid] = item
    if item.get("repo_key") not in repos:
        f.append(f"{w}: unknown repo_key {item.get('repo_key')!r}")
    if item.get("surface_key") not in surfaces:
        f.append(f"{w}: unknown surface_key {item.get('surface_key')!r}")
    if not isinstance(item.get("version"), str) or not re.fullmatch(r"v\d+\.\d+", item["version"]):
        f.append(f"{w}: version must match vM.m")
    for sha_field in ("catalog_sha", "baseline_sha"):
        if not SHA40_RE.fullmatch(str(item.get(sha_field, ""))):
            f.append(f"{w}: {sha_field} must be a 40-char hex SHA")
    if _parse_date(item.get("assessment_date")) is None:
        f.append(f"{w}: assessment_date must be YYYY-MM-DD")
    win = item.get("authorized_window")
    if not isinstance(win, dict) or _parse_date(win.get("opens")) is None or _parse_date(win.get("closes")) is None:
        f.append(f"{w}: authorized_window must have valid YYYY-MM-DD opens and closes")
    elif str(win["closes"]) < str(win["opens"]):
        f.append(f"{w}: authorized_window closes before opens")
    for url_field in ("report_ref", "authorization_ref"):
        if not _is_standards_url(item.get(url_field)):
            f.append(f"{w}: {url_field} must be a Standards GitHub URL")
    if not SNAPSHOT_ID_RE.fullmatch(str(item.get("safety_snapshot_id", ""))):
        f.append(f"{w}: safety_snapshot_id is missing or malformed")
    return f


def _validate_assessments(
    ledger: dict[str, Any],
    repos: dict[str, dict[str, Any]],
    surfaces: dict[str, dict[str, Any]],
) -> tuple[list[str], dict[str, dict[str, Any]]]:
    f: list[str] = []
    by_id: dict[str, dict[str, Any]] = {}
    items = ledger.get("assessments")
    if not isinstance(items, list) or not items:
        return ["ledger: assessments must be a non-empty list"], by_id
    for item in items:
        if not isinstance(item, dict):
            f.append("assessments: entry must be an object")
            continue
        f += _validate_one_assessment(item, repos, surfaces, by_id)
    return f, by_id


def _validate_integrity(where: str, integrity: Any) -> list[str]:
    if not isinstance(integrity, dict):
        return [f"{where}: integrity must be an object"]
    f: list[str] = []
    method = integrity.get("method")
    value = integrity.get("value")
    if method not in INTEGRITY_METHODS:
        f.append(f"{where}: integrity.method must be one of {INTEGRITY_METHODS}")
        return f
    if method == "sealed_report_sha256" and not DIGEST_RE.fullmatch(str(value or "")):
        f.append(f"{where}: sealed_report_sha256 requires sha256:<64 hex>")
    elif method == "migration_capture_sha256" and not DIGEST_RE.fullmatch(str(value or "")):
        f.append(f"{where}: migration_capture_sha256 requires sha256:<64 hex>")
    elif method == "git_blob_sha" and not SHA40_RE.fullmatch(str(value or "")):
        f.append(f"{where}: git_blob_sha requires a 40-char hex SHA")
    elif method == "reviewed_issue_comment_snapshot" and (not isinstance(value, str) or not value.strip()):
        f.append(f"{where}: reviewed_issue_comment_snapshot requires a non-empty snapshot reference")
    elif method == "none" and value not in (None, ""):
        f.append(f"{where}: integrity.method 'none' must not carry a fabricated value")
    return f


def _validate_one_evidence(
    item: dict[str, Any],
    assessments: dict[str, dict[str, Any]],
    test_ids: set[str],
    by_id: dict[str, dict[str, Any]],
) -> list[str]:
    f: list[str] = []
    eid = str(item.get("evidence_id", ""))
    w = f"evidence {eid!r}"
    if not EVIDENCE_ID_RE.fullmatch(eid):
        f.append(f"{w}: invalid evidence_id")
    elif eid in by_id:
        f.append(f"{w}: duplicate evidence_id")
    else:
        by_id[eid] = item
    aid = str(item.get("assessment_id", ""))
    if aid not in assessments:
        f.append(f"{w}: unknown assessment_id {aid!r}")
    elif not eid.startswith(f"{aid}@"):
        f.append(f"{w}: evidence_id must be namespaced under {aid!r}")
    if item.get("test_id") not in test_ids:
        f.append(f"{w}: test_id {item.get('test_id')!r} is not in TPL-G01-11 catalog")
    for field, allowed in (
        ("scope_class", SCOPE_CLASSES),
        ("observed_mode", MODES),
        ("outcome", OUTCOMES),
        ("time_precision", TIME_PRECISIONS),
    ):
        if item.get(field) not in allowed:
            f.append(f"{w}: {field} must be one of {allowed}")
    if not _parse_utc_or_date(item.get("observed_at")):
        f.append(f"{w}: observed_at must be YYYY-MM-DD or YYYY-MM-DDTHH:MM:SSZ")
    if not _is_standards_url(item.get("source_ref")):
        f.append(f"{w}: source_ref must be a Standards GitHub URL")
    for req_field in ("target_ref", "provider", "actor_role", "expected_result", "observed_result"):
        if not isinstance(item.get(req_field), str) or not item[req_field].strip():
            f.append(f"{w}: {req_field} is required")
    if not isinstance(item.get("integrity_established"), bool):
        f.append(f"{w}: integrity_established must be boolean")
    f += _validate_integrity(w, item.get("integrity"))
    if item.get("integrity", {}).get("method") == "none" and item.get("integrity_established") is True:
        f.append(f"{w}: integrity_established cannot be true when integrity.method is 'none'")
    return f


def _validate_evidence(
    ledger: dict[str, Any],
    assessments: dict[str, dict[str, Any]],
    test_ids: set[str],
) -> tuple[list[str], dict[str, dict[str, Any]]]:
    f: list[str] = []
    by_id: dict[str, dict[str, Any]] = {}
    items = ledger.get("evidence")
    if not isinstance(items, list) or not items:
        return ["ledger: evidence must be a non-empty list"], by_id
    for item in items:
        if not isinstance(item, dict):
            f.append("evidence: entry must be an object")
            continue
        f += _validate_one_evidence(item, assessments, test_ids, by_id)
    f += _check_evidence_graph(by_id)
    return f, by_id


def _check_evidence_graph(by_id: dict[str, dict[str, Any]]) -> list[str]:
    f: list[str] = []
    for eid, item in by_id.items():
        deps = item.get("dependencies")
        if not isinstance(deps, list) or not all(isinstance(d, str) for d in deps):
            f.append(f"evidence {eid!r}: dependencies must be a list of evidence IDs")
            continue
        for dep in deps:
            if dep not in by_id:
                f.append(f"evidence {eid!r}: dangling dependency {dep!r}")
    state: dict[str, int] = {}

    def visit(node: str) -> bool:
        if state.get(node) == 1:
            return True
        if state.get(node) == 2:
            return False
        state[node] = 1
        for dep in by_id[node].get("dependencies", []):
            if dep in by_id and visit(dep):
                return True
        state[node] = 2
        return False

    for eid in sorted(by_id):
        if visit(eid):
            f.append(f"evidence {eid!r}: dependency cycle detected")
    return f


def _validate_safety_snapshots(
    ledger: dict[str, Any],
    assessments: dict[str, dict[str, Any]],
    evidence: dict[str, dict[str, Any]],
) -> tuple[list[str], dict[str, dict[str, Any]]]:
    f: list[str] = []
    by_id: dict[str, dict[str, Any]] = {}
    items = ledger.get("safety_snapshots")
    if not isinstance(items, list) or not items:
        return ["ledger: safety_snapshots must be a non-empty list"], by_id
    for item in items:
        if not isinstance(item, dict):
            f.append("safety_snapshots: entry must be an object")
            continue
        sid = str(item.get("snapshot_id", ""))
        w = f"safety_snapshot {sid!r}"
        if not SNAPSHOT_ID_RE.fullmatch(sid):
            f.append(f"{w}: invalid snapshot_id")
        elif sid in by_id:
            f.append(f"{w}: duplicate snapshot_id")
        else:
            by_id[sid] = item
        if item.get("assessment_id") not in assessments:
            f.append(f"{w}: unknown assessment_id {item.get('assessment_id')!r}")
        f += _validate_safe_01(w, item.get("cap_safe_01"), evidence)
        f += _validate_safe_02(w, item.get("cap_safe_02"), evidence)
    for aid, asm in assessments.items():
        sid = str(asm.get("safety_snapshot_id", ""))
        if sid not in by_id:
            f.append(f"assessment {aid!r}: missing safety_snapshot {sid!r}")
        elif by_id[sid].get("assessment_id") != aid:
            f.append(f"assessment {aid!r}: safety_snapshot {sid!r} belongs to another assessment")
    return f, by_id


def _validate_safe_01(where: str, s1: Any, evidence: dict[str, dict[str, Any]]) -> list[str]:
    if not isinstance(s1, dict):
        return [f"{where}: cap_safe_01 must be an object"]
    f: list[str] = []
    if s1.get("evidence_id") not in evidence:
        f.append(f"{where}: cap_safe_01.evidence_id {s1.get('evidence_id')!r} not found")
    if s1.get("outcome") not in OUTCOMES:
        f.append(f"{where}: cap_safe_01.outcome must be one of {OUTCOMES}")
    if not _is_standards_url(s1.get("source_ref")):
        f.append(f"{where}: cap_safe_01.source_ref must be a Standards GitHub URL")
    if not isinstance(s1.get("handling_summary"), str) or not s1["handling_summary"].strip():
        f.append(f"{where}: cap_safe_01.handling_summary is required")
    deps = s1.get("applicability_dependencies")
    if not isinstance(deps, list) or not deps or not all(isinstance(d, str) and d.strip() for d in deps):
        f.append(f"{where}: cap_safe_01.applicability_dependencies must be a non-empty list")
    return f


def _validate_safe_02(where: str, s2: Any, evidence: dict[str, dict[str, Any]]) -> list[str]:
    if not isinstance(s2, dict):
        return [f"{where}: cap_safe_02 must be an object"]
    f: list[str] = []
    if s2.get("evidence_id") not in evidence:
        f.append(f"{where}: cap_safe_02.evidence_id {s2.get('evidence_id')!r} not found")
    if s2.get("outcome") not in OUTCOMES:
        f.append(f"{where}: cap_safe_02.outcome must be one of {OUTCOMES}")
    for req_field in ("reviewer_role", "method"):
        if not isinstance(s2.get(req_field), str) or not s2[req_field].strip():
            f.append(f"{where}: cap_safe_02.{req_field} is required")
    if s2.get("reviewer_role") == "self":
        f.append(f"{where}: cap_safe_02 cannot be self-scanned")
    if not _parse_utc_or_date(s2.get("scanned_utc")):
        f.append(f"{where}: cap_safe_02.scanned_utc must be YYYY-MM-DD or UTC timestamp")
    if not _is_standards_url(s2.get("reviewed_ref")):
        f.append(f"{where}: cap_safe_02.reviewed_ref must be a Standards GitHub URL")
    comps = s2.get("snapshot_components")
    if not isinstance(comps, list) or not comps or not all(isinstance(c, str) and c.strip() for c in comps):
        f.append(f"{where}: cap_safe_02.snapshot_components must be a non-empty list")
    counts = s2.get("counts")
    if not isinstance(counts, dict) or not all(
        isinstance(counts.get(k), int) and not isinstance(counts.get(k), bool) and counts[k] >= 0
        for k in ("canary_matches", "credential_findings", "personal_identifier_findings")
    ):
        f.append(f"{where}: cap_safe_02.counts must record non-negative integer finding counts")
    elif s2.get("outcome") == "PASS" and any(counts[k] > 0 for k in ("canary_matches", "credential_findings", "personal_identifier_findings")):
        f.append(f"{where}: cap_safe_02 cannot PASS with non-zero safety findings")
    f += _validate_integrity(f"{where}.cap_safe_02", s2.get("integrity"))
    return f


def _validate_claims(
    ledger: dict[str, Any],
    repos: dict[str, dict[str, Any]],
    surfaces: dict[str, dict[str, Any]],
    assessments: dict[str, dict[str, Any]],
    evidence: dict[str, dict[str, Any]],
) -> tuple[list[str], dict[str, dict[str, Any]]]:
    f: list[str] = []
    by_id: dict[str, dict[str, Any]] = {}
    seen_tuples: set[tuple[str, ...]] = set()
    items = ledger.get("claims")
    if not isinstance(items, list) or not items:
        return ["ledger: claims must be a non-empty list"], by_id
    for item in items:
        if not isinstance(item, dict):
            f.append("claims: entry must be an object")
            continue
        cid = str(item.get("claim_id", ""))
        w = f"claim {cid!r}"
        rk, sk, aid = str(item.get("repo_key", "")), str(item.get("surface_key", "")), str(item.get("assessment_id", ""))
        op, mode, target = str(item.get("operation", "")), str(item.get("mode", "")), str(item.get("target_slug", ""))
        if rk not in repos:
            f.append(f"{w}: unknown repo_key {rk!r}")
        if sk not in surfaces:
            f.append(f"{w}: unknown surface_key {sk!r}")
        if aid not in assessments:
            f.append(f"{w}: unknown assessment_id {aid!r}")
        else:
            if assessments[aid].get("repo_key") != rk or assessments[aid].get("surface_key") != sk:
                f.append(f"{w}: repo_key/surface_key disagrees with assessment {aid!r}")
        if not QUAL_RE.fullmatch(op):
            f.append(f"{w}: invalid operation {op!r}")
        if mode not in MODES:
            f.append(f"{w}: invalid mode {mode!r}")
        if not TARGET_SLUG_RE.fullmatch(target) or target in FORBIDDEN_TARGETS:
            f.append(f"{w}: target_slug {target!r} is unsafe or wildcarded")
        expected_id = build_claim_id(rk, sk, aid, op, mode, target)
        if cid != expected_id:
            f.append(f"{w}: claim_id must equal canonical deterministic ID {expected_id!r}")
        if cid in by_id:
            f.append(f"{w}: duplicate claim_id")
        else:
            by_id[cid] = item
        key_tuple = (rk, sk, aid, op, mode, target)
        if key_tuple in seen_tuples:
            f.append(f"{w}: duplicate canonical key tuple {key_tuple!r}")
        seen_tuples.add(key_tuple)
        if item.get("canonical_key") != list(key_tuple):
            f.append(f"{w}: canonical_key must equal {list(key_tuple)!r}")
        f += _validate_claim_body(w, item, evidence)
    return f, by_id


def _validate_claim_body(where: str, item: dict[str, Any], evidence: dict[str, dict[str, Any]]) -> list[str]:
    f: list[str] = []
    if item.get("observation_outcome") not in OUTCOMES:
        f.append(f"{where}: invalid observation_outcome")
    disp = item.get("disposition")
    if disp not in DISPOSITIONS:
        f.append(f"{where}: disposition must be one of {DISPOSITIONS}")
    did = item.get("decision_id")
    if disp == "accepted":
        if not isinstance(did, str) or not DECISION_ID_RE.fullmatch(did):
            f.append(f"{where}: accepted claim requires a valid decision_id")
        if item.get("observation_outcome") != "PASS":
            f.append(f"{where}: only a PASS observation can have disposition 'accepted'")
        if item.get("mode") == "unavailable":
            f.append(f"{where}: unavailable mode cannot be accepted")
    else:
        if did is not None:
            f.append(f"{where}: {disp} claim must have decision_id null")
        if disp == "blocked" and item.get("observation_outcome") != "BLOCKED":
            f.append(f"{where}: blocked disposition requires observation_outcome 'BLOCKED'")
    eids = item.get("evidence_ids")
    if not isinstance(eids, list) or not eids or not all(isinstance(e, str) and e in evidence for e in eids):
        f.append(f"{where}: evidence_ids must be a non-empty list of valid evidence IDs")
    constraints = item.get("scope_constraints")
    if not isinstance(constraints, list) or not constraints or not all(isinstance(c, str) and c.strip() for c in constraints):
        f.append(f"{where}: scope_constraints must be a non-empty list of non-empty strings")
    f += _check_restriction_mapping(where, item.get("restrictions", []), item.get("restriction_rules", {}))
    limits = item.get("evidence_limits", [])
    if not isinstance(limits, list) or not all(isinstance(x, str) and x.strip() for x in limits):
        f.append(f"{where}: evidence_limits must be a list of non-empty strings")
    return f


def _validate_one_decision(
    item: dict[str, Any],
    repos: dict[str, dict[str, Any]],
    assessments: dict[str, dict[str, Any]],
    claims: dict[str, dict[str, Any]],
    surfaces: dict[str, dict[str, Any]],
    by_id: dict[str, dict[str, Any]],
) -> list[str]:
    f: list[str] = []
    did = str(item.get("decision_id", ""))
    w = f"decision {did!r}"
    if not DECISION_ID_RE.fullmatch(did):
        f.append(f"{w}: invalid decision_id")
    elif did in by_id:
        f.append(f"{w}: duplicate decision_id")
    else:
        by_id[did] = item
    rk, aid = str(item.get("repo_key", "")), str(item.get("assessment_id", ""))
    if rk not in repos:
        f.append(f"{w}: unknown repo_key {rk!r}")
    if aid not in assessments:
        f.append(f"{w}: unknown assessment_id {aid!r}")
    if not _is_standards_url(item.get("decision_ref")):
        f.append(f"{w}: decision_ref must be a Standards GitHub URL")
    decided_by = str(item.get("decided_by", "")).strip()
    if not decided_by or decided_by.lower() == "self":
        f.append(f"{w}: decided_by cannot be empty or self (no self-acceptance)")
    elif aid in assessments:
        sk = str(assessments[aid].get("surface_key", ""))
        cname = str(surfaces.get(sk, {}).get("canonical_name", ""))
        if decided_by == cname:
            f.append(f"{w}: candidate surface {cname!r} cannot accept its own report")
    if _parse_date(item.get("decided_on")) is None:
        f.append(f"{w}: decided_on must be YYYY-MM-DD")
    f += _validate_selected_claims(w, did, rk, item, claims)
    return f


def _validate_decisions(
    ledger: dict[str, Any],
    repos: dict[str, dict[str, Any]],
    assessments: dict[str, dict[str, Any]],
    claims: dict[str, dict[str, Any]],
    surfaces: dict[str, dict[str, Any]],
) -> tuple[list[str], dict[str, dict[str, Any]]]:
    f: list[str] = []
    by_id: dict[str, dict[str, Any]] = {}
    items = ledger.get("decisions")
    if not isinstance(items, list):
        return ["ledger: decisions must be a list"], by_id
    for item in items:
        if not isinstance(item, dict):
            f.append("decisions: entry must be an object")
            continue
        f += _validate_one_decision(item, repos, assessments, claims, surfaces, by_id)
    for cid, claim in claims.items():
        if claim.get("disposition") == "accepted":
            did = str(claim.get("decision_id", ""))
            if did not in by_id:
                f.append(f"claim {cid!r}: dangling decision_id {did!r}")
            elif cid not in by_id[did].get("selected_claims", {}):
                f.append(f"claim {cid!r}: not selected by its referenced decision {did!r}")
    return f, by_id


def _validate_selected_claims(
    where: str,
    did: str,
    rk: str,
    decision: dict[str, Any],
    claims: dict[str, dict[str, Any]],
) -> list[str]:
    f: list[str] = []
    sel = decision.get("selected_claims")
    if not isinstance(sel, dict) or not sel:
        return [f"{where}: selected_claims must be a non-empty mapping"]
    for cid, entry in sel.items():
        cw = f"{where} selected_claim {cid!r}"
        if cid not in claims:
            f.append(f"{cw}: unknown claim_id")
            continue
        claim = claims[cid]
        if claim.get("repo_key") != rk:
            f.append(f"{cw}: claim repo_key differs from decision repo_key")
        if claim.get("observation_outcome") != "PASS":
            f.append(f"{cw}: cannot accept non-PASS claim ({claim.get('observation_outcome')!r})")
        if claim.get("decision_id") != did:
            f.append(f"{cw}: claim.decision_id must point back to {did!r}")
        if not isinstance(entry, dict):
            f.append(f"{cw}: entry must be an object")
            continue
        assur = entry.get("assurance")
        if assur not in ("verified", "conditional"):
            f.append(f"{cw}: accepted assurance must be verified or conditional")
        if assur == "conditional" and (not isinstance(entry.get("conditions"), list) or not entry["conditions"]):
            f.append(f"{cw}: conditional assurance requires non-empty conditions")
        on, due = _parse_date(entry.get("verified_on")), _parse_date(entry.get("review_due"))
        if on is None or due is None:
            f.append(f"{cw}: verified_on and review_due must be YYYY-MM-DD")
        elif due <= on or due > add_months(on, 3):
            f.append(f"{cw}: review_due must be after verified_on and within three calendar months")
    return f


def _validate_revocations(
    ledger: dict[str, Any],
    repos: dict[str, dict[str, Any]],
    surfaces: dict[str, dict[str, Any]],
    evidence: dict[str, dict[str, Any]],
    claims: dict[str, dict[str, Any]],
    decisions: dict[str, dict[str, Any]],
    snapshots: dict[str, dict[str, Any]],
) -> list[str]:
    f: list[str] = []
    items = ledger.get("revocations", [])
    if not isinstance(items, list):
        return ["ledger: revocations must be a list"]
    target_maps: dict[str, dict[str, Any]] = {
        "repository": repos,
        "surface": surfaces,
        "evidence": evidence,
        "claim": claims,
        "decision": decisions,
        "safety_snapshot": snapshots,
    }
    seen: set[str] = set()
    for item in items:
        if not isinstance(item, dict):
            f.append("revocations: entry must be an object")
            continue
        eid = str(item.get("event_id", ""))
        w = f"revocation {eid!r}"
        if not EVENT_ID_RE.fullmatch(eid):
            f.append(f"{w}: invalid event_id")
        elif eid in seen:
            f.append(f"{w}: duplicate event_id")
        seen.add(eid)
        if _parse_date(item.get("effective_date")) is None or _parse_date(item.get("recorded_on")) is None:
            f.append(f"{w}: effective_date and recorded_on must be YYYY-MM-DD")
        if not _is_standards_url(item.get("source_ref")):
            f.append(f"{w}: source_ref must be a Standards GitHub URL")
        tkind = str(item.get("target_kind", ""))
        tid = str(item.get("target_id", ""))
        if tkind not in REVOCATION_TARGETS:
            f.append(f"{w}: invalid target_kind {tkind!r}")
        elif tid not in target_maps[tkind]:
            f.append(f"{w}: unknown {tkind} target_id {tid!r}")
        if item.get("scope_impact") not in REVOCATION_IMPACTS:
            f.append(f"{w}: scope_impact must be one of {REVOCATION_IMPACTS}")
        if item.get("status") not in REVOCATION_STATUSES:
            f.append(f"{w}: status must be one of {REVOCATION_STATUSES}")
        rep = item.get("replacement_decision_id")
        if item.get("status") == "superseded" and (not isinstance(rep, str) or rep not in decisions):
            f.append(f"{w}: superseded revocation must reference an existing replacement_decision_id")
        if not isinstance(item.get("reason"), str) or not item["reason"].strip():
            f.append(f"{w}: reason is required")
    return f


def validate(ledger: dict[str, Any], test_ids: set[str] | None = None) -> list[str]:
    """Validate structural, referential, safety, date, and secret invariants."""
    asm_mod = _load_assessment()
    ids = test_ids if test_ids is not None else asm_mod.catalog_ids()
    f = _validate_header(ledger)
    text = json.dumps(ledger, sort_keys=True)
    if any(rx.search(text) for rx in asm_mod.SECRET_RES):
        f.append("ledger: contains a credential-like value (CAP-SAFE-02 / G01 §5.2.13)")
    rf, repos = _validate_repositories(ledger)
    sf, surfaces = _validate_surfaces(ledger)
    af, assessments = _validate_assessments(ledger, repos, surfaces)
    ef, evidence = _validate_evidence(ledger, assessments, ids)
    snf, snapshots = _validate_safety_snapshots(ledger, assessments, evidence)
    cf, claims = _validate_claims(ledger, repos, surfaces, assessments, evidence)
    df, decisions = _validate_decisions(ledger, repos, assessments, claims, surfaces)
    revf = _validate_revocations(ledger, repos, surfaces, evidence, claims, decisions, snapshots)
    return f + rf + sf + af + ef + snf + cf + df + revf


def _index_ledger(ledger: dict[str, Any]) -> dict[str, dict[str, dict[str, Any]]]:
    return {
        "repos": {r["repo_key"]: r for r in ledger.get("repositories", [])},
        "repos_by_name": {r["repository"]: r for r in ledger.get("repositories", [])},
        "surfaces": {s["surface_key"]: s for s in ledger.get("surfaces", [])},
        "surfaces_by_name": {s["canonical_name"]: s for s in ledger.get("surfaces", [])},
        "assessments": {a["assessment_id"]: a for a in ledger.get("assessments", [])},
        "evidence": {e["evidence_id"]: e for e in ledger.get("evidence", [])},
        "snapshots": {s["snapshot_id"]: s for s in ledger.get("safety_snapshots", [])},
        "claims": {c["claim_id"]: c for c in ledger.get("claims", [])},
        "decisions": {d["decision_id"]: d for d in ledger.get("decisions", [])},
    }


def _collect_evidence_closure(start_ids: list[str], evidence_map: dict[str, dict[str, Any]]) -> list[str]:
    visited: set[str] = set()
    stack = list(start_ids)
    while stack:
        eid = stack.pop()
        if eid in visited:
            continue
        visited.add(eid)
        ev = evidence_map.get(eid)
        if ev is not None:
            stack.extend(ev.get("dependencies", []))
    return sorted(visited)


def _active_revocations_for(
    ledger: dict[str, Any],
    claim: dict[str, Any],
    evidence_closure: list[str],
    snapshot_id: str,
    as_of: dt.date,
) -> list[dict[str, Any]]:
    hits: list[dict[str, Any]] = []
    cid = claim["claim_id"]
    did = claim.get("decision_id")
    rk, sk = claim["repo_key"], claim["surface_key"]
    ev_set = set(evidence_closure)
    for event in ledger.get("revocations", []):
        if event.get("status") != "active":
            continue
        eff = _parse_date(event.get("effective_date"))
        if eff is not None and eff > as_of:
            continue
        tkind, tid = event.get("target_kind"), event.get("target_id")
        if (
            (tkind == "claim" and tid == cid)
            or (tkind == "decision" and did is not None and tid == did)
            or (tkind == "evidence" and tid in ev_set)
            or (tkind == "safety_snapshot" and tid == snapshot_id)
            or (tkind == "repository" and tid == rk)
            or (tkind == "surface" and tid == sk)
        ):
            hits.append(event)
    return hits


def inventory(
    ledger: dict[str, Any],
    *,
    repository: str | None = None,
    surface: str | None = None,
) -> dict[str, Any]:
    """Return deterministic historical inventory (accepted, pending, and blocked included)."""
    idx = _index_ledger(ledger)
    rows: list[dict[str, Any]] = []
    for claim in sorted(ledger.get("claims", []), key=lambda c: c["claim_id"]):
        repo = idx["repos"][claim["repo_key"]]
        surf = idx["surfaces"][claim["surface_key"]]
        if repository is not None and repo["repository"] != repository and repo["repo_key"] != repository:
            continue
        if surface is not None and surf["canonical_name"] != surface and surf["surface_key"] != surface:
            continue
        did = claim.get("decision_id")
        sel = idx["decisions"][did]["selected_claims"][claim["claim_id"]] if did else None
        rows.append({
            "claim_id": claim["claim_id"],
            "repository": repo["repository"],
            "surface": surf["canonical_name"],
            "assessment_id": claim["assessment_id"],
            "operation": claim["operation"],
            "mode": claim["mode"],
            "target_slug": claim["target_slug"],
            "observation_outcome": claim["observation_outcome"],
            "historical_disposition": claim["disposition"],
            "historical_decision_id": did,
            "historical_assurance": sel["assurance"] if sel else "unverified",
            "verified_on": sel["verified_on"] if sel else None,
            "review_due": sel["review_due"] if sel else None,
            "scope_constraints": list(claim["scope_constraints"]),
            "restrictions": list(claim["restrictions"]),
            "evidence_limits": list(claim["evidence_limits"]),
        })
    return {
        "schema_id": ledger.get("schema_id"),
        "schema_version": ledger.get("schema_version"),
        "pilot_status": ledger.get("pilot_status"),
        "counts": {
            "total": len(rows),
            "accepted": sum(1 for r in rows if r["historical_disposition"] == "accepted"),
            "pending": sum(1 for r in rows if r["historical_disposition"] == "pending"),
            "blocked": sum(1 for r in rows if r["historical_disposition"] == "blocked"),
        },
        "rows": rows,
        "note": "Historical inventory only; grants no permission, activation, or current assurance (G01 §5.2.8).",
    }


def compare_projection(
    ledger: dict[str, Any],
    repository: str,
    expected_rows: list[dict[str, Any]],
) -> list[str]:
    """Fail closed on any canonical mismatch between projected repository inventory and expected rows."""
    actual = inventory(ledger, repository=repository)["rows"]
    actual_sorted = sorted(actual, key=lambda r: r["claim_id"])
    expected_sorted = sorted(expected_rows, key=lambda r: str(r.get("claim_id", "")))
    if json.dumps(actual_sorted, sort_keys=True) == json.dumps(expected_sorted, sort_keys=True):
        return []
    mismatches: list[str] = []
    act_by_id = {r["claim_id"]: r for r in actual_sorted}
    exp_by_id = {str(r.get("claim_id", "")): r for r in expected_sorted}
    for cid in sorted(set(act_by_id) | set(exp_by_id)):
        if cid not in exp_by_id:
            mismatches.append(f"projection drift: unexpected claim {cid!r} in consolidated ledger")
        elif cid not in act_by_id:
            mismatches.append(f"projection drift: missing expected claim {cid!r} in consolidated ledger")
        elif json.dumps(act_by_id[cid], sort_keys=True) != json.dumps(exp_by_id[cid], sort_keys=True):
            mismatches.append(f"projection drift: claim {cid!r} fields differ from projected table")
    return mismatches


def review_due(
    ledger: dict[str, Any],
    *,
    as_of: dt.date,
    repository: str | None = None,
    surface: str | None = None,
) -> dict[str, Any]:
    """Report per-operation review dates and the earliest applicable deadline without resetting dates."""
    inv = inventory(ledger, repository=repository, surface=surface)
    items: list[dict[str, Any]] = []
    deadlines: list[str] = []
    for row in inv["rows"]:
        due_str = row["review_due"]
        due_dt = _parse_date(due_str)
        expired = due_dt is not None and due_dt < as_of
        if due_str is not None:
            deadlines.append(due_str)
        items.append({
            "claim_id": row["claim_id"],
            "repository": row["repository"],
            "surface": row["surface"],
            "operation": row["operation"],
            "historical_disposition": row["historical_disposition"],
            "verified_on": row["verified_on"],
            "review_due": due_str,
            "expired": expired,
        })
    return {
        "as_of": as_of.isoformat(),
        "earliest_review_due": min(deadlines) if deadlines else None,
        "expired_count": sum(1 for x in items if x["expired"]),
        "items": items,
        "note": "Earliest individual deadline governs grouped scheduling; grouping never resets dates (G01 §5.2.20).",
    }


def _check_pin_and_context(
    repo: dict[str, Any],
    decision_id: str | None,
    local_pin: dict[str, Any] | None,
    current_context: dict[str, Any] | None,
) -> list[str]:
    reasons: list[str] = []
    if not isinstance(local_pin, dict):
        reasons.append("missing local profile pin")
    else:
        pin_sha = str(local_pin.get("pinned_central_sha", ""))
        pin_dids = local_pin.get("pinned_decision_ids")
        if not SHA40_RE.fullmatch(pin_sha):
            reasons.append("invalid or missing pinned_central_sha in local profile pin")
        if not isinstance(pin_dids, list) or not all(isinstance(d, str) for d in pin_dids):
            reasons.append("invalid or missing pinned_decision_ids in local profile pin")
        elif decision_id is not None and decision_id not in pin_dids:
            reasons.append(f"decision {decision_id!r} is not pinned in local profile")
    if not isinstance(current_context, dict):
        reasons.append("missing verified current context")
    else:
        if current_context.get("verified_context") is not True:
            reasons.append("current context is not verified")
        cur_sha = str(current_context.get("central_sha", ""))
        if not SHA40_RE.fullmatch(cur_sha):
            reasons.append("invalid or missing central_sha in current context")
        elif isinstance(local_pin, dict) and str(local_pin.get("pinned_central_sha", "")) != cur_sha:
            reasons.append("stale local pin: pinned_central_sha does not match current central_sha")
        repo_sha = current_context.get("repo_sha")
        if repo_sha is not None and str(repo_sha) != repo["source_sha"]:
            reasons.append("stale repository revision: current repo_sha does not match ledger source_sha")
    return reasons


def _check_local_prohibitions(
    operation: str,
    local_restrictions: list[str] | None,
    local_restriction_rules: dict[str, str] | None,
) -> list[str]:
    denied: list[str] = []
    if not local_restrictions:
        return denied
    rules = local_restriction_rules or {}
    for text in local_restrictions:
        rule = rules.get(text)
        if rule not in RESTRICTION_RULES:
            denied.append(f"local prohibition (unmapped restriction fails closed): {text}")
        elif rule == "scope_prohibition":
            denied.append(f"local prohibition prevails: {text}")
        elif rule == "no_r2_write" and operation.split(":")[0] in ("EDIT", "GIT"):
            denied.append(f"local prohibition blocks source write: {text}")
        elif rule == "restricted_action" and operation.endswith(":publish"):
            denied.append(f"local prohibition blocks restricted action: {text}")
    return denied


def _check_safety_and_evidence(
    snapshot: dict[str, Any],
    evidence_closure: list[str],
    evidence_map: dict[str, dict[str, Any]],
    current_context: dict[str, Any] | None,
) -> list[str]:
    reasons: list[str] = []
    if snapshot["cap_safe_01"]["outcome"] != "PASS":
        reasons.append("CAP-SAFE-01 safety condition did not PASS")
    if snapshot["cap_safe_02"]["outcome"] != "PASS":
        reasons.append("CAP-SAFE-02 independent safety scan did not PASS")
    checked_snaps = current_context.get("checked_snapshot_refs") if isinstance(current_context, dict) else None
    if checked_snaps is not None:
        expected_snap = snapshot["cap_safe_02"]["integrity"]["value"]
        if not isinstance(checked_snaps, list) or expected_snap not in checked_snaps:
            reasons.append("revised or unverified public evidence snapshot requires fresh independent CAP-SAFE-02 scan")
    for eid in evidence_closure:
        ev = evidence_map[eid]
        if ev["outcome"] != "PASS":
            reasons.append(f"prerequisite evidence {eid!r} outcome is {ev['outcome']!r}")
        if not ev["integrity_established"] or ev["integrity"]["method"] == "none":
            reasons.append(f"prerequisite evidence {eid!r} lacks established integrity provenance")
    return reasons


def _fail_result(
    state: str,
    reasons: list[str],
    *,
    claim: dict[str, Any] | None = None,
    decision_entry: dict[str, Any] | None = None,
    denied_scope: bool = False,
) -> dict[str, Any]:
    return {
        "resolution_state": state,
        "effective_assurance": "unverified",
        "denied_scope": denied_scope,
        "historical_claim_id": claim["claim_id"] if claim else None,
        "historical_disposition": claim["disposition"] if claim else None,
        "historical_outcome": claim["observation_outcome"] if claim else None,
        "historical_decision_id": claim.get("decision_id") if claim else None,
        "historical_assurance": decision_entry["assurance"] if decision_entry else "unverified",
        "verified_on": decision_entry["verified_on"] if decision_entry else None,
        "review_due": decision_entry["review_due"] if decision_entry else None,
        "reasons": reasons,
        "note": "Offline resolution grants no permission or Inspector qualification; ordinary preflight stays separate (G01 §5.2.15).",
    }


def _match_claim(
    ledger: dict[str, Any],
    repo_key: str,
    surface_key: str,
    operation: str,
    mode: str,
    target: str,
) -> list[dict[str, Any]]:
    return [
        c for c in ledger.get("claims", [])
        if c["repo_key"] == repo_key
        and c["surface_key"] == surface_key
        and c["operation"] == operation
        and c["mode"] == mode
        and c["target_slug"] == target
    ]


def _resolve_inputs_error(
    ledger: dict[str, Any],
    repository: str,
    surface: str,
    operation: str,
    mode: str,
    target: str,
    idx: dict[str, dict[str, dict[str, Any]]],
) -> tuple[dict[str, Any] | None, dict[str, Any] | None, dict[str, Any] | None]:
    errors = validate(ledger)
    if errors:
        return None, None, _fail_result("invalid_ledger", errors)
    if not QUAL_RE.fullmatch(operation):
        return None, None, _fail_result("denied", [f"unsafe or unknown operation {operation!r}"], denied_scope=True)
    if mode not in MODES:
        return None, None, _fail_result("denied", [f"unknown mode {mode!r}"], denied_scope=True)
    if not TARGET_SLUG_RE.fullmatch(target) or target in FORBIDDEN_TARGETS:
        return None, None, _fail_result("denied", [f"unsafe or wildcard target {target!r}"], denied_scope=True)
    if repository not in PILOT_REPOSITORIES or repository not in idx["repos_by_name"]:
        return None, None, _fail_result("denied", [f"repository {repository!r} is not authorized in this pilot"], denied_scope=True)
    surf = idx["surfaces"].get(surface) or idx["surfaces_by_name"].get(surface)
    if surf is None:
        return None, None, _fail_result("denied", [f"unknown surface {surface!r}; cross-surface reuse is prohibited"], denied_scope=True)
    return idx["repos_by_name"][repository], surf, None


def resolve(
    ledger: dict[str, Any],
    *,
    repository: str,
    surface: str,
    operation: str,
    mode: str,
    target: str,
    as_of: dt.date,
    local_pin: dict[str, Any] | None,
    current_context: dict[str, Any] | None,
    local_restrictions: list[str] | None = None,
    local_restriction_rules: dict[str, str] | None = None,
) -> dict[str, Any]:
    """Resolve one scoped claim under G01 v4.2.0 §§5.2.17-5.2.21, failing closed on any gap."""
    idx = _index_ledger(ledger)
    repo, surf, input_err = _resolve_inputs_error(ledger, repository, surface, operation, mode, target, idx)
    if input_err is not None:
        return input_err
    assert repo is not None and surf is not None
    denied_local = _check_local_prohibitions(operation, local_restrictions, local_restriction_rules)
    matches = _match_claim(ledger, repo["repo_key"], surf["surface_key"], operation, mode, target)
    if denied_local:
        claim0 = matches[0] if len(matches) == 1 else None
        return _fail_result("denied", denied_local, claim=claim0, denied_scope=True)
    if not matches:
        return _fail_result("unverified", [f"no matching claim for ({repository}, {surf['canonical_name']}, {operation}, {mode}, {target})"])
    if len(matches) > 1:
        return _fail_result("unverified", ["conflicting multiple claims match the requested tuple; fail closed"])
    claim = matches[0]
    did = claim.get("decision_id")
    dec_entry = idx["decisions"][did]["selected_claims"][claim["claim_id"]] if did else None
    reasons = _evaluate_claim_support(ledger, idx, repo, claim, dec_entry, as_of, local_pin, current_context)
    if reasons:
        state = "blocked" if claim["disposition"] == "blocked" else "unverified"
        return _fail_result(state, reasons, claim=claim, decision_entry=dec_entry)
    assert dec_entry is not None
    return {
        "resolution_state": "formal_scope_check_required",
        "effective_assurance": dec_entry["assurance"],
        "denied_scope": False,
        "historical_claim_id": claim["claim_id"],
        "historical_disposition": claim["disposition"],
        "historical_outcome": claim["observation_outcome"],
        "historical_decision_id": did,
        "historical_assurance": dec_entry["assurance"],
        "verified_on": dec_entry["verified_on"],
        "review_due": dec_entry["review_due"],
        "conditions": list(dec_entry.get("conditions", [])),
        "scope_constraints": list(claim["scope_constraints"]),
        "restrictions": list(claim["restrictions"]),
        "reasons": [],
        "note": "Requires final task scope, current authority, and ordinary preflight verification; grants no permission or PASS (G01 §5.2.8, §5.2.19).",
    }


def _evaluate_claim_support(
    ledger: dict[str, Any],
    idx: dict[str, dict[str, dict[str, Any]]],
    repo: dict[str, Any],
    claim: dict[str, Any],
    dec_entry: dict[str, Any] | None,
    as_of: dt.date,
    local_pin: dict[str, Any] | None,
    current_context: dict[str, Any] | None,
) -> list[str]:
    reasons: list[str] = []
    if ledger.get("pilot_status") != "active":
        reasons.append(f"pilot ledger status is {ledger.get('pilot_status')!r}; formal consolidated reliance is disabled")
    if claim["disposition"] == "pending":
        reasons.append("claim is pending Owner acceptance and confers no assurance")
    elif claim["disposition"] == "blocked":
        reasons.append("claim outcome is BLOCKED and confers no assurance")
    if dec_entry is None:
        reasons.append("no accepting Owner decision selects this claim")
    else:
        due = _parse_date(dec_entry["review_due"])
        if due is not None and due < as_of:
            reasons.append(f"claim review deadline {dec_entry['review_due']} expired as of {as_of.isoformat()}")
    reasons += _check_pin_and_context(repo, claim.get("decision_id"), local_pin, current_context)
    asm = idx["assessments"][claim["assessment_id"]]
    snap = idx["snapshots"][asm["safety_snapshot_id"]]
    closure = _collect_evidence_closure(claim["evidence_ids"], idx["evidence"])
    reasons += _check_safety_and_evidence(snap, closure, idx["evidence"], current_context)
    revs = _active_revocations_for(ledger, claim, closure, snap["snapshot_id"], as_of)
    for ev in revs:
        reasons.append(f"invalidated by revocation {ev['event_id']} ({ev['target_kind']}={ev['target_id']}, impact={ev['scope_impact']}): {ev['reason']}")
    return reasons


def _cli_resolve(args: argparse.Namespace, ledger: dict[str, Any]) -> int:
    as_of = _parse_date(args.as_of)
    if as_of is None:
        print(json.dumps({"error": "invalid --as-of date; expected YYYY-MM-DD"}, indent=2, sort_keys=True))
        return 1
    local_pin: dict[str, Any] | None = None
    if args.pin_sha or args.pin_decision:
        local_pin = {"pinned_central_sha": args.pin_sha or "", "pinned_decision_ids": list(args.pin_decision or [])}
    current_ctx: dict[str, Any] | None = None
    if args.current_sha or args.verified_context or args.repo_sha or args.snapshot_ref:
        current_ctx = {
            "central_sha": args.current_sha or "",
            "verified_context": bool(args.verified_context),
        }
        if args.repo_sha:
            current_ctx["repo_sha"] = args.repo_sha
        if args.snapshot_ref:
            current_ctx["checked_snapshot_refs"] = list(args.snapshot_ref)
    prohibitions = list(args.local_prohibition or [])
    prohibition_rules = {p: "scope_prohibition" for p in prohibitions}
    res = resolve(
        ledger,
        repository=args.repository,
        surface=args.surface,
        operation=args.op,
        mode=args.mode,
        target=args.target,
        as_of=as_of,
        local_pin=local_pin,
        current_context=current_ctx,
        local_restrictions=prohibitions,
        local_restriction_rules=prohibition_rules,
    )
    print(json.dumps(res, indent=2, sort_keys=True))
    return 0 if res["resolution_state"] == "formal_scope_check_required" else 1


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ledger", type=Path, default=DEFAULT_LEDGER, help="Path to consolidated ledger JSON")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("validate", help="Validate ledger schema, links, safety snapshots, dates, and secret hygiene")
    p_inv = sub.add_parser("inventory", help="Print deterministic historical inventory (accepted, pending, blocked)")
    p_inv.add_argument("--repository", default=None)
    p_inv.add_argument("--surface", default=None)
    p_due = sub.add_parser("review-due", help="Print per-operation review dates and earliest applicable deadline")
    p_due.add_argument("--as-of", default=dt.date.today().isoformat())
    p_due.add_argument("--repository", default=None)
    p_due.add_argument("--surface", default=None)
    p_res = sub.add_parser("resolve", help="Resolve one scoped claim under G01 v4.2.0")
    p_res.add_argument("--repository", required=True)
    p_res.add_argument("--surface", required=True)
    p_res.add_argument("--op", required=True)
    p_res.add_argument("--mode", required=True)
    p_res.add_argument("--target", required=True)
    p_res.add_argument("--as-of", required=True)
    p_res.add_argument("--pin-sha", default=None)
    p_res.add_argument("--pin-decision", action="append", default=[])
    p_res.add_argument("--current-sha", default=None)
    p_res.add_argument("--repo-sha", default=None)
    p_res.add_argument("--snapshot-ref", action="append", default=[])
    p_res.add_argument("--local-prohibition", action="append", default=[])
    p_res.add_argument("--verified-context", action="store_true")
    args = ap.parse_args(argv)
    try:
        ledger = load_ledger(args.ledger)
    except (OSError, TypeError, ValueError) as exc:
        print(json.dumps({"valid": False, "errors": [f"failed to load ledger: {exc}"]}, indent=2, sort_keys=True))
        return 1
    if args.cmd == "validate":
        errors = validate(ledger)
        print(json.dumps({"valid": not errors, "errors": errors}, indent=2, sort_keys=True))
        return 0 if not errors else 1
    errors = validate(ledger)
    if errors:
        print(json.dumps({"valid": False, "errors": errors}, indent=2, sort_keys=True))
        return 1
    if args.cmd == "inventory":
        print(json.dumps(inventory(ledger, repository=args.repository, surface=args.surface), indent=2, sort_keys=True))
        return 0
    if args.cmd == "review-due":
        as_of = _parse_date(args.as_of)
        if as_of is None:
            print(json.dumps({"error": "invalid --as-of date; expected YYYY-MM-DD"}, indent=2, sort_keys=True))
            return 1
        print(json.dumps(review_due(ledger, as_of=as_of, repository=args.repository, surface=args.surface), indent=2, sort_keys=True))
        return 0
    return _cli_resolve(args, ledger)


if __name__ == "__main__":
    sys.exit(main())
