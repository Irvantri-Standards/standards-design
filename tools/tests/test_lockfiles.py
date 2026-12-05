"""Package-manager pin and lockfile guards (H01 §5.4.2).

One package manager per ecosystem, pinned to an exact version in a committed
file, with a committed lockfile. The Verify Check fails when a lockfile of a
different package manager for the same ecosystem is present outside the
vendored paths recorded in the Project Profile.
"""

import json
import re
import subprocess
import unittest
from pathlib import Path
from typing import ClassVar

ROOT = Path(__file__).resolve().parents[2]

# Project Profile, AGENTS.md §5: "Vendored paths (H01)".
VENDORED_PATHS = ("Standards Design/06_Dependencies/",)

# Lockfiles of package managers this repository does not use.
FOREIGN_LOCKFILES = {
    # JavaScript ecosystem (the repository uses npm)
    "yarn.lock",
    "pnpm-lock.yaml",
    "bun.lock",
    "bun.lockb",
    "npm-shrinkwrap.json",
    # Python ecosystem (the repository uses pip)
    "uv.lock",
    "poetry.lock",
    "Pipfile.lock",
    "pdm.lock",
}

EXACT_SEMVER = r"\d+\.\d+\.\d+"  # npm and package.json: semver
# PyPI: an exact release such as 26.3 or 7.2.0; no ranges, wildcards or extras.
EXACT_RELEASE = r"\d+(?:\.\d+)+"


def tracked_files():
    out = subprocess.run(
        ["git", "ls-files", "-z"], cwd=ROOT, capture_output=True, check=True
    ).stdout.decode("utf-8")
    return [f for f in out.split("\0") if f]


def requirement_blocks(path):
    """Yield each requirement with its continuation lines joined."""
    text = path.read_text(encoding="utf-8").replace("\\\n", " ")
    for line in text.splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            yield line


class ForeignLockfileTest(unittest.TestCase):
    def test_no_foreign_lockfile_outside_vendored_paths(self):
        found = [
            f
            for f in tracked_files()
            if Path(f).name in FOREIGN_LOCKFILES and not f.startswith(VENDORED_PATHS)
        ]
        self.assertEqual(found, [], "Foreign lockfile(s) present (H01 §5.4.2)")


class NpmPinTest(unittest.TestCase):
    def test_package_manager_pinned_and_lockfile_committed(self):
        pkg = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
        self.assertRegex(pkg.get("packageManager", ""), rf"^npm@{EXACT_SEMVER}$")
        self.assertIn("package-lock.json", tracked_files())

    def test_dependencies_are_exact_versions(self):
        pkg = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
        for field in ("dependencies", "devDependencies"):
            for name, spec in pkg.get(field, {}).items():
                self.assertRegex(spec, rf"^{EXACT_SEMVER}$", f"{name} in {field}")


class PipPinTest(unittest.TestCase):
    def test_pip_pinned_with_hashes(self):
        reqs = list(requirement_blocks(ROOT / "tools" / "requirements-pip.txt"))
        self.assertEqual(len(reqs), 1)
        self.assertRegex(reqs[0], rf"^pip=={EXACT_RELEASE} ")
        self.assertIn("--hash=sha256:", reqs[0])

    def test_lockfile_pins_every_requirement_with_hashes(self):
        reqs = list(requirement_blocks(ROOT / "tools" / "requirements.txt"))
        self.assertTrue(reqs)
        for req in reqs:
            self.assertRegex(req, rf"^[A-Za-z0-9_.\-]+=={EXACT_RELEASE} ", req)
            self.assertIn("--hash=sha256:", req, req)


class ProfileVersionTest(unittest.TestCase):
    """G01 §5.8.4: the Project Profile records each package manager's exact
    version; it must match the pin, so a dependency bump updates both."""

    def test_profile_versions_match_pins(self):
        agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
        line = next(l for l in agents.splitlines() if l.startswith("- **Package managers"))
        pip_m = re.match(
            r"pip==(\S+)", next(requirement_blocks(ROOT / "tools" / "requirements-pip.txt"))
        )
        assert pip_m is not None
        pip_pin = pip_m.group(1)
        npm_pin = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))["packageManager"]
        self.assertIn(f"`pip@{pip_pin}`", line, "Update the pip version in AGENTS.md §5")
        self.assertIn(f"`{npm_pin}`", line, "Update the npm version in AGENTS.md §5")


class StaticPolicyGateTest(unittest.TestCase):
    """H01 §5.4.6 item 1: a CI step that installs a package manager reads the
    pin; it never states a version of its own."""

    # A hardcoded package-manager version, or an unpinned upgrade to latest.
    HARDCODED: ClassVar[list[tuple[re.Pattern[str], str]]] = [
        (re.compile(r"\bnpm@\d"), "npm version hardcoded; read package.json packageManager"),
        (re.compile(r"\bcorepack\s+prepare\s+\S+@\d"), "package-manager version hardcoded in corepack"),
        (re.compile(r"\bpip==\d"), "pip version hardcoded; use tools/requirements-pip.txt"),
        (re.compile(r"install\s+(--upgrade|-U)\s+pip\b"), "pip upgraded to latest; use tools/requirements-pip.txt"),
    ]

    def test_ci_reads_package_manager_pins(self):
        files = [f for f in tracked_files() if f.startswith(".github/workflows/") or f == "Makefile"]
        self.assertTrue(files)
        problems = []
        for f in files:
            for n, line in enumerate((ROOT / f).read_text(encoding="utf-8").splitlines(), 1):
                for pattern, why in self.HARDCODED:
                    if pattern.search(line):
                        problems.append(f"{f}:{n}: {why}")
        self.assertEqual(problems, [], "Static Policy Gate (H01 §5.4.6 item 1)")


class CodeOwnersTest(unittest.TestCase):
    """G01 §5.3.5: CODEOWNERS lists exactly the R2 paths of the Project Profile."""

    def test_codeowners_matches_profile_r2_paths(self):
        agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
        section = agents.split("### R2 paths", 1)[1].split("\n###", 1)[0]
        profile = {p.rstrip("/") for p in re.findall(r"`([^`]+)`", section) if p != ".github/CODEOWNERS"}
        owners = set()
        for line in (ROOT / ".github" / "CODEOWNERS").read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            path = re.split(r"(?<!\\)\s+", line)[0]
            self.assertNotEqual(path, "*", "Catch-all rule makes every path R2")
            owners.add(path.replace("\\ ", " ").strip("/"))
        self.assertEqual(owners, profile)


if __name__ == "__main__":
    unittest.main()
