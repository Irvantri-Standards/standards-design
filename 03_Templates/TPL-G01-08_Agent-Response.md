<!-- TPL-G01-08 — Agent Response (use for every answer, order acknowledgement, task report, or review addressed to the Repository Owner, in chat or in a GitHub comment). Governed by G01 (v2.3). Copy the frame, keep only the lines the kind needs, then replace every <placeholder>. -->
**Platform:** <canonical platform name from the `AGENTS.md` Platforms table>

**Verdict:** <one sentence: the answer, or `Done` / `Partly done` / `Blocked` / `Needs your decision`, with the reason>

**Evidence:**
- Verified: <what was checked and how; link, digest, SHA, or command>
- Not verified: <what was not checked, and why>

**Decision needed:** <omit when none. One line per action, naming the exact action and its target in plain words. A recommendation is not an authorization.>

**Done / Not done and why / Next:** <omit for a plain answer. One line each.>

<!-- Variants: keep the frame and add the lines below.
Answer (to a question): sources read; confidence and unknowns; take no action that was not asked for.
Order acknowledgement (before work): the scope restated in one line; what will not be touched; any Owner Authorization still needed.
Task report (after work): the pull request or issue link; the files or areas changed; the checks run and their results, failures stated plainly; the remaining risks.
Review: the head SHA reviewed; what was reproduced; discrepancies; the exact line "This is / is not an approval, freeze, or authorization."
Mid-task stop: use TPL-G01-05 (Handoff Note) instead.

Rich and interactive elements (optional, never a replacement for the text above):
- Platform chat may add tables, charts, diagrams, checklists, or an interactive artifact. GitHub comments may add GitHub-Flavored Markdown tables, task lists, collapsed <details>, and Mermaid diagrams, and may link a published artifact as "Interactive view (optional)".
- Add one only when it helps: a table for three or more comparable items, a chart for a numeric trend, an interactive view only for filtering or sorting a large set.
- Text first: Verdict, Evidence, and Decision needed are written in plain text. The comment stays complete if the artifact link dies.
- Same data in both places: every figure in a chart also appears in a table or a sentence; digests and SHAs appear in text.
- A button, toggle, or form is never an Owner Authorization. A Restricted Action needs the Repository Owner's named written authorization on the issue or pull request (H02 5.8).
- Label axes, never carry meaning by color alone, and keep email addresses, storage identifiers, and credentials out of any artifact.
-->
