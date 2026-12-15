"""SHA-bound CI evidence manifest: build and verify (issue #122, A04 5.1.7).

A manifest binds one verification run to the exact commit, workflow, run ID and attempt,
toolchain, commands, results and file digests. It states no retention guarantee: GitHub
artifacts expire (observed about 90 days, whatever `retention-days` asks), so durable
evidence is the governance record in git, not the artifact. Standard library only; the
manifest is data and nothing in it is executed.

Usage:
    python3 08_Tools/ci_evidence.py build --report-dir check-report --mode full \
        --command "make check=0" --out check-report/evidence-manifest.json
    python3 08_Tools/ci_evidence.py verify --manifest M.json --report-dir check-report \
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
import stat
import sys
from pathlib import Path, PureWindowsPath
from typing import Any

SCHEMA_VERSION = "1.0.0"
MODES = ("full", "browser")  # `quick` and `print` are not defined: see 08_Tools/ci-evidence/README.md
SHA_RE = re.compile(r"^[0-9a-f]{40}$")
DIGEST_RE = re.compile(r"^[0-9a-f]{64}$")
RUN_ID_RE = re.compile(r"^\d{1,20}$")
REPO_RE = re.compile(r"^Irvantri-Standards/[A-Za-z0-9._-]+\Z")
MANIFEST_NAME = "evidence-manifest.json"


def _is_valid_repository(repo: Any) -> bool:
    return isinstance(repo, str) and bool(REPO_RE.match(repo)) and repo.rsplit("/", 1)[-1] not in (".", "..")


def _is_safe_manifest_path(path: Any) -> bool:
    if not isinstance(path, str) or not path:
        return False
    if "\\" in path or "\x00" in path or path.startswith("/"):
        return False
    if PureWindowsPath(path).drive:
        return False
    return all(part not in ("", ".", "..") for part in path.split("/"))


def _safe_report_path(root: Path, rel_path: Any) -> Path | None:
    if not _is_safe_manifest_path(rel_path):
        return None
    current = root
    for part in rel_path.split("/"):
        current = current / part
        if current.is_symlink():
            return None
    resolved = current.resolve()
    if not resolved.is_relative_to(root):
        return None
    return resolved


def _scan_report_dir(directory: Path, exclude: set[str]) -> tuple[list[tuple[str, Path]], list[str]]:
    root = directory.resolve()
    files: list[tuple[str, Path]] = []
    symlinks: list[str] = []

    def walk(current: Path) -> None:
        with os.scandir(current) as it:
            entries = sorted(it, key=lambda e: e.name)
        for entry in entries:
            p = Path(entry.path)
            rel = p.relative_to(root).as_posix()
            if entry.is_symlink():
                symlinks.append(rel)
                continue
            if entry.is_dir(follow_symlinks=False):
                walk(p)
            elif entry.is_file(follow_symlinks=False) and entry.name not in exclude:
                files.append((rel, p))

    if root.is_dir():
        walk(root)
    files.sort(key=lambda item: item[0])
    symlinks.sort()
    return files, symlinks


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def file_entries(directory: Path, exclude: set[str]) -> list[dict[str, Any]]:
    files, _ = _scan_report_dir(directory, exclude)
    out = []
    for rel, p in files:
        st = p.lstat()
        if not stat.S_ISREG(st.st_mode):
            continue
        out.append({"path": rel, "sha256": sha256_file(p), "bytes": st.st_size})
    return out


def build(report_dir: Path, mode: str, commands: list[str], env: dict[str, str],
          subject_sha: str | None = None, artifact_name: str | None = None,
          delegated: dict[str, Any] | None = None) -> dict[str, Any]:
    """`subject_sha` names a subject other than the workflow commit (verify-full.yml).

    `delegated` holds the extra run facts of that workflow (check result, source artifact,
    assessment ID). Such a run is always `assisted`: with one shared identity, nothing GitHub
    records can show which platform started it.
    """
    if mode not in MODES:
        raise ValueError(f"mode must be one of {MODES}")
    report_path = _safe_report_path(report_dir.resolve(), "check-report.json")
    report = json.loads(report_path.read_text(encoding="utf-8")) if report_path is not None and report_path.is_file() else {}
    meta = report.get("meta", {})
    repo = env.get("GITHUB_REPOSITORY", "")
    run_id = env.get("GITHUB_RUN_ID", "")
    cmds = []
    for c in commands:
        text, _, code = c.rpartition("=")
        cmds.append({"command": text, "exit_code": int(code)})
    verdict = str(meta.get("verdict", "unknown"))
    library_checks_run = mode == "full" and subject_sha is None
    if library_checks_run and verdict == "pass" and any(command["exit_code"] != 0 for command in cmds):
        verdict = "fail"
    sha = subject_sha or env.get("GITHUB_SHA", "")
    ref = subject_sha or env.get("GITHUB_REF", "")
    other = {"workflow_sha": env.get("GITHUB_SHA", "")} if subject_sha else {}
    return {
        "schema_version": SCHEMA_VERSION,
        "mode": mode,
        "subject": {"repository": repo, "commit_sha": sha, "ref": ref, "event": env.get("GITHUB_EVENT_NAME", ""), **other, **({"pr_head_sha": env["PR_HEAD_SHA"]} if env.get("PR_HEAD_SHA") else {})},
        "run": {
            **({"dispatch": "assisted", "actor": env.get("GITHUB_ACTOR", ""),
                "triggering_actor": env.get("GITHUB_TRIGGERING_ACTOR", ""), **delegated} if delegated is not None else {}),
            "workflow": env.get("GITHUB_WORKFLOW", ""), "run_id": run_id, "run_attempt": env.get("GITHUB_RUN_ATTEMPT", ""),
            "run_url": f"{(env.get('GITHUB_SERVER_URL') or 'https://github.com').rstrip('/')}/{repo}/actions/runs/{run_id}" if repo and run_id else "",
        },
        "toolchain": {"python": platform.python_version(), "runner_os": env.get("RUNNER_OS", platform.system())},
        "commands": cmds,
        "results": {
            "verdict": verdict, "failing_findings": meta.get("failing_findings"),
            "known_issue_findings": meta.get("known_issue_findings"), "checks": len(report.get("checks", [])),
            "report_commit": meta.get("commit"),
        },
        "artifacts": [{"name": artifact_name or f"library-check-report-{sha}", "files": file_entries(report_dir, {MANIFEST_NAME})}],
        "retention": {"requested_days": None, "guarantee": "none", "note": "Artifacts expire; the governance record in git is the durable evidence (A04 5.1.7)."},
    }


def _verify_dispatched(r: dict[str, Any], res: dict[str, Any]) -> list[str]:
    f = []
    if r.get("dispatch") != "assisted":
        f.append("run.dispatch must be assisted: delegated attribution cannot be verified")
    if not (r.get("actor") and r.get("triggering_actor")):
        f.append("run.actor and run.triggering_actor are required")
    source = r.get("source_artifact") or {}
    if not (RUN_ID_RE.match(str(source.get("id", ""))) and DIGEST_RE.match(str(source.get("sha256", "")))):
        f.append("run.source_artifact needs the raw artifact id and sha256")
    if res.get("verdict") == "pass" and r.get("check_result") != "success":
        f.append("a pass verdict needs a successful check job")
    return f


def _verify_subject_and_run(m: dict[str, Any], s: dict[str, Any], r: dict[str, Any],
                            expect_sha: str | None, expect_run_id: str | None) -> list[str]:
    f: list[str] = []
    if m.get("schema_version") != SCHEMA_VERSION:
        f.append(f"schema_version must be {SCHEMA_VERSION}")
    if m.get("mode") not in MODES:
        f.append(f"mode must be one of {MODES}")
    if not SHA_RE.match(str(s.get("commit_sha", ""))):
        f.append("subject.commit_sha must be a full 40-character SHA")
    if "pr_head_sha" in s and not SHA_RE.match(str(s["pr_head_sha"])):
        f.append("subject.pr_head_sha must be a full 40-character SHA when present")
    repo = s.get("repository")
    if not _is_valid_repository(repo):
        f.append("subject.repository must be an Irvantri-Standards repository")
    if not str(r.get("workflow", "")).strip():
        f.append("run.workflow is required")
    if not RUN_ID_RE.match(str(r.get("run_id", ""))) or not RUN_ID_RE.match(str(r.get("run_attempt", ""))):
        f.append("run.run_id and run.run_attempt must be numeric")
    run_url = r.get("run_url")
    exp_url = f"https://github.com/{repo}/actions/runs/{r.get('run_id')}"
    if not isinstance(repo, str) or not isinstance(run_url, str) or run_url != exp_url:
        f.append("run.run_url must be the GitHub run URL for the stated repository and run_id")
    if expect_sha and s.get("commit_sha") != expect_sha:
        f.append("subject.commit_sha differs from the expected SHA (evidence is for another commit)")
    if expect_run_id and str(r.get("run_id")) != expect_run_id:
        f.append("run.run_id differs from the expected run")
    if not (m.get("toolchain") or {}).get("python"):
        f.append("toolchain.python is required")
    return f


def _verify_commands_and_results(cmds: Any, res: dict[str, Any], s: dict[str, Any]) -> list[str]:
    f: list[str] = []
    if not isinstance(cmds, list) or not cmds:
        f.append("commands must list what was run with exit codes")
    else:
        for c in cmds:
            if not str(c.get("command", "")).strip() or not isinstance(c.get("exit_code"), int):
                f.append("each command needs text and an integer exit_code")
    if res.get("verdict") not in ("pass", "fail"):
        f.append("results.verdict must be pass or fail (unknown is not evidence)")
    if res.get("verdict") == "pass" and (res.get("failing_findings") not in (0,) or any(isinstance(c, dict) and c.get("exit_code") != 0 for c in cmds or [])):
        f.append("a pass verdict needs zero failing findings and zero exit codes")
    if not res.get("report_commit"):
        f.append("results.report_commit is required")
    elif res.get("report_commit") != s.get("commit_sha"):
        f.append("results.report_commit differs from subject.commit_sha")
    return f


def _verify_report_files(arts: list[Any], report_dir: Path) -> list[str]:
    f: list[str] = []
    root = report_dir.resolve()
    listed = {e["path"]: e for a in arts for e in a.get("files", []) if isinstance(e, dict) and isinstance(e.get("path"), str)}
    unsafe_listed: set[str] = set()
    for path, e in listed.items():
        if not _is_safe_manifest_path(path):
            unsafe_listed.add(path)
            continue
        p = _safe_report_path(root, path)
        if p is None:
            unsafe_listed.add(path)
            f.append(f"file {path!r}: unsafe path")
        elif not p.is_file():
            f.append(f"file {path!r}: missing from the report directory")
        elif sha256_file(p) != e.get("sha256"):
            f.append(f"file {path!r}: digest mismatch (tampered or wrong run)")
    files, symlinks = _scan_report_dir(report_dir, {MANIFEST_NAME})
    for rel in symlinks:
        if rel not in unsafe_listed:
            f.append(f"file {rel!r}: unsafe path (symlink in report directory)")
    for rel, _ in files:
        if rel not in listed:
            f.append(f"file {rel!r}: present but not listed in the manifest")
    return f


def _verify_artifacts(arts: Any, report_dir: Path | None, expect_artifact_name: str | None) -> list[str]:
    if not isinstance(arts, list) or not arts:
        return ["artifacts must name at least one artifact with file digests"]
    f: list[str] = []
    if expect_artifact_name and [a.get("name") for a in arts] != [expect_artifact_name]:
        f.append("artifact name differs from the uploaded artifact")
    for a in arts:
        if not str(a.get("name", "")).strip() or not a.get("files"):
            f.append("each artifact needs a name and files")
        for e in a.get("files", []):
            if not DIGEST_RE.match(str(e.get("sha256", ""))):
                f.append(f"file {e.get('path')!r}: sha256 must be 64 hex characters")
            if not _is_safe_manifest_path(e.get("path")):
                f.append(f"file {e.get('path')!r}: unsafe path")
    if report_dir is not None:
        f += _verify_report_files(arts, report_dir)
    return f


def verify(m: dict[str, Any], report_dir: Path | None, expect_sha: str | None, expect_run_id: str | None,
           now: dt.date | None = None, artifact_expires: dt.date | None = None,
           expect_artifact_name: str | None = None) -> list[str]:
    s, r = m.get("subject") or {}, m.get("run") or {}
    res = m.get("results") or {}
    f = _verify_subject_and_run(m, s, r, expect_sha, expect_run_id)
    f += _verify_commands_and_results(m.get("commands"), res, s)
    if "dispatch" in r or "workflow_sha" in s:
        f += _verify_dispatched(r, res)
    if (m.get("retention") or {}).get("guarantee") != "none":
        f.append("retention.guarantee must be 'none': artifact retention is not guaranteed")
    f += _verify_artifacts(m.get("artifacts"), report_dir, expect_artifact_name)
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
    b.add_argument("--artifact-name")
    b.add_argument("--check-result", help="check job result; marks a dispatched exact-SHA run")
    b.add_argument("--source-artifact-id", default="")
    b.add_argument("--source-artifact-digest", default="")
    b.add_argument("--assessment-id", default="")
    v = sub.add_parser("verify")
    v.add_argument("--manifest", required=True)
    v.add_argument("--report-dir")
    v.add_argument("--expect-sha")
    v.add_argument("--expect-run-id")
    v.add_argument("--now")
    v.add_argument("--artifact-expires")
    v.add_argument("--expect-artifact-name")
    a = ap.parse_args(argv)
    if a.cmd == "build":
        delegated = None
        if a.check_result:
            delegated = {"check_result": a.check_result,
                         "source_artifact": {"id": a.source_artifact_id, "sha256": a.source_artifact_digest}}
            if a.assessment_id:
                delegated["assessment_id"] = a.assessment_id
        m = build(Path(a.report_dir), a.mode, a.command, dict(os.environ), a.subject_sha, a.artifact_name, delegated)
        text = json.dumps(m, indent=2, sort_keys=True) + "\n"
        if a.out:
            Path(a.out).write_text(text, encoding="utf-8")
        else:
            print(text, end="")
        return 0
    m = json.loads(Path(a.manifest).read_text(encoding="utf-8"))
    f = verify(m, Path(a.report_dir) if a.report_dir else None, a.expect_sha, a.expect_run_id, dt.date.fromisoformat(a.now) if a.now else None, dt.date.fromisoformat(a.artifact_expires) if a.artifact_expires else None, a.expect_artifact_name)
    for x in f:
        print(x)
    print(f"ci-evidence verify: {'FAIL' if f else 'OK'} ({len(f)} finding(s))")
    return 1 if f else 0


if __name__ == "__main__":
    sys.exit(main())
