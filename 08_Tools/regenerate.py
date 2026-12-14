"""Deterministic regeneration of generated files as an inspectable patch (issue #123).

Runs the repository's own generators, from a fixed list, on a clean checkout of one named
commit, then reports exactly what changed as a patch plus a manifest. It never commits,
pushes, or writes outside the working tree, and no command comes from an issue, a pull
request, or an argument. A human or an authorized agent reviews the patch and applies it
through the normal pull-request path, where the required CI checks run on the result.

Usage:
    python3 08_Tools/regenerate.py run --root DIR --expect-sha SHA --out-dir OUT
    python3 08_Tools/regenerate.py check-patch --manifest OUT/regen-manifest.json --patch OUT/regen.patch
"""
from __future__ import annotations

import argparse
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
TIMEOUT = 300

# (name, argv relative to the root, output globs the generator may change). Fixed: not configurable.
GENERATORS: list[tuple[str, list[str], list[str]]] = [
    ("tokens-css", ["08_Tools/build_tokens_css.py"], ["02_Assets/AST-D01-02_Design-Tokens.css"]),
    ("readme", ["08_Tools/build_readme.py"], ["README.md"]),
    ("pub01", ["08_Tools/sync_pub01.py"], ["04_Publications/PUB-01_*.html"]),
    ("skills", ["08_Tools/sync_skills.py"], [".claude/skills/*", ".claude/skills/**"]),
]
Gen = list[tuple[str, list[str], list[str]]]


def sh(args: list[str], cwd: Path, env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(args, cwd=cwd, env=env, capture_output=True, text=True, timeout=TIMEOUT, check=False, shell=False)


def allowed(path: str, globs: list[str]) -> bool:
    if path.startswith("/") or ".." in path.split("/"):
        return False
    return any(fnmatch.fnmatch(path, g) for g in globs)


def changed_paths(root: Path) -> list[str]:
    out = sh(["git", "status", "--porcelain=v1", "-z", "--untracked-files=all"], root).stdout
    paths = []
    for rec in out.split("\0"):
        if len(rec) > 3:
            paths.append(rec[3:])
    return sorted(set(paths))


def sha256(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def run(root: Path, expect_sha: str, out_dir: Path, generators: Gen | None = None) -> dict[str, Any]:
    gens = generators if generators is not None else GENERATORS
    if not SHA_RE.match(expect_sha):
        raise SystemExit("--expect-sha must be a full 40-character SHA")
    head = sh(["git", "rev-parse", "HEAD"], root).stdout.strip()
    if head != expect_sha:
        raise SystemExit(f"checkout is {head}, not the reviewed SHA {expect_sha}")
    if sh(["git", "status", "--porcelain", "--untracked-files=all"], root).stdout.strip():
        raise SystemExit("working tree is not clean; refusing to generate on an unreviewed state")
    env = {"PATH": os.environ.get("PATH", ""), "HOME": str(out_dir), "LC_ALL": "C", "PYTHONHASHSEED": "0", "SOURCE_DATE_EPOCH": "0"}
    results, all_globs = [], []
    findings: list[str] = []
    for name, argv, globs in gens:
        all_globs += globs
        p = sh([sys.executable, *argv], root, env)
        results.append({"name": name, "argv": ["python3", *argv], "exit_code": p.returncode})
        if p.returncode != 0:
            findings.append(f"generator {name} exited {p.returncode}")
    changed = changed_paths(root)
    for c in changed:
        if not allowed(c, all_globs):
            findings.append(f"out-of-scope change {c!r}: not an allowed generator output")
    if changed:
        sh(["git", "add", "--intent-to-add", "--", *changed], root)
    patch = sh(["git", "diff", "--binary", "--no-ext-diff"], root).stdout.encode()
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "regen.patch").write_bytes(patch)
    versions = {"python": sys.version.split()[0], "git": sh(["git", "--version"], root).stdout.strip()}
    manifest = {
        "schema_version": SCHEMA_VERSION, "base_sha": head, "generators": results, "changed_files": changed,
        "patch": {"path": "regen.patch", "sha256": sha256(patch), "bytes": len(patch)},
        "verdict": "drift" if changed and not findings else ("no-drift" if not findings else "rejected"),
        "findings": findings, "toolchain": versions,
        "note": "Apply only by reviewed pull request; required CI verifies the result. This tool never commits or pushes.",
    }
    (out_dir / "regen-manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return manifest


def check_patch(manifest: dict[str, Any], patch: bytes, generators: Gen | None = None) -> list[str]:
    gens = generators if generators is not None else GENERATORS
    f: list[str] = []
    if manifest.get("schema_version") != SCHEMA_VERSION:
        f.append(f"schema_version must be {SCHEMA_VERSION}")
    if not SHA_RE.match(str(manifest.get("base_sha", ""))):
        f.append("base_sha must be a full SHA")
    if manifest.get("patch", {}).get("sha256") != sha256(patch):
        f.append("patch digest does not match the manifest (tampered or wrong patch)")
    if manifest.get("verdict") == "rejected" or manifest.get("findings"):
        f.append("manifest records findings; do not apply")
    globs = [g for _, _, gl in gens for g in gl]
    files = re.findall(rb"^diff --git a/(\S+) b/(\S+)$", patch, re.MULTILINE)
    seen = {x.decode() for pair in files for x in pair}
    for p in sorted(seen):
        if not allowed(p, globs):
            f.append(f"patch touches {p!r}, which is not an allowed generator output")
    if sorted({b.decode() for _, b in files}) != sorted(manifest.get("changed_files", [])):
        f.append("patch files differ from the manifest's changed_files")
    if re.search(rb"^(old mode|new mode|rename from|rename to|deleted file mode|new file mode 120000)", patch, re.MULTILINE):
        f.append("patch changes modes, renames, deletes, or adds a symlink")
    return f


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--root", default=".")
    r.add_argument("--expect-sha", required=True)
    r.add_argument("--out-dir", required=True)
    c = sub.add_parser("check-patch")
    c.add_argument("--manifest", required=True)
    c.add_argument("--patch", required=True)
    a = ap.parse_args(argv)
    if a.cmd == "run":
        m = run(Path(a.root).resolve(), a.expect_sha, Path(a.out_dir).resolve())
        print(json.dumps({k: m[k] for k in ("base_sha", "verdict", "changed_files", "findings")}, indent=2))
        return 0 if m["verdict"] in ("drift", "no-drift") else 1
    f = check_patch(json.loads(Path(a.manifest).read_text(encoding="utf-8")), Path(a.patch).read_bytes())
    for x in f:
        print(x)
    print(f"regenerate check-patch: {'FAIL' if f else 'OK'} ({len(f)} finding(s))")
    return 1 if f else 0


if __name__ == "__main__":
    sys.exit(main())
