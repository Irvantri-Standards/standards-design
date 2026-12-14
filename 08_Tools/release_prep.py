"""Release-record preparation as an inspectable patch (issue #126).

On a clean checkout of one named commit this runs the repository's own measurement and record
tools (`library_checks.py`, `new_rec.py --register`, `bump.py INDEX errata`) from a fixed list,
and reports exactly what changed as a patch plus a manifest that binds the measured report to
that commit. It never commits, pushes, opens a pull request, tags, or publishes. A human or an
authorized agent reviews the patch, completes the record's narrative sections, and applies it
through the normal pull request, where the required checks run on the result. The existing
`tag-release.yml` flow stays the only thing that creates a register tag.

Usage:
    python3 08_Tools/release_prep.py propose --root DIR --expect-sha SHA --title T --summary S \\
        [--standards A01,A02,A04] [--date YYYY-MM-DD] --out-dir OUT
    python3 08_Tools/release_prep.py check-patch --manifest OUT/release-manifest.json --patch OUT/release.patch
    python3 08_Tools/release_prep.py verify-citation --root DIR --rec FILE [--head SHA]
"""
from __future__ import annotations

import argparse
import datetime as dt
import fnmatch
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

SCHEMA_VERSION = "1.0.0"
SHA_RE = re.compile(r"^[0-9a-f]{40}$")
TITLE_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9 .,()&/-]{2,119}$")
SUMMARY_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9 .,;:()&/'#-]{4,299}$")
STANDARDS_RE = re.compile(r"^[A-Z]\d{2}(,[A-Z]\d{2}){0,11}$")
TIMEOUT = 600
ALLOWED_OUTPUTS = ["05_Records/REC-*.md", "Library-Index.md", "README.md"]
CITE_RE = re.compile(r"^\*\s+\*\*Automated Check:\*\*.*?on commit `([0-9a-f]{7,40})`", re.MULTILINE)


