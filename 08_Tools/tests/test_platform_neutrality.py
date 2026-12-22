"""Phase 2 contract examples. No live repository scanner or CI activation."""

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FIXTURES = Path(__file__).parent / "fixtures" / "platform_neutrality.json"


def classify(scope: str, text: str) -> str:
    """Small test oracle for the six synthetic excerpts, never a policy engine."""
    if scope == "shared":
        if re.search(r"\.mcp\.json|/opt/|/home/|\$\(VENV\)/bin/|\bsha256sum\b", text):
            return "blocking"
    elif scope == "runner":
        if "/tmp/" in text:
            return "review"
    elif scope == "message":
        if "Gemini" in text:
            return "review"
    elif scope not in {"informative", "adapter"}:
        raise ValueError(scope)
    return "allow"


class NeutralityExamples(unittest.TestCase):
    def test_audit_examples_and_controls(self) -> None:
        cases = json.loads(FIXTURES.read_text(encoding="utf-8"))
        self.assertEqual([c["id"] for c in cases], [f"PN-{n:02}" for n in range(1, 7)])
        for case in cases:
            with self.subTest(case=case["id"]):
                self.assertRegex(case["source"], r"/blob/[0-9a-f]{40}/.+#L[0-9]+$")
                standard = self.standard(case["criterion"].split("-")[0])
                self.assertIn("| `" + case["criterion"] + "` |", standard)
                for key in ("sample", "control"):
                    item = case[key]
                    result = classify(item["scope"], item["text"])
                    self.assertEqual(result, item["expected"])
                    self.assertEqual(result == "allow", key == "control")

    @staticmethod
    def standard(code: str) -> str:
        path, = (ROOT / "01_Standards").glob(f"*/{code}_*.md")
        return path.read_text(encoding="utf-8")

    def test_criteria_cover_amendments(self) -> None:
        for code, section, start, end, first, last in (
            ("A01", "5.3", 6, 10, 12, 13),
            ("G01", "5.12", 1, 8, 14, 17),
            ("H01", "5.10", 1, 6, 11, 13),
        ):
            doc = self.standard(code)
            requirements, rest = doc.split("\n## 6.", 1)
            criteria = rest.split("\n## 7.", 1)[0]
            for n in range(start, end + 1):
                clause = f"{section}.{n}"
                self.assertEqual(requirements.count(f"**{clause}**"), 1, clause)
            for n in range(first, last + 1):
                self.assertEqual(criteria.count(f"| `{code}-C{n}` |"), 1)
            self.assertIn(f"`{section}.{start}`", criteria)
            self.assertIn(f"`{section}.{end}`", criteria)

    def test_modes_and_failure_contract(self) -> None:
        doc = self.standard("H01")
        pilot = doc.split("**5.10.2**")[1].split("**5.10.3**")[0]
        self.assertIn("without changing existing gate outcomes", pilot)
        self.assertIn("SHALL NOT serve as a conformance pass", pilot)
        enforcing = doc.split("**5.10.5**")[1].split("**5.10.6**")[0]
        for condition in ("blocking finding", "expired waiver", "invalid profile",
                          "unsupported policy version", "incomplete required coverage",
                          "absent report", "checker error"):
            self.assertIn(condition, enforcing)
        self.assertIn("SHALL NOT suppress a finding", enforcing)
