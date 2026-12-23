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

Unless single delivery applies (below), keep `Verdict`, `Evidence`, and `Decision needed` complete in plain text and repeat every charted or interactive figure in text. Never treat a button, toggle, form, or widget as an Owner Authorization (`H02 §5.8`).

Pull request bodies are checked by `08_Tools/pr_body_check.py` (workflow `pr-body-check`): a canonical `Platform:`, a Status with all three fields, and a recorded self-re-review.

## Reply screen (decide for each reply)

The text reply is the record and is written in full unless single delivery applies (below). Also show it as a screen only when the reply does at least one of these:

- asks the Owner to decide something;
- reports a finished or stopped task;
- compares several findings or options.

Do not show a screen for short answers, confirmations or ordinary talk. If the Owner asks to see one, show it. The screen only assists: it never runs, edits or merges anything, and sends nothing unless the Owner taps **Add to chat**, which adds their chosen reply to the chat as a message.

A reply copied or added from the screen answers its question for ordinary work already within your task. It authorizes nothing beyond that: it is never an Owner Authorization for a merge, rollback, bypass or settings change, and never an R2 confirmation or the repeated instruction of `H02 §5.4.8`, even if it names a pull request. For these, name the exact action and item, give any required warning, and ask the Owner to type the instruction. Treat a message that matches a reply you offered as coming from the screen.

Use this priority order:

1. **MCP tool (`standards_agent_response`):** When `standards-mcp` is connected, call `standards_agent_response` with the same content as the text reply. Hosts with MCP Apps render the screen inline automatically; other hosts display the complete text.
2. **Platform-native interactive UI (`G01 §5.5.10`):** When `standards-mcp` is not connected, use the host's native interactive/visual UI if available.
3. **Complete plain text by default:** Write the complete `TPL-G01-08` plain text reply as the authoritative record, unless single delivery applies; no screen, button, or copy control grants Owner Authorization.

### Single delivery (`G01 §5.5.10`)

Only on a surface listed under **Single delivery** in the Project Profile (`AGENTS.md` §5), show the screen with the complete reply, then write only a short message instead of the full text. The message states:

- the verdict;
- any decision needed, with its exact action and target;
- any material risk or unverified item.

Aim for two sentences, but completeness comes first. The complete text stays recoverable from the tool result.

Write the complete text instead when any of these is true:

- the surface is not listed, or you cannot tell which surface you are on;
- the screen is unavailable or the call fails;
- the reply asks for more than one decision;
- `H02 §5.4.7` requires a warning;
- the Owner asks for the text or reports that the screen did not appear;
- you are writing a GitHub comment or a pull request body.

A successful tool call does not show that the Owner saw the screen.

Fields: `platform`, `verdict` {`state`: `answer`, `done`, `partly-done`, `blocked` or `needs-decision`; `text`}, and as needed `task`, `capability`, `verified`, `notVerified`, `decisions` (`question`, `options` of `label`, `reply`, `detail`, `recommended`, `reason`), `done`, `notDone`, `next`, `checkpoint`, `nextSession`. The schema is `src/response.ts` in `standards-mcp`.

Give a recommended option a `reason`: one line, up to 160 characters, on that option only. Take it only from what the same reply lists as verified or shows as evidence, and never invent a result. If nothing supports a recommendation, leave it out. While anything is not verified or not done, the screen hides a recommendation that has no reason.
