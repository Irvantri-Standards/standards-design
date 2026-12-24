"""Verify multi-platform agent shims and repo-local skills layout."""

import re
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import sync_skills as ss

REPO_ROOT = Path(__file__).resolve().parents[2]


class TestAgentShimsAndSkills(unittest.TestCase):
    def test_canonical_agents_and_platform_shims(self) -> None:
        agents_md = REPO_ROOT / "AGENTS.md"
        self.assertTrue(agents_md.is_file(), "AGENTS.md must exist at repository root")

        for shim_name in ("CLAUDE.md", "GEMINI.md"):
            shim = REPO_ROOT / shim_name
            self.assertTrue(shim.is_file(), f"{shim_name} must exist at repository root")
            text = shim.read_text(encoding="utf-8")
            self.assertEqual(text.strip().splitlines()[0], "@AGENTS.md")
            self.assertLessEqual(len(text.strip().splitlines()), 3)

    def test_governance_profile(self) -> None:
        agents = (REPO_ROOT / "AGENTS.md").read_text(encoding="utf-8")
        profile = agents.split("### Conformance", 1)[1]
        index = (REPO_ROOT / "Library-Index.md").read_text(encoding="utf-8")
        for standard in ("G01", "G03", "H01", "H02"):
            row = next(line for line in index.splitlines() if line.startswith(f"| `{standard}` |"))
            version = row.split("|")[4].strip().strip("`")
            self.assertIn(f"{standard} ({version})", profile)
        for field in ("Project Profile", "Active waivers", "G01 §5.10", "TPL-G01-08", "make check"):
            self.assertIn(field, agents)
        for row in agents.splitlines():
            if row.startswith("| Codex"):
                self.assertIn("Historical only", row)

    def test_context_window_policy_alignment(self) -> None:
        agents = (REPO_ROOT / "AGENTS.md").read_text(encoding="utf-8")
        tpl_agents = (
            REPO_ROOT / "03_Templates" / "TPL-G01-01_Agents-Playbook-Skeleton.md"
        ).read_text(encoding="utf-8")
        tpl_chat = (
            REPO_ROOT / "03_Templates" / "TPL-G01-07_Chat-Platform-Instruction.txt"
        ).read_text(encoding="utf-8")

        for label, text in (
            ("AGENTS.md", agents),
            ("TPL-G01-01", tpl_agents),
            ("TPL-G01-07", tpl_chat),
        ):
            self.assertIn("5.10", text, f"{label} must reference G01 §5.10")
            self.assertIn("90%", text, f"{label} must state the 90% Checkpoint safety net")
            self.assertIn("H02 §5.4.2", text, f"{label} must preserve H02 §5.4.2 session boundary")
            self.assertNotIn(
                "cap the window well below",
                text.lower(),
                f"{label} must not prescribe a sub-ceiling context cap (G01 §5.10.2)",
            )

    def test_g01_c13_separates_guidance_and_config_prohibition(self) -> None:
        g01 = (
            REPO_ROOT
            / "01_Standards"
            / "G_Processes-and-Delivery"
            / "G01_Change-Workflow-and-Roles.md"
        ).read_text(encoding="utf-8")
        c13_line = next(line for line in g01.splitlines() if line.startswith("| `G01-C13` |"))
        self.assertNotIn(
            "and repository configuration include",
            c13_line,
            "G01-C13 must not require repository configuration files to carry prose guidance",
        )
        self.assertIn(
            "(`5.10.6`); `AGENTS.md`, `TPL-G01-07` entries, and repository configuration prescribe no",
            c13_line,
        )

    def test_response_form_recommendations_and_next_session(self) -> None:
        tpl_response = (
            REPO_ROOT / "03_Templates" / "TPL-G01-08_Agent-Response.md"
        ).read_text(encoding="utf-8")
        skill_response = (
            REPO_ROOT / ".agents" / "skills" / "response-form" / "SKILL.md"
        ).read_text(encoding="utf-8")
        agents = (REPO_ROOT / "AGENTS.md").read_text(encoding="utf-8")
        tpl_agents = (
            REPO_ROOT / "03_Templates" / "TPL-G01-01_Agents-Playbook-Skeleton.md"
        ).read_text(encoding="utf-8")
        tpl_chat = (
            REPO_ROOT / "03_Templates" / "TPL-G01-07_Chat-Platform-Instruction.txt"
        ).read_text(encoding="utf-8")

        for label, text in (
            ("TPL-G01-08", tpl_response),
            ("response-form SKILL.md", skill_response),
            ("AGENTS.md", agents),
            ("TPL-G01-01", tpl_agents),
            ("TPL-G01-07", tpl_chat),
        ):
            self.assertIn("TPL-G01-08", text, f"{label} must reference TPL-G01-08")
            self.assertIn(
                "recommend",
                text.lower(),
                f"{label} must require a recommendation for each Decision needed",
            )
            self.assertIn(
                "Next session",
                text,
                f"{label} must include conditional Next session kickoff guidance",
            )

        for label, text in (
            ("TPL-G01-08", tpl_response),
            ("response-form SKILL.md", skill_response),
        ):
            self.assertIn(
                "**Next session:**",
                text,
                f"{label} must define the **Next session:** field",
            )
            self.assertIn(
                "A recommendation is not an authorization",
                text,
                f"{label} must preserve that a recommendation is not an authorization",
            )

    def test_proactive_interactive_ui_alignment(self) -> None:
        g01 = (
            REPO_ROOT
            / "01_Standards"
            / "G_Processes-and-Delivery"
            / "G01_Change-Workflow-and-Roles.md"
        ).read_text(encoding="utf-8")
        tpl_response = (
            REPO_ROOT / "03_Templates" / "TPL-G01-08_Agent-Response.md"
        ).read_text(encoding="utf-8")
        skill_response = (
            REPO_ROOT / ".agents" / "skills" / "response-form" / "SKILL.md"
        ).read_text(encoding="utf-8")
        agents = (REPO_ROOT / "AGENTS.md").read_text(encoding="utf-8")
        tpl_agents = (
            REPO_ROOT / "03_Templates" / "TPL-G01-01_Agents-Playbook-Skeleton.md"
        ).read_text(encoding="utf-8")
        tpl_chat = (
            REPO_ROOT / "03_Templates" / "TPL-G01-07_Chat-Platform-Instruction.txt"
        ).read_text(encoding="utf-8")
        pub05 = (
            REPO_ROOT / "04_Publications" / "PUB-05_AI-Assisted-Development-Adoption-Guide.md"
        ).read_text(encoding="utf-8")

        clause_5_5_10 = g01.split("**5.5.10**", 1)[1].split("**5.5.11**", 1)[0]
        self.assertIn("SHOULD", clause_5_5_10, "G01 §5.5.10 must use SHOULD for native interactive UI")
        self.assertIn("plain text", clause_5_5_10, "G01 §5.5.10 must preserve plain-text completeness")
        self.assertIn("GFM", clause_5_5_10, "G01 §5.5.10 must preserve self-contained GFM on GitHub")
        self.assertIn("SHALL NOT count as an Owner Authorization", clause_5_5_10)
        for brand in ("Antigravity", "Claude", "ChatGPT", "MCP"):
            self.assertNotIn(
                brand,
                clause_5_5_10,
                f"G01 §5.5.10 must stay platform-neutral (found {brand})",
            )

        # Complete text is the default; single delivery is a bounded exception (#344).
        default, _, exception = clause_5_5_10.partition("As an exception,")
        self.assertIn("the response stays complete without the interactive view", default)
        self.assertNotIn("single delivery", default)
        # The reply screen goes with every chat response, short answers included (#362).
        for phrase in (
            "SHALL show that view once with every Agent Response to the Repository Owner",
            "including short answers and confirmations",
            "Where that tool is unavailable or fails, the agent SHALL write the complete plain-text response",
        ):
            self.assertIn(phrase, default)
        for label, text in (
            ("TPL-G01-08", tpl_response),
            ("response-form SKILL.md", skill_response),
            ("AGENTS.md", agents),
            ("TPL-G01-01", tpl_agents),
            ("TPL-G01-07", tpl_chat),
        ):
            self.assertIn("including short answers and confirmations", text, f"{label} must cover every reply")
            for old_rule in ("not short answers", "not for short answers", "Omit extra views"):
                self.assertNotIn(old_rule, text, f"{label} must not exempt short answers")
        exception = exception.split("> **Informative Note:**", 1)[0]
        for condition in (
            "that the Project Profile lists",
            "carries the complete `TPL-G01-08` content",
            "SHALL state the Verdict, any Decision needed with its exact action and target",
            "SHALL remain recoverable in the conversation without the view",
            "has passed a recorded trial",
            "SHALL NOT be treated as qualified",
            "SHALL be removed from the list",
            "the view is unavailable or fails",
            "more than one decision",
            "`H02 §5.4.7` requires a warning",
            "reports that the view did not appear",
        ):
            self.assertIn(condition, exception, f"single delivery must keep the condition: {condition}")

        for label, text in (
            ("TPL-G01-08", tpl_response),
            ("response-form SKILL.md", skill_response),
            ("AGENTS.md", agents),
            ("TPL-G01-01", tpl_agents),
            ("TPL-G01-07", tpl_chat),
        ):
            self.assertIn("single delivery", text.lower(), f"{label} must name the single-delivery exception")

        for label, text in (
            ("TPL-G01-08", tpl_response),
            ("response-form SKILL.md", skill_response),
            ("AGENTS.md", agents),
            ("TPL-G01-01", tpl_agents),
            ("TPL-G01-07", tpl_chat),
        ):
            lowered = text.lower()
            self.assertIn(
                "proactively pair",
                lowered,
                f"{label} must state proactive pairing of native interactive UI on capable chat surfaces",
            )
            self.assertIn(
                "gfm",
                lowered,
                f"{label} must preserve self-contained GFM for GitHub comments",
            )
            self.assertIn(
                "authorization",
                lowered,
                f"{label} must preserve that interactive controls are never an Owner Authorization",
            )

        for label, text in (
            ("TPL-G01-08", tpl_response),
            ("response-form SKILL.md", skill_response),
        ):
            lowered = text.lower()
            self.assertIn("inline", lowered, f"{label} must describe compact inline views")
            self.assertIn("side-panel", lowered, f"{label} must describe side-panel/standalone views")
            self.assertIn("terminal", lowered, f"{label} must describe terminal/non-UI fallback")

        for term in ("Antigravity", "/generative_ui", "MCP", "Claude", "Artifacts", "ChatGPT"):
            self.assertIn(term, pub05, f"PUB-05 must map {term} in informative platform guidance")

    def test_governing_template_pins(self) -> None:
        index = (REPO_ROOT / "Library-Index.md").read_text(encoding="utf-8")
        for code, version, count in (("G01", "7.0", 11), ("H01", "3.0", 2)):
            standard, = (REPO_ROOT / "01_Standards").glob(f"*/{code}_*.md")
            section = standard.read_text(encoding="utf-8").split("\n## 7.", 1)[1].split("\n## 8.", 1)[0]
            pin = f"{code} (v{version})"
            for i in range(1, count + 1):
                name = f"TPL-{code}-{i:02d}"
                with self.subTest(template=name):
                    matches = list((REPO_ROOT / "03_Templates").glob(f"{name}_*"))
                    self.assertEqual(len(matches), 1)
                    header, = (line for line in matches[0].read_text(encoding="utf-8").splitlines()
                               if name + " —" in line)
                    self.assertEqual(re.findall(r"[GH]01 \(v\d+\.\d+\)", header), [pin])
                    for table in (index, section):
                        row, = (line for line in table.splitlines() if line.startswith(f"| `{name}` |"))
                        self.assertIn(f"| `{pin}` |", row)
                        self.assertIn(matches[0].relative_to(REPO_ROOT).as_posix(), row)

    def test_single_delivery_lists_only_trialled_platforms(self) -> None:
        agents = (REPO_ROOT / "AGENTS.md").read_text(encoding="utf-8")
        profile = agents.split("## 5. Project Profile", 1)[1]
        rule, = (line for line in profile.splitlines() if line.startswith("- **Single delivery"))
        listed, excluded = rule.split("All others keep full text", 1)
        for platform in ("`Claude (Code / Web)`", "`ChatGPT (Web)`"):
            self.assertIn(platform, listed)
        for platform in (
            "`Antigravity`",
            "`ChatGPT (Codex)`",
            "`ChatGPT (Work)`",
            "Claude Code local CLI",
            "cannot identify",
        ):
            self.assertNotIn(platform, listed)
            self.assertIn(platform, excluded)
        self.assertRegex(listed, r"standards-mcp/blob/[0-9a-f]{40}/docs/host-check\.md")
        self.assertIn("only a new recorded trial restores it", excluded)

    def test_agents_md_g01_conformance_and_no_status_files(self) -> None:
        agents_text = (REPO_ROOT / "AGENTS.md").read_text(encoding="utf-8")
        lines = agents_text.splitlines()
        self.assertLessEqual(
            len(lines),
            150,
            f"AGENTS.md must stay <= 150 lines per G01 §5.8.1 (got {len(lines)})",
        )
        self.assertLessEqual(
            len(agents_text),
            24_000,
            f"AGENTS.md must stay <= 24,000 characters per G01 §5.8.1 (got {len(agents_text)})",
        )
        self.assertIn("| Rule | Why | Enforced by |", agents_text)
        self.assertIn("### Conformance", agents_text)

        for forbidden in ("HANDOFF.md", "DECISIONS.md"):
            self.assertFalse(
                (REPO_ROOT / forbidden).exists(),
                f"{forbidden} must not exist per G01 §5.8.10",
            )

    def test_gemini_block_states_the_r2_rule(self) -> None:
        agents = (REPO_ROOT / "AGENTS.md").read_text(encoding="utf-8")
        block = agents.split("**Gemini (Task)**", 1)[1].split("```", 2)[1]
        rule = next(line for line in block.splitlines() if line.startswith("- R2:"))
        for phrase in (
            "Owner writes the confirmation", "even by number", "first warn", "show the change and risk",
            "only when they instruct you again in chat", "unchanged action and item",
            "Quote both instructions with times and platform", "§5.8.7",
        ):
            self.assertIn(phrase, rule)

    def test_release_gate_skill_covers_publications_and_major_audit(self) -> None:
        skill = (REPO_ROOT / ".agents/skills/standards-release-gate/SKILL.md").read_text(encoding="utf-8")
        publications = sorted(p.name[:6] for p in (REPO_ROOT / "04_Publications").glob("PUB-*"))
        self.assertIn(f"(`{publications[0]}`–`{publications[-1]}`)", skill)
        audit = skill.split("## 6. Audit Issue after a `MAJOR` Release", 1)[1]
        self.assertIn("in the same session", audit)
        self.assertIn("within 15 business days", audit)
        self.assertIn("the start date", audit)

    def test_agents_skills_and_claude_mirror(self) -> None:
        agents_skills = REPO_ROOT / ".agents" / "skills"
        claude_skills = REPO_ROOT / ".claude" / "skills"

        self.assertTrue(agents_skills.is_dir(), ".agents/skills directory must exist")
        self.assertFalse(
            claude_skills.is_symlink(),
            ".claude/skills must be a real directory mirror, not a symlink (G01 §5.8.7)",
        )
        self.assertTrue(
            claude_skills.is_dir(),
            ".claude/skills directory must exist as a mirror of .agents/skills",
        )

        skill_dirs = sorted(p for p in agents_skills.iterdir() if p.is_dir())
        self.assertGreater(len(skill_dirs), 0, "Expected at least one skill under .agents/skills/")

        agents_files = {
            p.relative_to(agents_skills).as_posix(): p.read_bytes().replace(b"\r\n", b"\n")
            for p in agents_skills.rglob("*")
            if p.is_file()
        }
        claude_files = {
            p.relative_to(claude_skills).as_posix(): p.read_bytes().replace(b"\r\n", b"\n")
            for p in claude_skills.rglob("*")
            if p.is_file()
        }
        self.assertEqual(
            agents_files,
            claude_files,
            ".claude/skills must stay byte-identical (normalized LF) to .agents/skills",
        )

        for skill_dir in skill_dirs:
            skill_md = skill_dir / "SKILL.md"
            self.assertTrue(skill_md.is_file(), f"{skill_dir.name} is missing SKILL.md")
            raw = skill_md.read_text(encoding="utf-8")
            fm = re.match(r"^---\r?\n([\s\S]*?)\r?\n---", raw)
            self.assertIsNotNone(fm, f"{skill_dir.name}/SKILL.md must start with YAML frontmatter")
            assert fm is not None
            body = fm.group(1)
            self.assertRegex(body, r"(?m)^name:\s*\S+", f"{skill_dir.name}/SKILL.md missing name")
            self.assertRegex(
                body, r"(?m)^description:\s*\S+", f"{skill_dir.name}/SKILL.md missing description"
            )

    def test_sync_skills_roundtrip_and_drift_detection(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src = root / ".agents" / "skills"
            dst = root / ".claude" / "skills"
            (src / "demo").mkdir(parents=True)
            (src / "demo" / "SKILL.md").write_text("---\nname: demo\ndescription: x\n---\n", encoding="utf-8", newline="\n")

            self.assertEqual(ss.sync_skills(src, dst), 1)
            self.assertEqual(ss.diff_skill_trees(src, dst), [])

            (dst / "demo" / "SKILL.md").write_text("stale", encoding="utf-8", newline="\n")
            (dst / "extra.txt").write_text("extra", encoding="utf-8", newline="\n")
            problems = ss.diff_skill_trees(src, dst)
            self.assertEqual(len(problems), 2)

            ss.sync_skills(src, dst)
            self.assertEqual(ss.diff_skill_trees(src, dst), [])


if __name__ == "__main__":
    unittest.main()
