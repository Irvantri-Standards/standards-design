"""Documentation drift guard (issue #216): repository paths cited in the contributor docs must exist.

`08_Tools/README.md`, `07_Documentation/README.md`, `CONTRIBUTING.md`, `README.md`, and `AGENTS.md` name files and
folders in backticks. When a file is retired but its description stays (as happened with the retired HTML templates),
no other check notices. A path is checked when it starts with a library or tooling folder and contains no placeholder text."""
from __future__ import annotations

import glob
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOCS = ("08_Tools/README.md", "07_Documentation/README.md", "CONTRIBUTING.md", "README.md", "AGENTS.md")
PREFIXES = ("01_Standards/", "02_Assets/", "03_Templates/", "04_Publications/", "05_Records/", "06_Dependencies/",
            "07_Documentation/", "08_Tools/", ".github/", ".agents/", ".claude/")
PLACEHOLDER = re.compile(r"[<>\[\]{}$…]|\.\.\.|\b0x|REC-[A-Z]\d\d-0xx|\s")


def cited_paths(text: str) -> list[str]:
    found = []
    for token in re.findall(r"`([^`\n]+)`", text):
        token = token.strip().rstrip(".,;:")
        if token.startswith(PREFIXES) and not PLACEHOLDER.search(token):
            found.append(token)
    return found


class DocsPathsTest(unittest.TestCase):
    def test_every_cited_repository_path_exists(self) -> None:
        missing = []
        for doc in DOCS:
            for token in cited_paths((ROOT / doc).read_text(encoding="utf-8")):
                if not (glob.glob(str(ROOT / token)) or (ROOT / token).exists()):
                    missing.append(f"{doc}: {token}")
        self.assertEqual(missing, [], "paths cited in the docs that do not exist")

    def test_the_guard_notices_a_retired_path(self) -> None:
        sample = "see `03_Templates/TPL-E01-06_Formal-Document-Master.html` and `08_Tools/e2e/` and `08_Tools/<x>.py`"
        self.assertEqual(cited_paths(sample), ["03_Templates/TPL-E01-06_Formal-Document-Master.html", "08_Tools/e2e/"])
        self.assertFalse((ROOT / "03_Templates/TPL-E01-06_Formal-Document-Master.html").exists())


if __name__ == "__main__":
    unittest.main()
