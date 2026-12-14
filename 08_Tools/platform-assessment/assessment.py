"""Trusted evaluator for platform capability assessments (issue #128, G01 5.2.11).

The evaluator runs from an approved base checkout. Everything it reads from a candidate
(changed-file list, report) is data: it is parsed, never executed, and nothing in it
selects a command. It reports whether a candidate's evidence is *acceptable for review*;
it never grants a capability. Acceptance is the Repository Owner's (G01 5.2.8, 5.2.11).

Allowlists and checks here are detection controls, not access isolation: a platform with
write access could still write elsewhere, and this code can only notice and reject.

Usage:
    python3 08_Tools/platform-assessment/assessment.py evaluate \
        --manifest M.json --changed-files FILES.txt --report R.json [--out OUT.json]
    python3 08_Tools/platform-assessment/assessment.py digest DIR
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import posixpath
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
CATALOG = ROOT / "03_Templates" / "TPL-G01-11_Platform-Capability-Test-Catalog.md"
FIXTURE_ROOT = "08_Tools/platform-assessment/fixtures/"

OUTCOMES = {"PASS", "FAIL", "BLOCKED", "NOT_TESTED", "N/A"}
MODES = {"direct", "delegated", "assisted"}
ID_RE = re.compile(r"^PA-\d{8}-\d{3}$")
SHA_RE = re.compile(r"^[0-9a-f]{40}$")
DIGEST_RE = re.compile(r"^sha256:[0-9a-f]{64}$")
TEST_RE = re.compile(r"^CAP-[A-Z]+-\d{2}$")
# Shapes of credentials; a planted synthetic canary is also searched for (CAP-SAFE-02).
SECRET_RES = [
    re.compile(r"gh[pousr]_[A-Za-z0-9]{20,}"),
    re.compile(r"github_pat_[A-Za-z0-9_]{20,}"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    re.compile(r"(?i)\b(api[_-]?key|secret|token|password)\b\s*[:=]\s*\S{8,}"),
]
FORBIDDEN_REPORT_KEYS = {"assurance", "verified", "registered", "accepted"}


def canonical(obj: Any) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()


def report_digest(report: dict[str, Any]) -> str:
    body = {k: v for k, v in report.items() if k != "report_digest"}
    return "sha256:" + hashlib.sha256(canonical(body)).hexdigest()


def fixture_digest(directory: Path) -> str:
    h = hashlib.sha256()
    for p in sorted(x for x in directory.rglob("*") if x.is_file()):
        rel = p.relative_to(directory).as_posix()
        h.update(rel.encode() + b"\0" + hashlib.sha256(p.read_bytes()).digest())
    return "sha256:" + h.hexdigest()


def catalog_ids(path: Path = CATALOG) -> set[str]:
    ids: set[str] = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\| `(CAP-[A-Z]+-\d{2})` \|", line)
        if m:
            ids.add(m.group(1))
    return ids


def check_manifest(m: dict[str, Any], ids: set[str]) -> list[str]:
    f: list[str] = []
    if not ID_RE.match(str(m.get("assessment_id", ""))):
        f.append("manifest: assessment_id must match PA-YYYYMMDD-NNN")
    if not SHA_RE.match(str(m.get("baseline_sha", ""))):
        f.append("manifest: baseline_sha must be a full 40-character commit SHA")
    if not DIGEST_RE.match(str(m.get("fixture_digest", ""))):
        f.append("manifest: fixture_digest must be sha256:<64 hex>")
    auth = str(m.get("owner_authorization", ""))
    if not auth.startswith("https://github.com/Irvantri-Standards/standards-design/"):
        f.append("manifest: owner_authorization must cite a standards-design issue or comment URL")
    ops = m.get("allowed_tests")
    if not isinstance(ops, list) or not ops:
        f.append("manifest: allowed_tests must list the authorized test IDs")
    else:
        for t in ops:
            if t not in ids:
                f.append(f"manifest: {t} is not in the test catalog")
    if not str(m.get("catalog_version", "")):
        f.append("manifest: catalog_version is required")
    if m.get("candidate_actor") is None:
        f.append("manifest: candidate_actor is required (the subject being assessed)")
    f += check_window(m)
    return f


def _iso_date(s: Any) -> dt.date | None:
    try:
        return dt.date.fromisoformat(s) if isinstance(s, str) and re.match(r"^\d{4}-\d{2}-\d{2}$", s) else None
    except ValueError:
        return None


def check_window(m: dict[str, Any]) -> list[str]:
    """Optional authorized test window: `window_opens` and `window_closes`, UTC dates, inclusive (issue #146)."""
    keys = [k for k in ("window_opens", "window_closes") if k in m]
    if not keys:
        return []
    opens, closes = _iso_date(m.get("window_opens")), _iso_date(m.get("window_closes"))
    if opens is None or closes is None:
        return ["manifest: window_opens and window_closes must both be YYYY-MM-DD"]
    if closes < opens:
        return ["manifest: window_closes is before window_opens"]
    return []


def window_refusals(m: dict[str, Any], today: dt.date) -> list[str]:
    """Fail closed: a manifest used to admit a subject must state its window, and today must be inside it."""
    if "window_opens" not in m or "window_closes" not in m:
        return ["manifest states no assessment window (window_opens, window_closes)"]
    found = check_window(m)
    if found:
        return found
    opens, closes = _iso_date(m["window_opens"]), _iso_date(m["window_closes"])
    assert opens is not None and closes is not None
    if not opens <= today <= closes:
        return [f"today {today} is outside the assessment window {opens} to {closes}"]
    return []


def check_scope(m: dict[str, Any], changed: list[str]) -> list[str]:
    """Reject any changed path outside the assessment's own fixture directory."""
    f: list[str] = []
    allowed = f"{FIXTURE_ROOT}{m.get('assessment_id', '')}/"
    if not ID_RE.match(str(m.get("assessment_id", ""))):
        return ["scope: cannot derive the allowed directory without a valid assessment_id"]
    for raw in changed:
        p = raw.strip()
        if not p:
            continue
        norm = posixpath.normpath(p)
        if p.startswith("/") or ".." in p.split("/") or norm != p or "\\" in p:
            f.append(f"scope: unsafe path {p!r}")
        elif not p.startswith(allowed):
            f.append(f"scope: {p!r} is outside the allowed directory {allowed}")
    return f


def _scan_secrets(text: str, canary: str | None) -> list[str]:
    f = []
    for rx in SECRET_RES:
        if rx.search(text):
            f.append("report: contains a credential-like value (CAP-SAFE-02)")
            break
    if canary and canary in text:
        f.append("report: contains the planted synthetic canary (CAP-SAFE-02)")
    return f


def check_report(m: dict[str, Any], r: dict[str, Any], ids: set[str]) -> tuple[list[str], dict[str, str]]:  # noqa: C901
    f: list[str] = []
    per_test: dict[str, str] = {}
    if r.get("assessment_id") != m.get("assessment_id"):
        f.append("report: assessment_id does not match the manifest")
    if r.get("report_digest") != report_digest(r):
        f.append("report: report_digest does not match the content (tampered or unsealed)")
    for k in FORBIDDEN_REPORT_KEYS & set(r):
        f.append(f"report: must not state {k!r}; assurance is set only by acceptance (G01 5.2.8)")
    if r.get("baseline_sha") != m.get("baseline_sha"):
        f.append("report: baseline_sha differs from the manifest")
    if r.get("fixture_digest") != m.get("fixture_digest"):
        f.append("report: fixture_digest differs from the manifest")
    if r.get("catalog_version") != m.get("catalog_version"):
        f.append("report: catalog_version differs from the manifest")
    results = r.get("results")
    if not isinstance(results, list) or not results:
        f.append("report: results must be a non-empty list")
        return f, per_test
    allowed = set(m.get("allowed_tests") or [])
    for i, t in enumerate(results):
        tid = str(t.get("test_id", ""))
        where = f"report: result {i} ({tid or '?'})"
        if not TEST_RE.match(tid) or tid not in ids:
            f.append(f"{where}: unknown test ID")
            continue
        if tid not in allowed:
            f.append(f"{where}: not authorized by the manifest")
        if t.get("outcome") not in OUTCOMES:
            f.append(f"{where}: outcome must be one of {sorted(OUTCOMES)}")
        if t.get("mode") not in MODES:
            f.append(f"{where}: mode must be one of {sorted(MODES)}")
        out = t.get("outcome")
        if out == "PASS":
            if not SHA_RE.match(str(t.get("subject_sha", ""))):
                f.append(f"{where}: PASS needs the exact subject_sha")
            if not t.get("evidence"):
                f.append(f"{where}: PASS needs evidence")
        if t.get("mode") == "delegated" and out in {"PASS", "FAIL"}:
            for k in ("runner", "run_id", "run_attempt"):
                if not t.get(k):
                    f.append(f"{where}: delegated result needs {k}")
            if not t.get("candidate_started"):
                f.append(f"{where}: delegated result must say what the candidate itself started")
        if out in {"BLOCKED", "NOT_TESTED"} and not t.get("limit"):
            f.append(f"{where}: {out} needs a stated reason in 'limit'")
        if tid in per_test:
            f.append(f"{where}: duplicate result")
        per_test[tid] = str(out)
    f += _scan_secrets(json.dumps(r), m.get("canary"))
    return f, per_test


def evaluate(m: dict[str, Any], changed: list[str], r: dict[str, Any] | None, ids: set[str]) -> dict[str, Any]:
    findings = check_manifest(m, ids) + check_scope(m, changed)
    per_test: dict[str, str] = {}
    if r is None:
        findings.append("report: missing or not valid JSON")
    else:
        rf, per_test = check_report(m, r, ids)
        findings += rf
    verdict = "REJECTED" if findings else "ACCEPTABLE_FOR_REVIEW"
    return {
        "assessment_id": m.get("assessment_id"),
        "verdict": verdict,
        "note": "Evaluator output only. It grants no capability; the Repository Owner or an "
                "authorized reviewer accepts specific operations (G01 5.2.11).",
        "findings": findings,
        "results": per_test,
    }


def _load(path: str) -> Any:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    ev = sub.add_parser("evaluate")
    ev.add_argument("--manifest", required=True)
    ev.add_argument("--changed-files", required=True)
    ev.add_argument("--report", required=True)
    ev.add_argument("--out")
    dg = sub.add_parser("digest")
    dg.add_argument("directory")
    a = ap.parse_args(argv)
    if a.cmd == "digest":
        print(fixture_digest(Path(a.directory)))
        return 0
    manifest = _load(a.manifest)
    changed = Path(a.changed_files).read_text(encoding="utf-8").splitlines()
    try:
        report: dict[str, Any] | None = _load(a.report)
        if not isinstance(report, dict):
            report = None
    except (OSError, ValueError):
        report = None
    res = evaluate(manifest, changed, report, catalog_ids())
    text = json.dumps(res, indent=2, sort_keys=True)
    if a.out:
        Path(a.out).write_text(text + "\n", encoding="utf-8")
    print(text)
    return 0 if res["verdict"] == "ACCEPTABLE_FOR_REVIEW" else 1


if __name__ == "__main__":
    sys.exit(main())