def sh(args: list[str], cwd: Path, env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(args, cwd=cwd, env=env, capture_output=True, text=True, timeout=TIMEOUT, check=False, shell=False)


def sha256(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def allowed(path: str) -> bool:
    if path.startswith("/") or ".." in path.split("/"):
        return False
    return any(fnmatch.fnmatch(path, g) for g in ALLOWED_OUTPUTS)


def validate_inputs(title: str, summary: str, standards: str, date: str) -> list[str]:
    f = []
    if not TITLE_RE.match(title):
        f.append("title must be 3-120 plain characters (letters, digits, space and . , ( ) & / -)")
    if not SUMMARY_RE.match(summary):
        f.append("summary must be 5-300 plain characters on one line, with no backticks, pipes or markup")
    if not STANDARDS_RE.match(standards):
        f.append("standards must be comma-separated codes such as A01,A02,A04")
    try:
        dt.date.fromisoformat(date)
    except ValueError:
        f.append("date must be an ISO 8601 date")
    return f


def changed_paths(root: Path) -> list[str]:
    out = sh(["git", "status", "--porcelain=v1", "-z", "--untracked-files=all"], root).stdout
    return sorted({rec[3:] for rec in out.split("\0") if len(rec) > 3})


def propose(root: Path, expect_sha: str, out_dir: Path, title: str, summary: str, standards: str, date: str) -> dict[str, Any]:
    if not SHA_RE.match(expect_sha):
        raise SystemExit("--expect-sha must be a full 40-character SHA")
    bad = validate_inputs(title, summary, standards, date)
    if bad:
        raise SystemExit("; ".join(bad))
    head = sh(["git", "rev-parse", "HEAD"], root).stdout.strip()
    if head != expect_sha:
        raise SystemExit(f"checkout is {head}, not the reviewed SHA {expect_sha}")
    if sh(["git", "status", "--porcelain", "--untracked-files=all"], root).stdout.strip():
        raise SystemExit("working tree is not clean; refusing to prepare a record on an unreviewed state")
    out_dir.mkdir(parents=True, exist_ok=True)
    report_dir = out_dir / "check-report"
    # GITHUB_SHA is set so the report's `commit` is the reviewed commit, not the workflow's own.
    env = {"PATH": os.environ.get("PATH", ""), "HOME": str(out_dir), "LC_ALL": "C", "PYTHONHASHSEED": "0", "GITHUB_SHA": expect_sha}
    findings: list[str] = []
    steps: list[dict[str, Any]] = []

    def step(name: str, argv: list[str]) -> subprocess.CompletedProcess[str]:
        p = sh([sys.executable, *argv], root, env)
        steps.append({"name": name, "argv": ["python3", *argv], "exit_code": p.returncode})
        return p

    meas = step("library-checks", ["08_Tools/library_checks.py", "--report-dir", str(report_dir)])
    report_path = report_dir / "check-report.json"
    report: dict[str, Any] = {}
    if report_path.is_file():
        report = json.loads(report_path.read_text(encoding="utf-8"))
    else:
        findings.append("library_checks produced no check-report.json")
    meta = report.get("meta", {})
    if report and meta.get("commit") != expect_sha:
        findings.append(f"report commit {meta.get('commit')!r} is not the reviewed SHA")
    if meas.returncode != 0 or str(meta.get("verdict", "")).lower() != "pass":
        findings.append(f"measurement did not pass (exit {meas.returncode}, verdict {meta.get('verdict')!r}); no record is proposed on a failing measurement")
    if not findings:
        step("new-rec", ["08_Tools/new_rec.py", "--title", title, "--type", "Pre-Release Gate", "--standards", standards,
                         "--summary", summary, "--report", str(report_path), "--register", "--date", date])
        step("bump-index", ["08_Tools/bump.py", "INDEX", "errata", "--note", f"Registered a Pre-Release Gate record: {title}", "--date", date])
        for s in steps[1:]:
            if s["exit_code"] != 0:
                findings.append(f"{s['name']} exited {s['exit_code']}")
    changed = changed_paths(root)
    for c in changed:
        if not allowed(c):
            findings.append(f"out-of-scope change {c!r}")
    if changed:
        sh(["git", "add", "--intent-to-add", "--", *changed], root)
    patch = sh(["git", "diff", "--binary", "--no-ext-diff"], root).stdout.encode()
    (out_dir / "release.patch").write_bytes(patch)
    recs = [c for c in changed if c.startswith("05_Records/REC-")]
    manifest: dict[str, Any] = {
        "schema_version": SCHEMA_VERSION, "base_sha": head, "inputs": {"title": title, "summary": summary, "standards": standards, "date": date},
        "steps": steps, "changed_files": changed, "record_file": recs[0] if len(recs) == 1 else None,
        "measurement": {"report_sha256": sha256(report_path.read_bytes()) if report_path.is_file() else None,
                        "report_commit": meta.get("commit"), "verdict": meta.get("verdict"),
                        "failing_findings": meta.get("failing_findings"), "known_issue_findings": meta.get("known_issue_findings")},
        "patch": {"path": "release.patch", "sha256": sha256(patch), "bytes": len(patch)},
        "verdict": "proposed" if changed and not findings and len(recs) == 1 else "rejected",
        "findings": findings,
        "record_complete": False,
        "human_steps": ["Complete the record's narrative sections (1, 2, 4) and the decision", "Open the pull request and let the required checks run",
                        "Cite the CI run with 08_Tools/new_rec.py --cite-ci once checks pass, then re-run make check",
                        "Owner review and named Owner Authorization before merge; tag-release.yml remains the only tagger"],
        "toolchain": {"python": sys.version.split()[0], "git": sh(["git", "--version"], root).stdout.strip()},
        "note": "Proposal only: nothing was committed, tagged, released or published, and no release was accepted.",
    }
    (out_dir / "release-manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return manifest


def check_patch(manifest: dict[str, Any], patch: bytes) -> list[str]:
    f: list[str] = []
    if manifest.get("schema_version") != SCHEMA_VERSION:
        f.append(f"schema_version must be {SCHEMA_VERSION}")
    if not SHA_RE.match(str(manifest.get("base_sha", ""))):
        f.append("base_sha must be a full SHA")
    if manifest.get("patch", {}).get("sha256") != sha256(patch):
        f.append("patch digest does not match the manifest (tampered or wrong patch)")
    if manifest.get("verdict") != "proposed" or manifest.get("findings"):
        f.append("manifest does not record a clean proposal; do not apply")
    if manifest.get("measurement", {}).get("report_commit") != manifest.get("base_sha"):
        f.append("the measured report is not bound to the base commit")
    if manifest.get("record_complete") is not False:
        f.append("a generated proposal must declare record_complete false")
    files = re.findall(rb"^diff --git a/(\S+) b/(\S+)$", patch, re.MULTILINE)
    for p in sorted({x.decode() for pair in files for x in pair}):
        if not allowed(p):
            f.append(f"patch touches {p!r}, which is not an allowed output")
    if sorted({b.decode() for _, b in files}) != sorted(manifest.get("changed_files", [])):
        f.append("patch files differ from the manifest's changed_files")
    if sum(1 for _, b in files if b.decode().startswith("05_Records/REC-")) != 1:
        f.append("a proposal must add exactly one record")
    if re.search(rb"^(old mode|new mode|rename from|rename to|deleted file mode|new file mode 120000)", patch, re.MULTILINE):
        f.append("patch changes modes, renames, deletes, or adds a symlink")
    return f


def verify_citation(root: Path, rec: Path, head: str | None = None) -> dict[str, Any]:
    """Compare the commit a record cites with the current head and say, transparently, what changed since."""
    text = rec.read_text(encoding="utf-8")
    m = CITE_RE.search(text)
    if not m:
        return {"status": "uncited", "detail": "the record has no CI citation yet; nothing to verify", "ok": True}
    head = head or sh(["git", "rev-parse", "HEAD"], root).stdout.strip()
    cited = sh(["git", "rev-parse", "--verify", "--quiet", f"{m.group(1)}^{{commit}}"], root).stdout.strip()
    if not cited:
        return {"status": "unknown-commit", "cited": m.group(1), "head": head, "ok": False, "detail": "the cited commit is not in this checkout"}
    if cited == head:
        return {"status": "current", "cited": cited, "head": head, "ok": True, "detail": "the record cites the current head"}
    if sh(["git", "merge-base", "--is-ancestor", cited, head], root).returncode != 0:
        return {"status": "unrelated", "cited": cited, "head": head, "ok": False, "detail": "the cited commit is not an ancestor of the head; re-measure and re-cite"}
    rel = rec.resolve().relative_to(root.resolve()).as_posix()
    diff = sh(["git", "diff", "--no-ext-diff", "--unified=0", cited, head], root).stdout
    names = sh(["git", "diff", "--name-only", cited, head], root).stdout.split()
    changed_lines = [ln for ln in diff.splitlines() if ln[:1] in "+-" and not ln.startswith(("+++", "---"))]
    only_cite = names == [rel] and all("**Automated Check:**" in ln for ln in changed_lines)
    if only_cite:
        return {"status": "citation-only", "cited": cited, "head": head, "ok": True, "files_since": names,
                "detail": "only the record's own citation line changed after the cited commit; the CI run on the head is the verification of this commit"}
    return {"status": "stale", "cited": cited, "head": head, "ok": False, "files_since": names,
            "detail": "content changed after the cited commit; re-run the checks on the head and re-cite before review"}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("propose")
    r.add_argument("--root", default=".")
    r.add_argument("--expect-sha", required=True)
    r.add_argument("--title", required=True)
    r.add_argument("--summary", required=True)
    r.add_argument("--standards", default="A01,A02,A04")
    r.add_argument("--date", default=dt.date.today().isoformat())
    r.add_argument("--out-dir", required=True)
    c = sub.add_parser("check-patch")
    c.add_argument("--manifest", required=True)
    c.add_argument("--patch", required=True)
    v = sub.add_parser("verify-citation")
    v.add_argument("--root", default=".")
    v.add_argument("--rec", required=True)
    v.add_argument("--head")
    a = ap.parse_args(argv)
    if a.cmd == "propose":
        m = propose(Path(a.root).resolve(), a.expect_sha, Path(a.out_dir).resolve(), a.title, a.summary, a.standards, a.date)
        print(json.dumps({k: m[k] for k in ("base_sha", "verdict", "changed_files", "findings", "record_file")}, indent=2))
        return 0 if m["verdict"] == "proposed" else 1
    if a.cmd == "check-patch":
        found = check_patch(json.loads(Path(a.manifest).read_text(encoding="utf-8")), Path(a.patch).read_bytes())
        for x in found:
            print(f"release_prep: {x}", file=sys.stderr)
        print(f"release_prep check-patch: {'FAIL' if found else 'OK'} ({len(found)} finding(s))")
        return 1 if found else 0
    res = verify_citation(Path(a.root).resolve(), Path(a.rec), a.head)
    print(json.dumps(res, indent=2))
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
