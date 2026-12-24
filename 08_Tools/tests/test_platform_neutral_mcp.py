"""Verify platform-neutral MCP configuration and independent response guidance."""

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

    def test_active_instructions_have_no_screen_dependency(self) -> None:
        templates = (REPO_ROOT / "03_Templates").glob("TPL-G01-*")
        for path in [*(REPO_ROOT / rel for rel in CHECKED_FILES), *templates]:
            text = path.read_text(encoding="utf-8").lower()
            for token in ("standards_agent_response", "standards-mcp", "mcp.irvantri.blog",
                          "ui://irvantri/", "single delivery", "reply screen", "reply-screen"):
                self.assertNotIn(token, text, path.name)


if __name__ == "__main__":
    unittest.main()
