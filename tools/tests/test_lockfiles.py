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

EXACT_SEMVER = r"\d+\.\d+\.\d+"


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
        self.assertRegex(reqs[0], rf"^pip=={EXACT_SEMVER} ")
        self.assertIn("--hash=sha256:", reqs[0])

    def test_lockfile_pins_every_requirement_with_hashes(self):
        reqs = list(requirement_blocks(ROOT / "tools" / "requirements.txt"))
        self.assertTrue(reqs)
        for req in reqs:
            self.assertRegex(req, rf"^[A-Za-z0-9_.\-]+=={EXACT_SEMVER} ", req)
            self.assertIn("--hash=sha256:", req, req)


if __name__ == "__main__":
    unittest.main()
