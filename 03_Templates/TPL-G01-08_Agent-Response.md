<!-- TPL-G01-08 — Agent Response (use for every answer, order acknowledgement, task report, or review addressed to the Repository Owner, in chat or in a GitHub comment). Governed by G01 (v4.3). Copy the frame, keep only the lines the kind needs, then replace every <placeholder>. -->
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

Rich and interactive elements (optional, never a replacement for the text above):
- Platform chat may add tables, charts, diagrams, checklists, or an interactive artifact. GitHub comments may add GitHub-Flavored Markdown tables, task lists, collapsed <details>, and Mermaid diagrams, and may link a published artifact as "Interactive view (optional)".
- Add one only when it helps: a table for three or more comparable items, a chart for a numeric trend, an interactive view only for filtering or sorting a large set.
- Text first: Verdict, Evidence, and Decision needed are written in plain text. The comment stays complete if the artifact link dies.
- Same data in both places: every figure in a chart also appears in a table or a sentence; digests and SHAs appear in text.
- A button, toggle, or form is never an Owner Authorization. A Restricted Action needs the Repository Owner's named written authorization on the issue or pull request (H02 5.8).
- Label axes, never carry meaning by color alone, and keep email addresses, storage identifiers, and credentials out of any artifact.
-->
