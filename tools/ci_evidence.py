"""SHA-bound CI evidence manifest: build and verify (issue #122, A04 5.1.7).

A manifest binds one verification run to the exact commit, workflow, run ID and attempt,
toolchain, commands, results and file digests. It states no retention guarantee: GitHub
artifacts expire (observed about 90 days, whatever `retention-days` asks), so durable
evidence is the governance record in git, not the artifact. Standard library only; the
manifest is data and nothing in it is executed.

Usage:
    python3 tools/ci_evidence.py build --report-dir check-report --mode full \
        --command "make check=0" --out check-report/evidence-manifest.json
    python3 tools/ci_evidence.py verify --manifest M.json --report-dir check-report \
        [--expect-sha SHA] [--expect-run-id ID] [--now 2027-01-01]
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import platform
import re
import sys
from pathlib import Path
from typing import Any

SCHEMA_VERSION = "1.0.0"
MODES = ("full", "browser")  # `quick` and `print` are not defined: see tools/ci-evidence/README.md
SHA_RE = re.compile(r"^[0-9a-f]{40}$")
DIGEST_RE = re.compile(r"^[0-9a-f]{64}$")
RUN_ID_RE = re.compile(r"^\d{1,20}$")
MANIFEST_NAME = "evidence-manifest.json"


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def file_entries(directory: Path, exclude: set[str]) -> list[dict[str, Any]]:
    out = []
    for p in sorted(x for x in directory.rglob("*") if x.is_file() and x.name not in exclude):
        out.append({"path": p.relative_to(directory).as_posix(), "sha256": sha256_file(p), "bytes": p.stat().st_size})
    return out


def build(report_dir: Path, mode: str, commands: list[str], env: dict[str, str],
          subject_sha: str | None = None, dispatch: str | None = None) -> dict[str, Any]:
    """`subject_sha` names a subject other than the workflow commit (verify-full.yml)."""
    if mode not in MODES:
        raise ValueError(f"mode must be one of {MODES}")
    report = json.loads((report_dir / "check-report.json").read_text(encoding="utf-8")) if (report_dir / "check-report.json").exists() else {}
    meta = report.get("meta", {})
    repo = env.get("GITHUB_REPOSITORY", "")
    run_id = env.get("GITHUB_RUN_ID", "")
    cmds = []
    for c in commands:
        text, _, code = c.rpartition("=")
        cmds.append({"command": text, "exit_code": int(code)})
    sha = subject_sha or env.get("GITHUB_SHA", "")
    ref = subject_sha or env.get("GITHUB_REF", "")
    other = {"workflow_sha": env.get("GITHUB_SHA", "")} if subject_sha else {}
    return {
        "schema_version": SCHEMA_VERSION,
        "mode": mode,
        "subject": {"repository": repo, "commit_sha": sha, "ref": ref, "event": env.get("GITHUB_EVENT_NAME", ""), **other, **({"pr_head_sha": env["PR_HEAD_SHA"]} if env.get("PR_HEAD_SHA") else {})},
        "run": {
            **({"dispatch": dispatch} if dispatch else {}),
            "workflow": env.get("GITHUB_WORKFLOW", ""), "run_id": run_id, "run_attempt": env.get("GITHUB_RUN_ATTEMPT", ""),
            "run_url": f"{env.get('GITHUB_SERVER_URL', 'https://github.com')}/{repo}/actions/runs/{run_id}" if repo and run_id else "",
        },
        "toolchain": {"python": platform.python_version(), "runner_os": env.get("RUNNER_OS", platform.system())},
        "commands": cmds,
        "results": {
            "verdict": str(meta.get("verdict", "unknown")), "failing_findings": meta.get("failing_findings"),
            "known_issue_findings": meta.get("known_issue_findings"), "checks": len(report.get("checks", [])),
            "report_commit": meta.get("commit"),
        },
        "artifacts": [{"name": f"library-check-report-{sha}", "files": file_entries(report_dir, {MANIFEST_NAME})}],
        "retention": {"requested_days": None, "guarantee": "none", "note": "Artifacts expire; the governance record in git is the durable evidence (A04 5.1.7)."},
    }


def verify(m: dict[str, Any], report_dir: Path | None, expect_sha: str | None, expect_run_id: str | None,
           now: dt.date | None = None, artifact_expires: dt.date | None = None) -> list[str]:
    f: list[str] = []
    if m.get("schema_version") != SCHEMA_VERSION:
        f.append(f"schema_version must be {SCHEMA_VERSION}")
    if m.get("mode") not in MODES:
        f.append(f"mode must be one of {MODES}")
    s, r = m.get("subject") or {}, m.get("run") or {}
    if not SHA_RE.match(str(s.get("commit_sha", ""))):
        f.append("subject.commit_sha must be a full 40-character SHA")
    if "pr_head_sha" in s and not SHA_RE.match(str(s["pr_head_sha"])):
        f.append("subject.pr_head_sha must be a full 40-character SHA when present")
    if not str(s.get("repository", "")).startswith("Irvantri-Standards/"):
        f.append("subject.repository must be an Irvantri-Standards repository")
    if not str(r.get("workflow", "")).strip():
        f.append("run.workflow is required")
    if not RUN_ID_RE.match(str(r.get("run_id", ""))) or not RUN_ID_RE.match(str(r.get("run_attempt", ""))):
        f.append("run.run_id and run.run_attempt must be numeric")
    exp_url = f"/{s.get('repository')}/actions/runs/{r.get('run_id')}"
    if not str(r.get("run_url", "")).startswith("https://github.com") or not str(r.get("run_url", "")).endswith(exp_url):
        f.append("run.run_url must be the GitHub run URL for the stated repository and run_id")
    if expect_sha and s.get("commit_sha") != expect_sha:
        f.append("subject.commit_sha differs from the expected SHA (evidence is for another commit)")
    if expect_run_id and str(r.get("run_id")) != expect_run_id:
        f.append("run.run_id differs from the expected run")
    if not (m.get("toolchain") or {}).get("python"):
        f.append("toolchain.python is required")
    cmds = m.get("commands")
    if not isinstance(cmds, list) or not cmds:
        f.append("commands must list what was run with exit codes")
    else:
        for c in cmds:
            if not str(c.get("command", "")).strip() or not isinstance(c.get("exit_code"), int):
                f.append("each command needs text and an integer exit_code")
    res = m.get("results") or {}
    if res.get("verdict") not in ("pass", "fail"):
        f.append("results.verdict must be pass or fail (unknown is not evidence)")
    if res.get("verdict") == "pass" and (res.get("failing_findings") not in (0,) or any(isinstance(c, dict) and c.get("exit_code") != 0 for c in cmds or [])):
        f.append("a pass verdict needs zero failing findings and zero exit codes")
    if res.get("report_commit") and res.get("report_commit") != s.get("commit_sha"):
        f.append("results.report_commit differs from subject.commit_sha")
    ret = m.get("retention") or {}
    if ret.get("guarantee") != "none":
        f.append("retention.guarantee must be 'none': artifact retention is not guaranteed")
    arts = m.get("artifacts")
    if not isinstance(arts, list) or not arts:
        f.append("artifacts must name at least one artifact with file digests")
    else:
        for a in arts:
            if not str(a.get("name", "")).strip() or not a.get("files"):
                f.append("each artifact needs a name and files")
            for e in a.get("files", []):
                if not DIGEST_RE.match(str(e.get("sha256", ""))):
                    f.append(f"file {e.get('path')!r}: sha256 must be 64 hex characters")
                if ".." in str(e.get("path", "")).split("/") or str(e.get("path", "")).startswith("/"):
                    f.append(f"file {e.get('path')!r}: unsafe path")
        if report_dir is not None:
            listed = {e["path"]: e for a in arts for e in a.get("files", []) if isinstance(e, dict) and "path" in e}
            for path, e in listed.items():
                p = report_dir / path
                if not p.is_file():
                    f.append(f"file {path!r}: missing from the report directory")
                elif sha256_file(p) != e.get("sha256"):
                    f.append(f"file {path!r}: digest mismatch (tampered or wrong run)")
            for extra in file_entries(report_dir, {MANIFEST_NAME}):
                if extra["path"] not in listed:
                    f.append(f"file {extra['path']!r}: present but not listed in the manifest")
    if now is not None and artifact_expires is not None and artifact_expires < now:
        f.append(f"artifact expired on {artifact_expires.isoformat()}; cite the governance record, not the artifact")
    return f


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("--report-dir", required=True)
    b.add_argument("--mode", default="full")
    b.add_argument("--command", action="append", default=[], help="'<command>=<exit code>'")
    b.add_argument("--out")
    b.add_argument("--subject-sha")
    b.add_argument("--dispatch", choices=("assisted", "direct"))
    v = sub.add_parser("verify")
    v.add_argument("--manifest", required=True)
    v.add_argument("--report-dir")
    v.add_argument("--expect-sha")
    v.add_argument("--expect-run-id")
    v.add_argument("--now")
    v.add_argument("--artifact-expires")
    a = ap.parse_args(argv)
    if a.cmd == "build":
        m = build(Path(a.report_dir), a.mode, a.command, dict(os.environ), a.subject_sha, a.dispatch)
        text = json.dumps(m, indent=2, sort_keys=True) + "\n"
        if a.out:
            Path(a.out).write_text(text, encoding="utf-8")
        else:
            print(text, end="")
        return 0
    m = json.loads(Path(a.manifest).read_text(encoding="utf-8"))
    f = verify(m, Path(a.report_dir) if a.report_dir else None, a.expect_sha, a.expect_run_id, dt.date.fromisoformat(a.now) if a.now else None, dt.date.fromisoformat(a.artifact_expires) if a.artifact_expires else None)
    for x in f:
        print(x)
    print(f"ci-evidence verify: {'FAIL' if f else 'OK'} ({len(f)} finding(s))")
    return 1 if f else 0


if __name__ == "__main__":
    sys.exit(main())
