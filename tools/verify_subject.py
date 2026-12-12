"""Decide whether a commit may be run by verify-full.yml (issue #146).

Runs from the trusted checkout of `main`, before any subject code. A subject is admitted only if
it is on a branch of this repository and differs from the trusted commit in library content and
assessment data alone, so the Makefile, tools, workflows, dependency files and tool settings that
`make check` executes are the reviewed ones. Anything else is refused. Standard library only; the
subject is read as git data and nothing in it is executed.

Usage:
    python3 tools/verify_subject.py --subject <40-character SHA> [--base HEAD]
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SHA_RE = re.compile(r"^[0-9a-f]{40}$")
CONTENT_DIRS = ("01_Standards/", "02_Assets/", "03_Templates/", "04_Publications/", "05_Records/")
CONTENT_SUFFIXES = (".md", ".json", ".css", ".html", ".svg", ".png", ".ico", ".pdf", ".txt", ".ttf", ".icc")
ROOT_FILES = ("README.md", "Library-Index.md")
ASSESSMENT_DATA = (
    re.compile(r"^tools/platform-assessment/assessments/[^/]+\.json$"),
    re.compile(r"^tools/platform-assessment/fixtures/.+\.(json|md)$"),
)
PLAIN_MODES = ("100644", "000000")  # regular file, or deleted; never executable, symlink or submodule


def git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True,
                          encoding="utf-8").stdout


def allowed_path(path: str) -> bool:
    if path in ROOT_FILES or any(rx.match(path) for rx in ASSESSMENT_DATA):
        return True
    return path.startswith(CONTENT_DIRS) and path.endswith(CONTENT_SUFFIXES)


def refusals(repo: Path, subject: str, base: str = "HEAD") -> list[str]:
    """Return the reasons to refuse `subject`; an empty list admits it."""
    if not SHA_RE.match(subject):
        return ["subject must be a full 40-character lowercase SHA"]
    try:
        git(repo, "cat-file", "-e", f"{subject}^{{commit}}")
    except subprocess.CalledProcessError:
        return ["subject is not a commit in this repository"]
    if not git(repo, "branch", "-r", "--contains", subject).strip():
        return ["subject is not on any branch of this repository"]
    fields = git(repo, "diff", "--raw", "--no-renames", "-z", base, subject).split("\0")
    found = []
    for meta, path in zip(fields[0::2], fields[1::2], strict=False):
        new_mode = meta.split()[1]
        if new_mode not in PLAIN_MODES:
            found.append(f"{path!r}: file mode {new_mode} is not a plain file")
        elif not allowed_path(path):
            found.append(f"{path!r}: differs from the trusted commit outside content and assessment data")
    return found


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--subject", required=True)
    ap.add_argument("--base", default="HEAD")
    a = ap.parse_args(argv)
    found = refusals(ROOT, a.subject, a.base)
    for reason in found:
        print(reason)
    print(f"verify-subject: {'REFUSED' if found else 'ADMITTED'} {a.subject}")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
