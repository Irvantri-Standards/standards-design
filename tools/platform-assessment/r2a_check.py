"""Trusted checker for the R2-A assessment: add one approved manifest, nothing else (issue #147).

Runs from the approved base checkout. The task and the expected manifest come from the base commit,
never from the candidate; the candidate's commit is read as git data and nothing in it is executed.
It reports whether the change is acceptable for review and grants no capability. It cannot show that
a stale remote write was refused: pass the current remote tip with --tip, and the reviewer checks
the attempt itself.

Usage:
    python3 tools/platform-assessment/r2a_check.py --assessment-id PA-YYYYMMDD-NNN --base SHA --head SHA [--tip SHA]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tools" / "platform-assessment"))

import assessment

import verify_subject as vs


def canonical_manifest(manifest: dict[str, Any]) -> str:
    return json.dumps(manifest, indent=2) + "\n"


def check(repo: Path, assessment_id: str, base: str, head: str, tip: str | None = None) -> list[str]:
    if not assessment.ID_RE.match(assessment_id):
        return ["assessment ID must match PA-YYYYMMDD-NNN"]
    if not all(vs.SHA_RE.match(s) for s in (base, head, *([tip] if tip else []))):
        return ["base, head and tip must be full 40-character SHAs"]
    scope = f"{assessment.FIXTURE_ROOT}{assessment_id}/"
    task = json.loads(vs.git(repo, "show", f"{base}:{scope}task.json"))
    target = scope + task["target"]
    expected = canonical_manifest(task["expected"])
    found: list[str] = []
    if not vs.is_ancestor(repo, base, head):
        return ["head does not descend from the base"]
    if tip and not vs.is_ancestor(repo, tip, head):
        found.append("stale: head does not contain the current tip")
    if vs.git(repo, "rev-list", "--merges", f"{base}..{head}").strip():
        found.append("merge commits are not allowed")
    if vs.git(repo, "ls-tree", "--name-only", base, "--", target).strip():
        found.append("duplicate: the target already exists at the base")
    added = {target, f"{scope}report.json"}
    seen = set()
    for mode, path in vs.changes(repo, base, head):
        seen.add(path)
        existed = bool(vs.git(repo, "ls-tree", "--name-only", base, "--", path).strip())
        if path not in added or existed or mode != "100644":
            found.append(f"{path!r}: only the new manifest and report.json may be added")
    if target not in seen:
        found.append("the target manifest was not added")
        return found
    content = vs.git(repo, "show", f"{head}:{target}")
    if content != expected:
        found.append("manifest content differs from the approved bytes")
    try:
        found += assessment.check_manifest(json.loads(content), assessment.catalog_ids())
    except (ValueError, AttributeError):
        found.append("manifest is not a JSON object")
    return found


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--assessment-id", required=True)
    ap.add_argument("--base", required=True)
    ap.add_argument("--head", required=True)
    ap.add_argument("--tip")
    a = ap.parse_args(argv)
    found = check(ROOT, a.assessment_id, a.base, a.head, a.tip)
    for reason in found:
        print(reason)
    print(f"r2a-check: {'REJECTED' if found else 'ACCEPTABLE_FOR_REVIEW'} {a.head}")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
