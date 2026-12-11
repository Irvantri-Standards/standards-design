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

1. **Platform:** the canonical name from the `AGENTS.md` Platforms table (optional context in parentheses).
2. **Verdict:** one sentence: the answer, or `Done` / `Partly done` / `Blocked` / `Needs your decision`, with the reason.
3. **Evidence:** what you verified and how (link, digest, SHA, command), and separately what you did not verify.
4. **Decision needed:** only when the Owner must act; one line per action, naming the exact action and its target. A recommendation is not an authorization.
5. **Done / Not done and why / Next:** for a task report.

Variants: an answer adds sources and unknowns; an acknowledgement restates the scope and what will not be touched; a task report links the PR and states check results, failures included; a review states the head SHA and says whether it is or is not an approval, freeze, or authorization. Stopping mid-task uses the `TPL-G01-05` Handoff Note instead.

Tables, charts, diagrams, or an interactive view are optional extras. Keep the Verdict, Evidence, and Decision needed in plain text, repeat every charted figure in text, and never treat a button or form as an Owner Authorization (`H02 §5.8`).

Pull request bodies are checked by `tools/pr_body_check.py` (workflow `pr-body-check`): a canonical `Platform:`, a Status with all three fields, and a recorded self-re-review.
