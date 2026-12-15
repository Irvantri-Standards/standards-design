"""Shared git-apply patch validation for regenerate.py and release_prep.py.

Delegates patch parsing and metadata inspection to ``git apply --no-unsafe-paths --numstat -z``
and ``git apply --no-unsafe-paths --summary`` so ``check-patch`` inspects the exact file paths
and mode changes that ``git apply`` would execute, without modifying any repository files or
working tree state.
"""
from __future__ import annotations

import os
import re
import subprocess
import tempfile
from collections.abc import Callable

TIMEOUT = 60

ALLOWED_SUMMARY_RE = re.compile(r"^ create mode 100644 .+$")
DIFF_GIT_LINE_RE = re.compile(rb"^diff --git .+$", re.MULTILINE)
SIMPLE_DIFF_GIT_RE = re.compile(rb"^diff --git a/(\S+) b/(\S+)$", re.MULTILINE)
FORBIDDEN_HEADER_RE = re.compile(
    rb"^(?:old mode|new mode|rename from|rename to|copy from|copy to|deleted file mode|new file mode (?!100644\b))",
    re.MULTILINE,
)


def _git_env(ceiling_dir: str | None = None) -> dict[str, str]:
    env = {
        "PATH": os.environ.get("PATH", ""),
        "LC_ALL": "C",
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_CONFIG_GLOBAL": os.devnull,
    }
    if ceiling_dir:
        env["GIT_CEILING_DIRECTORIES"] = ceiling_dir
    return env


def _run_git_apply(args: list[str], patch: bytes, timeout: int = TIMEOUT) -> subprocess.CompletedProcess[bytes]:
    with tempfile.TemporaryDirectory(prefix="patch-check-") as tmpdir:
        real_tmpdir = os.path.realpath(tmpdir)
        ceiling_dir = os.path.dirname(real_tmpdir)
        return subprocess.run(
            ["git", "apply", "--no-unsafe-paths", *args],
            input=patch,
            cwd=real_tmpdir,
            env=_git_env(ceiling_dir=ceiling_dir),
            capture_output=True,
            timeout=timeout,
            check=False,
            shell=False,
        )


def _parse_numstat_z(stdout: bytes) -> tuple[list[str], list[str]]:
    if not stdout:
        return [], []
    if not stdout.endswith(b"\0"):
        return [], ["git apply --numstat -z returned an unterminated record"]
    paths: list[str] = []
    errors: list[str] = []
    for rec in stdout[:-1].split(b"\0"):
        parts = rec.split(b"\t", 2)
        if len(parts) != 3 or not parts[2]:
            errors.append("git apply --numstat -z returned a malformed record")
            continue
        try:
            paths.append(parts[2].decode("utf-8"))
        except UnicodeDecodeError:
            errors.append("patch touches a non-UTF-8 path")
    return paths, errors


def _extract_simple_diff_git_paths(patch: bytes) -> list[str]:
    paths: list[str] = []
    for a_bytes, b_bytes in SIMPLE_DIFF_GIT_RE.findall(patch):
        for raw in (a_bytes, b_bytes):
            paths.append(raw.decode("utf-8", errors="replace"))
    return paths


def _check_summary(summary_stdout: bytes, patch: bytes) -> list[str]:
    summary_text = summary_stdout.decode("utf-8", errors="replace")
    disallowed_summary = any(
        line and not ALLOWED_SUMMARY_RE.match(line)
        for line in summary_text.splitlines()
    )
    if disallowed_summary or FORBIDDEN_HEADER_RE.search(patch):
        return ["patch changes modes, renames, copies, deletes, or uses a non-100644 file mode"]
    return []


def _check_unmatched_diff_headers(patch: bytes, numstat_paths: list[str]) -> tuple[list[str], list[str]]:
    diff_git_lines = DIFF_GIT_LINE_RE.findall(patch)
    extra_paths = _extract_simple_diff_git_paths(patch)
    numstat_set = set(numstat_paths)
    unmatched_simple = [p for p in extra_paths if p not in numstat_set]
    findings: list[str] = []
    if len(diff_git_lines) > len(numstat_paths) or unmatched_simple:
        findings.append("patch contains diff header without matching git apply --numstat entry")
    return extra_paths, findings


def inspect_patch(patch: bytes) -> tuple[list[str], list[str], list[str]]:
    """Inspect raw patch bytes with git apply metadata commands.

    Returns ``(numstat_paths, extra_header_paths, findings)``.
    """
    if not patch:
        return [], [], []
    findings: list[str] = []
    extra_paths = _extract_simple_diff_git_paths(patch)
    try:
        numstat = _run_git_apply(["--numstat", "-z"], patch)
    except (subprocess.TimeoutExpired, OSError) as exc:
        return [], extra_paths, [f"git apply --numstat -z failed to execute: {exc}"]
    if numstat.returncode != 0:
        return [], extra_paths, ["git apply --numstat -z failed to parse patch"]

    paths, parse_errors = _parse_numstat_z(numstat.stdout)
    findings.extend(parse_errors)
    if not paths and not parse_errors:
        findings.append("non-empty patch yielded zero parsed file entries")

    try:
        summary = _run_git_apply(["--summary"], patch)
    except (subprocess.TimeoutExpired, OSError) as exc:
        findings.append(f"git apply --summary failed to execute: {exc}")
    else:
        if summary.returncode != 0:
            findings.append("git apply --summary failed to inspect patch")
        else:
            findings.extend(_check_summary(summary.stdout, patch))

    header_paths, header_findings = _check_unmatched_diff_headers(patch, paths)
    findings.extend(header_findings)
    return paths, header_paths, findings


def validate_patch(
    patch: bytes,
    expected_files: list[str],
    is_allowed: Callable[[str], bool],
    disallowed_label: str = "not an allowed output",
) -> tuple[list[str], list[str]]:
    """Validate patch paths, manifest alignment, and file modes.

    Returns ``(touched_paths, findings)``.
    """
    numstat_paths, extra_paths, findings = inspect_patch(patch)
    all_paths = sorted(set(numstat_paths) | set(extra_paths))
    for path in all_paths:
        if not is_allowed(path):
            findings.append(f"patch touches {path!r}, which is {disallowed_label}")
    if sorted(set(numstat_paths)) != sorted(expected_files):
        findings.append("patch files differ from the manifest's changed_files")
    return numstat_paths, findings
