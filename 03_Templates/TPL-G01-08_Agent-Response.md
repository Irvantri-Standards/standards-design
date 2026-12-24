<!-- TPL-G01-08 — Agent Response (use for every answer, order acknowledgement, task report, or review addressed to the Repository Owner, in chat or in a GitHub comment). Governed by G01 (v7.0). Copy the frame, keep only the lines the kind needs, then replace every <placeholder>. -->
**Platform:** <canonical platform name from the `AGENTS.md` Platforms table (attribution, not assignment)>

**Task:** <issue or task reference; omit when none>

**Verdict:** <one sentence: the answer, or the run outcome (`Done` / `Partly done` / `Blocked` / `Needs your decision`) with the reason; say whether the task stays open>

**Capability:** <only when starting work or blocked: the operation, how it was checked, and the limit; otherwise omit>

**Evidence:**
- Verified: <what was checked and how; link, digest, SHA, or command>
- Not verified: <what was not checked, and why>

**Decision needed:** <omit when none. One line per action, naming the exact action, its target in plain words, and your recommended option with a brief rationale. A recommendation is not an authorization.>

**Done / Not done and why / Next:** <omit for a plain answer. One line each. Identify delivered outputs and their repository-native or authorized fallback locations under Done; where external, record access requirements and relevant integrity references without exposing restricted identifiers. When blocked, name the operation and the missing capability, and say if another platform is needed.>

**Checkpoint:** <only for an unfinished stop: exact branch, SHA, pull request, patch, or artifact; associated issue/PR reference, retrievable location, access requirements and integrity reference where relevant, fallback limitation if repository delivery is unavailable>

**Next session:** <only at a completion boundary (after an issue, PR, or chain completes) or a Checkpoint: a ready-to-paste 1–2 line kickoff prompt naming AGENTS.md, the repository, and the next issue, PR, or checkpoint; otherwise omit>

<!-- Variants: keep the frame and add the lines below.
Answer (to a question): sources read; confidence and unknowns; take no action that was not asked for.
Order acknowledgement (before work): the scope restated in one line; what will not be touched; any Owner Authorization still needed.
Task report (after work): the pull request or issue link; the files or areas changed; the checks run and their results, failures stated plainly; the remaining risks; and Next session when a PR, issue, or chain completes.
Review: the head SHA reviewed; what was reproduced; discrepancies; the exact line "This is / is not an approval, freeze, or authorization."
Mid-task stop: this frame with Checkpoint and Next session; add TPL-G01-05 (Handoff Note) only where the state is complex.

With rich controls disabled, verify that the same inputs, results, evidence, limits, decisions and safe next operation remain available in text. No control grants authority.

Rich and interactive elements (proactive on capable chat surfaces; they replace the text above only under single delivery):
- Capable chat surfaces: proactively pair the plain-text response with a native visual or interactive view (comparison table, chart, diagram, checklist, or interactive explorer) when comparing options or items, presenting numeric data, explaining workflows or architecture, or reviewing multi-item status or findings.
- Reply screen (G01 5.5.10): on a chat surface where a reply-screen tool is connected, show it once with every response to the Repository Owner, including short answers and confirmations. A short answer uses only the fields it needs. If the tool is unavailable or fails, write the complete text.
- Inline vs. side-panel/standalone: use compact inline views for focused visuals, comparison tables, charts, or lightweight controls inside the conversation; use a side-panel or standalone artifact for multi-tab dashboards, large filterable datasets, or persistent reference views.
- Terminal/text-only surfaces and GitHub comments: fall back to self-contained plain text or GitHub-Flavored Markdown (GFM) tables, task lists, collapsed <details>, and Mermaid diagrams (no scripts); GitHub comments may link a published view as "Interactive view (optional)".
- Text first (the default): Verdict, Evidence, and Decision needed stay complete in plain text. The response or comment stays complete if the interactive view or link is absent.
- Single delivery (G01 5.5.10), only on a chat surface that the Project Profile lists: show the view with this complete frame, then write only a short message with the Verdict, any Decision needed (exact action and target), and any material risk or unverified item. Two sentences is the aim; completeness comes first. Write the complete text instead when the view is unavailable or fails, the response asks for more than one decision, H02 5.4.7 requires a warning, the surface is unlisted or unknown, or the Repository Owner asks for the text or reports no view. Never in a GitHub comment or pull request body.
- Same data in both places: every figure in a chart or interactive view also appears in a table or sentence (under single delivery, in the recoverable complete text); digests and SHAs appear in text.
- A button, toggle, form, or widget is never an Owner Authorization. A Restricted Action still requires the Repository Owner's named written authorization on the issue or pull request (H02 5.8).
- Label axes, never carry meaning by color alone, and keep email addresses, storage identifiers, and credentials out of any artifact.
-->
