#!/usr/bin/env python3
"""Report pinned tools whose source has moved on (H01 §5.4.2, H02 §5.5).

Reads the npm pin (`package.json` `packageManager`) and every row of the
pinned-tools table in `AGENTS.md`, then compares each with its source:
  * npm: the npm registry, within the pinned major version and overall.
  * A commit pin on github.com: the newest commit of the default branch.
  * A checksum pin on archify.si: the digest in its published skill index.

It only compares versions, commits and checksums. It downloads no skill, runs
nothing it fetches and changes no pin. Everything fetched is Untrusted Input
(H02 §5.4.1): a value that does not match the expected form is dropped, and the
pin is reported as `not checked`, never as current.

Usage (from the repository root):
    python3 08_Tools/pin_watch.py
    python3 08_Tools/governance_watch.py --pins
"""
from __future__ import annotations

import http.client
import json
import os
import re
import subprocess
import sys
import urllib.request
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NPM_URL = "https://registry.npmjs.org/npm"
ARCHIFY_URL = "https://archify.si/.well-known/agent-skills/index.json"
TIMEOUT_SECONDS = 20
MAX_BYTES = 20_000_000

CURRENT, BEHIND, NOT_CHECKED = "current", "behind", "not checked"

COMMIT_RE = re.compile(r"[0-9a-f]{40}")
DIGEST_RE = re.compile(r"sha256:[0-9a-f]{64}")
SEMVER_RE = re.compile(r"(\d{1,6})\.(\d{1,6})\.(\d{1,6})", re.ASCII)
GITHUB_RE = re.compile(r"github\.com/([A-Za-z0-9][A-Za-z0-9-]*/[A-Za-z0-9_][A-Za-z0-9_.-]*)")

# Network, git, decoding and validation failures (RecursionError: JSON nested too deeply).
FETCH_ERRORS = (OSError, TypeError, ValueError, RecursionError, http.client.HTTPException, subprocess.SubprocessError)

FetchJson = Callable[[str], object]
FetchHead = Callable[[str], str]


@dataclass(frozen=True)
class Pin:
    name: str
    kind: str  # "npm", "github", "archify" or "unknown"
    source: str
    pinned: str


@dataclass(frozen=True)
class Result:
    pin: Pin
    newest: str
    state: str


