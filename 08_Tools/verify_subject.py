"""Decide whether a commit may be run by verify-full.yml (issue #146).

Runs from the trusted checkout of `main`, before any subject code. A subject must be on a branch
of this repository and differ from the trusted commit in library content and assessment data alone,
so the Makefile, tools, workflows, dependency files and tool settings that `make check` executes are
the reviewed ones. It must also be approved: either already merged into the trusted commit, or
covered by an assessment manifest on the trusted commit that authorizes CAP-EXEC-02, with every
change since the manifest's baseline inside that assessment's fixture directory. Standard library
only; the subject is read as git data and nothing in it is executed.

For an assessment, the manifest must also state its test window, today (UTC) must fall inside it,
and the fixture template at the manifest's baseline must match the manifest's fixture digest.

Usage:
    python3 08_Tools/verify_subject.py --subject <SHA> [--assessment-id PA-YYYYMMDD-NNN] [--base HEAD] [--today YYYY-MM-DD]
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "08_Tools" / "platform-assessment"))

import assessment

MANIFEST_DIR = "08_Tools/platform-assessment/assessments/"
REQUIRED_TEST = "CAP-EXEC-02"
SHA_RE = re.compile(r"^[0-9a-f]{40}$")
CONTENT_DIRS = ("01_Standards/", "02_Assets/", "03_Templates/", "04_Publications/", "05_Records/")
CONTENT_SUFFIXES = (".md", ".json", ".css", ".html", ".svg", ".png", ".ico", ".pdf", ".txt", ".ttf", ".icc")
ROOT_FILES = ("README.md", "Library-Index.md", "07_Documentation/Library-Revision-History.md")
ASSESSMENT_DATA = (
    re.compile(r"^08_Tools/platform-assessment/assessments/[^/]+\.json$"),
    re.compile(r"^08_Tools/platform-assessment/fixtures/.+\.(json|md)$"),
)
PLAIN_MODES = ("100644", "000000")  # regular file, or deleted; never executable, symlink or submodule


def git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True,
                          encoding="utf-8").stdout


def allowed_path(path: str) -> bool:
    if path in ROOT_FILES or any(rx.match(path) for rx in ASSESSMENT_DATA):
        return True
    return path.startswith(CONTENT_DIRS) and path.endswith(CONTENT_SUFFIXES)


def changes(repo: Path, old: str, new: str) -> list[tuple[str, str]]:
    """(new file mode, path) for every path that differs between two commits."""
    fields = git(repo, "diff", "--raw", "--no-renames", "-z", old, new).split("\0")
    return [(meta.split()[1], path) for meta, path in zip(fields[0::2], fields[1::2], strict=False)]


def is_ancestor(repo: Path, old: str, new: str) -> bool:
    cmd = ["git", "-C", str(repo), "merge-base", "--is-ancestor", old, new]
    return subprocess.run(cmd, check=False, capture_output=True).returncode == 0


FIXTURE_TEMPLATE = "08_Tools/platform-assessment/fixtures/_template"
LEGACY_FIXTURE_TEMPLATE = "tools/platform-assessment/fixtures/_template"


def tree_digest(repo: Path, commit: str, directory: str) -> str:
    """`assessment.fixture_digest` of a directory as stored in a commit, read from git, not the worktree."""
    h = hashlib.sha256()
    names = sorted(x for x in git(repo, "ls-tree", "-r", "-z", "--name-only", commit, "--", directory).split("\0") if x)
    if not names and directory == FIXTURE_TEMPLATE:
        directory = LEGACY_FIXTURE_TEMPLATE
        names = sorted(x for x in git(repo, "ls-tree", "-r", "-z", "--name-only", commit, "--", directory).split("\0") if x)
    for name in names:
        data = subprocess.run(["git", "-C", str(repo), "show", f"{commit}:{name}"], check=True, capture_output=True).stdout
        h.update(name[len(directory) + 1:].encode() + b"\0" + hashlib.sha256(data).digest())
    return "sha256:" + h.hexdigest()


def manifest_refusals(repo: Path, subject: str, base: str, assessment_id: str, today: dt.date | None = None) -> list[str]:
    """The manifest is read from the trusted commit, never from the subject."""
    if not assessment.ID_RE.match(assessment_id):
        return ["assessment ID must match PA-YYYYMMDD-NNN"]
    try:
        manifest = json.loads(git(repo, "show", f"{base}:{MANIFEST_DIR}{assessment_id}.json"))
    except (subprocess.CalledProcessError, ValueError):
        return [f"no approved manifest for {assessment_id} on the trusted commit"]
    if not isinstance(manifest, dict):
        return ["manifest is not a JSON object"]
    found = assessment.check_manifest(manifest, assessment.catalog_ids())
    if found:
        return found
    if manifest["assessment_id"] != assessment_id:
        found.append("manifest names a different assessment")
    if REQUIRED_TEST not in manifest["allowed_tests"]:
        found.append(f"manifest does not authorize {REQUIRED_TEST}")
    found += assessment.window_refusals(manifest, today or dt.datetime.now(dt.UTC).date())
    baseline = manifest["baseline_sha"]
    if not is_ancestor(repo, baseline, subject):
        return [*found, "subject does not descend from the manifest baseline"]
    if tree_digest(repo, baseline, FIXTURE_TEMPLATE) != manifest["fixture_digest"]:
        found.append("fixture template at the manifest baseline does not match the manifest's fixture_digest")
    scope = f"{assessment.FIXTURE_ROOT}{assessment_id}/"
    found += [f"{path!r}: changed since the baseline outside the authorized scope {scope}"
              for _, path in changes(repo, baseline, subject) if not path.startswith(scope)]
    return found


def refusals(repo: Path, subject: str, base: str = "HEAD", assessment_id: str = "", today: dt.date | None = None) -> list[str]:
    """Return the reasons to refuse `subject`; an empty list admits it."""
    if not SHA_RE.match(subject):
        return ["subject must be a full 40-character lowercase SHA"]
    try:
        git(repo, "cat-file", "-e", f"{subject}^{{commit}}")
    except subprocess.CalledProcessError:
        return ["subject is not a commit in this repository"]
    if not git(repo, "branch", "-r", "--contains", subject).strip():
        return ["subject is not on any branch of this repository"]
    found = []
    for new_mode, path in changes(repo, base, subject):
        if new_mode not in PLAIN_MODES:
            found.append(f"{path!r}: file mode {new_mode} is not a plain file")
        elif not allowed_path(path):
            found.append(f"{path!r}: differs from the trusted commit outside content and assessment data")
    if assessment_id:
        found += manifest_refusals(repo, subject, base, assessment_id, today)
    elif not is_ancestor(repo, subject, base):
        found.append("subject is not merged into the trusted commit and no assessment ID was given")
    return found


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--subject", required=True)
    ap.add_argument("--assessment-id", default="")
    ap.add_argument("--base", default="HEAD")
    ap.add_argument("--today", help="UTC date for the window check; default today (tests only)")
    a = ap.parse_args(argv)
    today = dt.date.fromisoformat(a.today) if a.today else None
    found = refusals(ROOT, a.subject, a.base, a.assessment_id, today)
    for reason in found:
        print(reason)
    print(f"verify-subject: {'REFUSED' if found else 'ADMITTED'} {a.subject}")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
