"""Verify multi-platform agent shims and repo-local skills layout."""

from pathlib import Path
import re
import unittest

REPO_ROOT = Path(__file__).resolve().parents[2]


class TestAgentShimsAndSkills(unittest.TestCase):
    def test_canonical_agents_and_platform_shims(self) -> None:
        agents_md = REPO_ROOT / "AGENTS.md"
        self.assertTrue(agents_md.is_file(), "AGENTS.md must exist at repository root")

        for shim_name in ("CLAUDE.md", "GEMINI.md"):
            shim = REPO_ROOT / shim_name
            self.assertTrue(shim.is_file(), f"{shim_name} must exist at repository root")
            text = shim.read_text(encoding="utf-8")
            self.assertIn(
                "@AGENTS.md",
                text,
                f"{shim_name} must reference @AGENTS.md as single source of truth",
            )

    def test_agents_skills_and_claude_symlink(self) -> None:
        agents_skills = REPO_ROOT / ".agents" / "skills"
        claude_skills = REPO_ROOT / ".claude" / "skills"

        self.assertTrue(agents_skills.is_dir(), ".agents/skills directory must exist")
        self.assertTrue(
            claude_skills.is_symlink(),
            ".claude/skills must symlink to ../.agents/skills for single-source parity",
        )
        self.assertEqual(
            claude_skills.resolve(),
            agents_skills.resolve(),
            ".claude/skills symlink must resolve to .agents/skills",
        )

        skill_dirs = sorted(p for p in agents_skills.iterdir() if p.is_dir())
        self.assertGreater(len(skill_dirs), 0, "Expected at least one skill under .agents/skills/")

        for skill_dir in skill_dirs:
            skill_md = skill_dir / "SKILL.md"
            self.assertTrue(skill_md.is_file(), f"{skill_dir.name} is missing SKILL.md")
            raw = skill_md.read_text(encoding="utf-8")
            fm = re.match(r"^---\r?\n([\s\S]*?)\r?\n---", raw)
            self.assertIsNotNone(fm, f"{skill_dir.name}/SKILL.md must start with YAML frontmatter")
            body = fm.group(1)
            self.assertRegex(body, r"(?m)^name:\s*\S+", f"{skill_dir.name}/SKILL.md missing name")
            self.assertRegex(
                body, r"(?m)^description:\s*\S+", f"{skill_dir.name}/SKILL.md missing description"
            )


if __name__ == "__main__":
    unittest.main()
