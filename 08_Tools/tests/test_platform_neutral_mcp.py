"""Verify platform-neutral MCP configuration and response-form priority order (#294)."""

import re
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]

FORBIDDEN_STRINGS = (
    "/opt/standards-mcp",
    "$STANDARDS_MCP_HOME",
    ".mcp.json",
    "dev/respond.ts",
)

CHECKED_FILES = (
    Path("AGENTS.md"),
    Path(".agents/skills/response-form/SKILL.md"),
    Path(".claude/skills/response-form/SKILL.md"),
)


class TestPlatformNeutralMcp(unittest.TestCase):
    def test_no_vendor_mcp_json_at_repo_root(self) -> None:
        self.assertFalse(
            (REPO_ROOT / ".mcp.json").exists(),
            ".mcp.json must not exist at repository root (#294)",
        )

    def test_no_hardcoded_mcp_paths_or_vendor_config_refs(self) -> None:
        for rel_path in CHECKED_FILES:
            text = (REPO_ROOT / rel_path).read_text(encoding="utf-8")
            for forbidden in FORBIDDEN_STRINGS:
                self.assertNotIn(
                    forbidden,
                    text,
                    f"{rel_path.as_posix()} must not contain {forbidden!r}",
                )

    def test_response_form_platform_neutral_priority_order(self) -> None:
        skill_path = REPO_ROOT / ".agents/skills/response-form/SKILL.md"
        text = skill_path.read_text(encoding="utf-8")

        heading = "## Reply screen (every reply in chat)"
        self.assertIn(heading, text)
        section = text.split(heading, 1)[1]

        step1_match = re.search(r"(?m)^1\.\s+(.+)$", section)
        step2_match = re.search(r"(?m)^2\.\s+(.+)$", section)
        step3_match = re.search(r"(?m)^3\.\s+(.+)$", section)

        self.assertIsNotNone(step1_match, "Reply screen section must define step 1")
        self.assertIsNotNone(step2_match, "Reply screen section must define step 2")
        self.assertIsNotNone(step3_match, "Reply screen section must define step 3")
        assert step1_match is not None
        assert step2_match is not None
        assert step3_match is not None

        self.assertLess(step1_match.start(), step2_match.start())
        self.assertLess(step2_match.start(), step3_match.start())

        step1 = step1_match.group(1)
        step2 = step2_match.group(1)
        step3 = step3_match.group(1)

        # (1) standards_agent_response MCP tool when connected
        self.assertIn("standards_agent_response", step1)
        self.assertIn("connected", step1.lower())
        self.assertIn("once per reply", step1.lower())

        # (2) platform-native interactive UI (G01 §5.5.10)
        self.assertIn("G01 §5.5.10", step2)
        self.assertIn("native", step2.lower())
        self.assertIn("interactive", step2.lower())

        # (3) complete TPL-G01-08 plain text by default (authoritative record) and no authorization via controls
        self.assertIn("TPL-G01-08", step3)
        self.assertIn("complete plain text by default", step3.lower())
        self.assertIn("unless single delivery applies", step3.lower())
        self.assertIn("authoritative record", step3.lower())
        self.assertIn("authorization", step3.lower())

        # The exception applies only to listed surfaces and names every fallback to complete text (#344)
        single = section.split("### Single delivery (`G01 §5.5.10`)", 1)[1].lower()
        for phrase in (
            "only on a surface listed under **single delivery** in the project profile",
            "exact action and target",
            "write the complete text instead",
            "not listed, or you cannot tell",
            "unavailable or the call fails",
            "more than one decision",
            "`h02 §5.4.7` requires a warning",
            "did not appear",
            "github comment or a pull request body",
        ):
            self.assertIn(phrase, single)

        # Screen only assists; copying/controls never authorize
        self.assertIn("authorizes nothing", section.lower())
        self.assertIn("sends nothing unless the owner taps **add to chat**", section.lower())
        self.assertIn("never an owner authorization for a merge", section.lower())
        self.assertIn("never invent a result", section.lower())
        self.assertIn("src/response.ts", section)


if __name__ == "__main__":
    unittest.main()