class _HttpsOnly(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not newurl.startswith("https://"):
            raise ValueError("redirect away from https")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def fetch_bytes(url: str, accept: str) -> bytes:
    if not url.startswith("https://"):
        raise ValueError("https only")
    req = urllib.request.Request(url, headers={
        "Accept": accept,
        # archify.si refuses the default Python client name.
        "User-Agent": "pin-watch/1.0",
    })
    with urllib.request.build_opener(_HttpsOnly).open(req, timeout=TIMEOUT_SECONDS) as res:
        body = res.read(MAX_BYTES + 1)
    if len(body) > MAX_BYTES:
        raise ValueError("response too large")
    return body


def fetch_json(url: str) -> object:
    # The abbreviated npm document; other hosts ignore the first type.
    return json.loads(fetch_bytes(url, "application/vnd.npm.install-v1+json, application/json"))


def fetch_head(repo: str) -> str:
    out = subprocess.run(
        ["git", "ls-remote", f"https://github.com/{repo}", "HEAD"],
        capture_output=True, check=True, text=True, timeout=TIMEOUT_SECONDS,
        # Never wait for credentials when a repository has gone or turned private.
        env={**os.environ, "GIT_TERMINAL_PROMPT": "0"},
    ).stdout
    return out.split("\t", 1)[0]


def _semver(value: object) -> tuple[int, int, int] | None:
    m = SEMVER_RE.fullmatch(value) if isinstance(value, str) else None
    return (int(m[1]), int(m[2]), int(m[3])) if m else None


def npm_pin(package_json: str) -> Pin:
    raw = str(json.loads(package_json).get("packageManager", ""))
    version = raw.removeprefix("npm@")
    known = raw.startswith("npm@") and _semver(version) is not None
    return Pin("npm", "npm" if known else "unknown", "registry.npmjs.org", version if known else "unreadable")


def table_pins(agents_md: str) -> list[Pin]:
    """Return one Pin per row of the pinned-tools table."""
    section = agents_md.split("### Pinned third-party tools", 1)[1].split("\n### ", 1)[0]
    pins = []
    for line in section.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not line.startswith("|") or len(cells) < 3 or cells[0] == "Tool" or re.fullmatch(r":?-+:?", cells[0]):
            continue
        pins.append(_table_pin(*cells[:3]))
    return pins


def _table_pin(tool: str, source: str, pin: str) -> Pin:
    m = re.search(r"`([^`]+)`", tool)
    name = m[1] if m else tool
    values = re.findall(r"`([^`]+)`", pin)
    commit = next((v for v in values if COMMIT_RE.fullmatch(v)), None)
    digest = next((v for v in values if DIGEST_RE.fullmatch(v)), None)
    repo = GITHUB_RE.search(source)
    if commit and repo:
        return Pin(name, "github", repo[0], commit)
    if digest and "`archify.si`" in source:
        return Pin(name, "archify", "archify.si", digest)
    return Pin(name, "unknown", source.replace("`", ""), "unreadable")


def _check_npm(pin: Pin, get_json: FetchJson) -> tuple[str, str]:
    doc = get_json(NPM_URL)
    if not isinstance(doc, dict) or not isinstance(doc.get("versions"), dict):
        raise TypeError("unexpected npm document")
    pinned = _semver(pin.pinned)
    # Pre-releases do not match the strict form, so only stable versions remain.
    found = [v for v in map(_semver, doc["versions"]) if v]
    tags = doc.get("dist-tags")
    latest = _semver(tags.get("latest")) if isinstance(tags, dict) else None
    if pinned is None or pinned not in found or latest is None:
        raise ValueError("npm versions unreadable")
    within = max(v for v in found if v[0] == pinned[0])
    text = f"{_dotted(within)} within {pinned[0]}.x"
    text += f"; new major version {_dotted(latest)}" if latest[0] > pinned[0] else "; no new major version"
    return text, BEHIND if within > pinned or latest[0] > pinned[0] else CURRENT


def _dotted(version: tuple[int, int, int]) -> str:
    return ".".join(map(str, version))


def _check_github(pin: Pin, get_head: FetchHead) -> tuple[str, str]:
    head = get_head(pin.source.removeprefix("github.com/"))
    if not isinstance(head, str) or not COMMIT_RE.fullmatch(head):
        raise ValueError("commit unreadable")
    return head, CURRENT if head == pin.pinned else BEHIND


def _check_archify(pin: Pin, get_json: FetchJson) -> tuple[str, str]:
    doc = get_json(ARCHIFY_URL)
    skills = doc.get("skills") if isinstance(doc, dict) else None
    if not isinstance(skills, list):
        raise TypeError("unexpected skill index")
    digests = [s.get("digest") for s in skills if isinstance(s, dict) and s.get("name") == pin.name]
    if len(digests) != 1 or not isinstance(digests[0], str) or not DIGEST_RE.fullmatch(digests[0]):
        raise ValueError("digest unreadable")
    return digests[0], CURRENT if digests[0] == pin.pinned else BEHIND


def check_pin(pin: Pin, get_json: FetchJson = fetch_json, get_head: FetchHead = fetch_head) -> Result:
    try:
        if pin.kind == "npm":
            newest, state = _check_npm(pin, get_json)
        elif pin.kind == "github":
            newest, state = _check_github(pin, get_head)
        elif pin.kind == "archify":
            newest, state = _check_archify(pin, get_json)
        else:
            raise ValueError("no known way to check this source")
    except FETCH_ERRORS as exc:  # any failure means "not checked", never "current"
        # The class name only: an error message may quote fetched content.
        print(f"pin_watch: {pin.name} not checked ({type(exc).__name__})", file=sys.stderr)
        return Result(pin, "—", NOT_CHECKED)
    return Result(pin, newest, state)


def check_all(root: Path = ROOT, get_json: FetchJson = fetch_json, get_head: FetchHead = fetch_head) -> list[Result]:
    pins = [npm_pin((root / "package.json").read_text(encoding="utf-8"))]
    pins += table_pins((root / "AGENTS.md").read_text(encoding="utf-8"))
    return [check_pin(p, get_json, get_head) for p in pins]


def action_needed(results: list[Result]) -> bool:
    return any(r.state != CURRENT for r in results)


def render_markdown(results: list[Result]) -> str:
    lines = [
        "### Pinned Tools (`H01 §5.4.2`, `H02 §5.5`)",
        "",
        "A newer version is not a reason to update by itself. Each update needs its own reviewed pull request (`H02 §5.5.2`).",
        "",
        "| Tool | Pinned | Newest | Source | State |",
        "| :--- | :--- | :--- | :--- | :--- |",
    ]
    lines += [
        f"| `{r.pin.name}` | {_short(r.pin.pinned)} | {_short(r.newest)} | {r.pin.source} | `{r.state}` |"
        for r in results
    ]
    return "\n".join(lines) + "\n"


def _short(value: str) -> str:
    if COMMIT_RE.fullmatch(value):
        return f"`{value[:12]}`"
    if DIGEST_RE.fullmatch(value):
        return f"`{value[:19]}`"
    return value


def main() -> int:
    print(render_markdown(check_all()), end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
