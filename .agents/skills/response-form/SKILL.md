---
name: response-form
description: >-
  Write every answer, order acknowledgement, task report, or review addressed to
  the Repository Owner in the Agent Response form (G01 5.5.10, TPL-G01-08): canonical
  Platform name, Verdict, Evidence, Decision needed, and Done / Not done and why / Next,
  in a platform chat and in GitHub issue, PR, and review comments.
---

# Agent Response form (`G01 §5.5.10`, `TPL-G01-08`)

Use this whenever you reply to the Repository Owner or post a comment or PR body. Read `03_Templates/TPL-G01-08_Agent-Response.md` for the exact frame, then write:

1. **Platform:** the canonical name from the `AGENTS.md` Platforms table (optional context in parentheses); add **Task** when there is one.
2. **Verdict:** one sentence: the answer, or `Done` / `Partly done` / `Blocked` / `Needs your decision`, with the reason.
3. **Evidence:** what you verified and how (link, digest, SHA, command), and separately what you did not verify.
4. **Decision needed:** only when the Owner must act; one line per action, naming the exact action, its target, and your recommended option with a brief rationale. A recommendation is not an authorization.

When starting work or blocked, add **Capability** (operation, how checked, limit). Stop before an unsupported or unauthorized operation and add **Checkpoint** (exact branch, SHA, pull request, patch, or artifact) (`G01 §5.2.15`, `§5.2.16`).
5. **Done / Not done and why / Next:** for a task report.
6. **Next session:** only at a completion boundary (after an issue, PR, or chain completes) or a Checkpoint; a ready-to-paste 1–2 line kickoff prompt naming `AGENTS.md`, the repository, and the next issue, PR, or checkpoint.

Under Done or Checkpoint, give the repository location or permitted fallback. Include access requirements and relevant integrity references without exposing restricted identifiers (G01 §5.5.11).

Variants: an answer adds sources and unknowns; an acknowledgement restates the scope and what will not be touched; a task report links the PR, states check results (failures included), and adds **Next session** when a PR, issue, or chain completes; a review states the head SHA and says whether it is or is not an approval, freeze, or authorization. A mid-task stop uses this form with a Checkpoint and **Next session**; add a `TPL-G01-05` Handoff Note only where the state is complex.

Interactive UI guidance (`G01 §5.5.10`): on chat surfaces with native rich or interactive UI, proactively pair the plain-text response with a visual or interactive view when it helps:
- **Compact inline view:** comparisons of 3+ options or items, focused charts or architecture/workflow diagrams, or lightweight interactive status/finding summaries inside the conversation.
- **Side-panel / standalone view:** multi-tab dashboards, large filterable or sortable datasets, or persistent reference walkthroughs.
- **Plain-text only:** brief factual answers, single-step confirmations, terminal/non-UI surfaces, and GitHub issue/PR/review comments (use self-contained GFM tables, `<details>`, task lists, or Mermaid without scripts).

Keep `Verdict`, `Evidence`, and `Decision needed` complete in plain text, repeat every charted or interactive figure in text, and never treat a button, toggle, form, or widget as an Owner Authorization (`H02 §5.8`).

Pull request bodies are checked by `08_Tools/pr_body_check.py` (workflow `pr-body-check`): a canonical `Platform:`, a Status with all three fields, and a recorded self-re-review.

## Reply screen (decide for each reply)

The text reply is the record and is always written in full. Also show it as a screen only when the reply does at least one of these:

- asks the Owner to decide something;
- reports a finished or stopped task;
- compares several findings or options.

Do not show a screen for short answers, confirmations or ordinary talk. If the Owner asks to see one, show it. The screen only assists: it never runs, edits, merges or sends anything, and copying a reply authorizes nothing.

Pass the same content as the text reply. Use the command unless you know your app draws MCP Apps views. Many agent apps can call an MCP tool but show only its text, so calling the tool there shows the Owner no screen.

1. The command, when you can run one. Set `D` to `$STANDARDS_MCP_HOME`, or else `/opt/standards-mcp-94e385e`. Write the fields to a JSON file outside the repository, run `node "$D/node_modules/tsx/dist/cli.mjs" "$D/dev/respond.ts" reply.json --out reply.html`, then hand the Owner `reply.html` by your platform's way of attaching or opening a file. The step is not done until the file is handed over.
2. The MCP tool `standards_agent_response`, when you cannot run commands, or you know your app draws MCP Apps views.
3. Neither: send the text only.

Fields: `platform`, `verdict` {`state`: `answer`, `done`, `partly-done`, `blocked` or `needs-decision`; `text`}, and as needed `task`, `capability`, `verified`, `notVerified`, `decisions` (`question`, `options` of `label`, `reply`, `detail`, `recommended`), `done`, `notDone`, `next`, `checkpoint`, `nextSession`. The schema is `src/response.ts` in `standards-mcp`.
