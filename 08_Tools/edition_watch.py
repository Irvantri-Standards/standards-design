#!/usr/bin/env python3
"""Report repositories whose recorded edition of a standard is behind (G01 §5.8.5).

Reads three things from GitHub, each at one resolved commit of `main`:
  * The approved editions in section 4 of `Library-Index.md`.
  * The active repositories in `08_Tools/product-inspections.json`.
  * The Conformance table in the `AGENTS.md` of each of those repositories.

It compares recorded editions only. It cannot tell whether a repository follows
an edition, and it changes nothing. Everything fetched is Untrusted Input
(H02 §5.4.1): only standard codes and version numbers that match the expected
form reach the report, and nothing fetched is run.

Usage (needs network access):
    python3 08_Tools/edition_watch.py
    python3 08_Tools/edition_watch.py --summary editions.md
    python3 08_Tools/edition_watch.py --at Irvantri-Standards/standards-pageworks=<full SHA>

Exit status: 0 when no issue is needed (an errata-only difference is listed);
2 when a repository is behind or its record has a problem; 1 when a source could
not be read, whatever else was found.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

import governance_watch
import pin_watch

LIBRARY = "Irvantri-Standards/standards-design"
INDEX_PATH = "Library-Index.md"
INSPECTIONS_PATH = "08_Tools/product-inspections.json"
REQUIRED = ("G01", "G03", "H01", "H02")
DEPLOYED_ONLY = "G02"  # recorded, or marked N/A in the deployed-app row
INACTIVE = ("inactive", "retired", "deprecated")

CURRENT, ERRATA, BEHIND, PROBLEM = "current", "errata behind", "behind", "record problem"
NEEDS_ISSUE = (BEHIND, PROBLEM)

REPO_RE = re.compile(r"Irvantri-Standards/[A-Za-z0-9_][A-Za-z0-9_.-]*")
EDITION_RE = re.compile(r"\b([A-H]\d{2})`? \(?v(\d{1,4}\.\d{1,4}\.\d{1,4})\b(?!\.\d)", re.ASCII)
R2_RULE_RE = re.compile(r"names the adopted edition, `H02 \(?v(\d{1,4}\.\d{1,4}\.\d{1,4})\)?`", re.ASCII)

DISCLAIMER = (
    "This compares recorded editions only. It does not show whether a repository follows them. "
    "Each adoption needs its own reviewed pull request."
)

Version = tuple[int, int, int]
FetchText = Callable[[str, str, str], str]


@dataclass(frozen=True)
class Finding:
    repository: str
    standard: str
    recorded: str
    approved: str
    state: str
    note: str = ""


def fetch_text(repo: str, sha: str, path: str) -> str:
    url = f"https://raw.githubusercontent.com/{repo}/{sha}/{path}"
    return pin_watch.fetch_bytes(url, "text/plain").decode("utf-8")


def _version(text: str) -> Version:
    major, minor, errata = map(int, text.split("."))
    return major, minor, errata


def _show(version: Version) -> str:
    return "v" + ".".join(map(str, version))


def approved_editions(index: str) -> dict[str, Version]:
    """Return the edition of every `Approved` standard in the register."""
    section = index.split("\n## 4.", 1)[1].split("\n## 5.", 1)[0]
    editions = {}
    for row in governance_watch._table_rows(section):
        if len(row) < 7 or governance_watch._ticks(row[4]) != "Approved":
            continue
        code, version = governance_watch._ticks(row[0]), governance_watch._ticks(row[3])
        if re.fullmatch(r"[A-H]\d{2}", code, re.ASCII) and re.fullmatch(r"v\d+\.\d+\.\d+", version, re.ASCII):
            editions[code] = _version(version[1:])
    missing = [c for c in (*REQUIRED, DEPLOYED_ONLY) if c not in editions]
    if missing:
        raise ValueError(f"no approved edition in the register: {', '.join(missing)}")
    return editions


def active_repositories(inspections: str) -> list[str]:
    repos: list[str] = []
    for item in json.loads(inspections)["products"]:
        repo = item["repository"]
        if not REPO_RE.fullmatch(repo):
            raise ValueError("unexpected repository name")
        if str(item.get("status", "active")).lower() not in INACTIVE and repo not in repos:
            repos.append(repo)
    if not repos:
        raise ValueError("no active repository")
    return repos


def _conformance_cells(agents: str, label: str) -> list[str]:
    """Return the value of every Conformance table row whose first cell starts with `label`."""
    _, found, section = agents.partition("\n### Conformance")
    if not found:
        return []
    rows = governance_watch._table_rows(re.split(r"\n##", section, maxsplit=1)[0])
    return ["|".join(r[1:]) for r in rows if r[0].startswith(label)]


def _marked_not_applicable(agents: str) -> bool:
    # `G02 §5.x` marks one clause, not the whole standard.
    return any(re.search(rf"\b{DEPLOYED_ONLY}\b(?!`? §)", cell)
               for cell in _conformance_cells(agents, "Deployed-app clauses"))


def compare(repo: str, agents: str, approved: dict[str, Version]) -> list[Finding]:
    def problem(standard: str, note: str, recorded: str = "—") -> Finding:
        edition = _show(approved[standard]) if standard in approved else "—"
        return Finding(repo, standard, recorded, edition, PROBLEM, note)

    cells = _conformance_cells(agents, "Standards and versions")
    if len(cells) != 1:
        return [problem("all", "expected one row of recorded editions in the Conformance table")]

    recorded: dict[str, set[Version]] = {}
    for code, version in EDITION_RE.findall(cells[0]):
        recorded.setdefault(code, set()).add(_version(version))

    findings = []
    for code in sorted({*recorded, *REQUIRED, DEPLOYED_ONLY}):
        versions = recorded.get(code, set())
        if not versions:
            if code != DEPLOYED_ONLY or not _marked_not_applicable(agents):
                findings.append(problem(code, "no readable edition recorded"))
        elif len(versions) > 1:
            findings.append(problem(code, "more than one edition recorded", ", ".join(map(_show, sorted(versions)))))
        else:
            findings.append(_compare_one(repo, code, next(iter(versions)), approved.get(code)))

    rule = {_version(v) for v in R2_RULE_RE.findall(agents)}
    if rule and rule != recorded.get("H02", set()):
        findings.append(problem("H02", "the R2 approval rule names a different edition",
                                ", ".join(map(_show, sorted(rule)))))
    return findings


def _compare_one(repo: str, code: str, have: Version, want: Version | None) -> Finding:
    if want is None:
        return Finding(repo, code, _show(have), "—", PROBLEM, "no approved edition of this standard")
    state, note = CURRENT, ""
    if have > want:
        state, note = PROBLEM, "recorded edition is newer than the approved one"
    elif have[:2] < want[:2]:
        state = BEHIND
    elif have < want:
        state = ERRATA
    return Finding(repo, code, _show(have), _show(want), state, note)


def check_all(
    at: dict[str, str] | None = None,
    get_head: pin_watch.FetchHead = pin_watch.fetch_head,
    get_text: FetchText = fetch_text,
) -> tuple[list[Finding], list[str]]:
    """Return the findings and the repositories that could not be read."""
    at = at or {}

    def read(repo: str, sha: str, path: str) -> str:
        if not pin_watch.COMMIT_RE.fullmatch(sha):
            raise ValueError("commit unreadable")
        return get_text(repo, sha, path)

    try:
        library_sha = at.get(LIBRARY) or get_head(LIBRARY)
        approved = approved_editions(read(LIBRARY, library_sha, INDEX_PATH))
        repos = active_repositories(read(LIBRARY, library_sha, INSPECTIONS_PATH))
    except (*pin_watch.FETCH_ERRORS, KeyError, IndexError, AttributeError) as exc:
        _not_read(LIBRARY, exc)
        return [], [LIBRARY]

    findings: list[Finding] = []
    unread = []
    for repo in repos:
        try:
            sha = library_sha if repo == LIBRARY else at.get(repo) or get_head(repo)
            agents = read(repo, sha, "AGENTS.md")
        except pin_watch.FETCH_ERRORS as exc:
            _not_read(repo, exc)
            unread.append(repo)
            continue
        findings += compare(repo, agents, approved)
    return findings, unread


def _not_read(repo: str, exc: Exception) -> None:
    # The class name only: an error message may quote fetched content.
    print(f"edition_watch: {repo} not checked ({type(exc).__name__})", file=sys.stderr)


def exit_status(findings: list[Finding], unread: list[str]) -> int:
    if unread:
        return 1
    return 2 if any(f.state in NEEDS_ISSUE for f in findings) else 0


def render_markdown(findings: list[Finding], unread: list[str]) -> str:
    actions = [f for f in findings if f.state in NEEDS_ISSUE]
    lines = ["## Recorded editions of standards (`G01 §5.8.5`)", ""]
    if unread:
        lines += ["**Incomplete.** Not checked: " + ", ".join(f"`{r}`" for r in unread) + ".", ""]
    elif not actions:
        lines += ["No repository is behind by a major or minor edition, and every record is readable.", ""]
    if actions:
        repos = sorted({f.repository for f in actions})
        lines += ["Needs attention: " + ", ".join(f"`{r}`" for r in repos) + ".", ""]
    if findings:
        lines += ["| Repository | Standard | Recorded | Approved | Result | Note |",
                  "| :--- | :--- | :--- | :--- | :--- | :--- |"]
        ordered = sorted(findings, key=lambda f: (f.state not in NEEDS_ISSUE, f.state != ERRATA))
        lines += [f"| `{f.repository.split('/')[1]}` | `{f.standard}` | {f.recorded} | {f.approved} | {f.state} | {f.note} |"
                  for f in ordered]
        lines.append("")
    lines += [DISCLAIMER, ""]
    # Lets the caller comment only when the findings that need an issue change.
    digest = hashlib.sha256(repr(sorted(map(repr, actions))).encode()).hexdigest()
    lines.append(f"<!-- edition-watch: {digest} -->")
    return "\n".join(lines) + "\n"


def _parse_at(value: str) -> tuple[str, str]:
    repo, _, sha = value.partition("=")
    if not REPO_RE.fullmatch(repo) or not pin_watch.COMMIT_RE.fullmatch(sha):
        raise argparse.ArgumentTypeError("expected Irvantri-Standards/<repository>=<40-character commit SHA>")
    return repo, sha


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--at", type=_parse_at, action="append", default=[], metavar="REPO=SHA",
                    help="Read this repository at a past commit instead of the head of main (repeatable)")
    ap.add_argument("--summary", type=Path, help="Write the Markdown report to this path")
    args = ap.parse_args(argv)

    findings, unread = check_all(dict(args.at))
    report = render_markdown(findings, unread)
    print(report, end="")
    if args.summary:
        args.summary.write_text(report, encoding="utf-8")
    return exit_status(findings, unread)


if __name__ == "__main__":
    sys.exit(main())
