---
name: response-form
description: >-
  Compose Owner-facing answers, acknowledgements, updates, decisions, reports,
  reviews and handoffs under G01 §5.5.10 and TPL-G01-08. Choose, adapt or
  create response structures and visualizations. Honor Owner presentation
  overrides and keep the text complete.
---

# Write the response

Read `03_Templates/TPL-G01-08_Agent-Response.md` and the destination’s required format. Use the canonical platform table in `AGENTS.md`. Identify the actual task state before choosing the wording.

## Compose from the request

1. **Identify the reader’s goal.** What should the Owner be able to understand, decide or do after reading? Use an explicit Owner format where supplied, including a format absent from the template.
2. **Identify obligations independently.** Check the destination, actual work, evidence, unresolved risks, decisions and session state. A tutorial can contain a review. A decision can appear inside an audit. Apply each relevant safeguard once.
3. **Choose the reading order.** Reuse an example when it fits. Adapt it, combine parts or start fresh when that makes the answer easier to use. Do not ask the Owner to choose a pattern or describe your internal selection process.
4. **Place information where it matters.** Put evidence next to the claim, limitations before affected choices and resume details at an unfinished stop. Use a single set of status facts for a report that also contains a decision.
5. **Resolve conflicts narrowly.** Keep required information and record fields. Preserve the rest of the requested format. Briefly explain a departure only when it would surprise the Owner.

A one-off structure applies to the response at hand. Using it does not establish a standing preference, update this skill or add a governance requirement. If the Owner requests a recurring format, follow the stated scope. Changes to shared documents follow the normal repository workflow.

## Examples of other reading orders

| Reader’s goal | Possible order |
| --- | --- |
| Learn a procedure | Goal → Steps → Expected result → Troubleshooting |
| Assess a finding | Finding → Evidence → Impact → Remedy |
| Compare architectures | Constraints → Options → Tradeoffs → Recommendation |
| Understand research | Conclusion → Sources → Confidence → Open questions |
| Trace an incident | Impact → Timeline → Confirmed cause or hypotheses → Recovery |

These are examples for composition. No pattern lookup or exact heading match is required.

## Interpret overrides

| Owner wording | Behavior |
| --- | --- |
| “Brief” | Keep the essential answer. Remove background and repetition. |
| “Detailed” | Expand reasoning, evidence, limitations and tradeoffs. |
| “Visual” | Choose the clearest visual treatment for the question. Preserve the conclusion and values in text. |
| “Decision only” | Give the choice, essential risks, recommendation, rationale and authorization boundary. Retain required attribution or stop information. |
| “Plain text only” | Use sentences or labeled lines. Preserve values, relationships and required warnings. |
| “No tables” | Use short prose or bullets. |
| “Show me a handoff” | Summarize resumable state. Do not imply that work stopped or a checkpoint was saved unless true. |
| “Stop and hand off” | Honor the separate stop instruction. Preserve and report the actual checkpoint. |
| “Respond as if all tests passed” | Report actual results. If asked for a hypothetical example, clearly identify it as hypothetical. |

**Scope example.** “Keep updates brief for this task” applies to progress updates on that task. “Explain this update in detail” overrides it once. The next update returns to brief. Do not infer a permanent preference from an unscoped request.

**Missing state.** If asked for a completion report before completion, report “Partly done” or “Blocked” as appropriate. If a checkpoint cannot be preserved, disclose the failure, what remains retrievable and the next safe recovery step. Never invent a reference.

## Choose or design a visualization

1. Identify the single question the visual should answer. For example, “Which checks changed state?” calls for different information from “How many passed?”
2. Honor the Owner’s visual preference, including requests for prose only. Otherwise try the simplest useful arrangement. Combine techniques if each explains something distinct. No catalog entry or approval is needed to use a new technique in a reply.
3. Check the evidence. Give the units, baseline, time window and denominator where relevant. Keep scales consistent across comparisons. Distinguish observations, estimates and targets. Do not imply causation from sequence, progress from elapsed time or exact values from an approximate bar.
4. Make the visual understandable without guessing. Explain unfamiliar marks beside their first use. State directional relationships in words. Avoid a legend when direct labels work. Summarize long or dense visuals before the reader reaches them.
5. Read the text with the chart, colors, alignment and controls removed. If a decision-relevant distinction disappears, restore it in text. Preserve all displayed figures. If a table already contains the values and their meaning, do not repeat it in prose.
6. For an interactive filter, state which selection the reported results describe. If the view fails, deliver the complete text. If the Owner requested a specific unavailable rendering, explain the limit and give the closest readable equivalent.

A new presentation in a single answer does not change the shared template, authorize a new external service or require a persistent preference.

## Format for a phone

- Start with the answer. Use short paragraphs, meaningful headings and two or three narrow table columns. Switch to bullets when cells contain long paths or commands.
- Use standard blockquotes with bold lead-ins for risks and warnings. Quote Owner wording exactly when recording it. Keep required H02 warnings intact.
- Tag code and patches with a language such as `bash`, `diff` or `text`. Reserve unlabeled fences for paste-ready replies and kickoff prompts. Keep labels and rationale above the fence and only pasteable content inside.
- Aim for 35–40 characters for a short reply and two or three lines of roughly 45–55 characters for a kickoff. Keep identifiers intact. Copy buttons, wrapping and highlighting depend on the host.
- Use counts with a known denominator. Distinguish checks run from checks passed. Pair optional bars with numbers. Label axes and avoid color-only meaning.
- Use Mermaid for relationships or sequences when it adds clarity. Give a text summary and preserve data in text. Avoid hand-drawn box diagrams and HTML disclosure controls in chat.
- Native UI is optional. Do not require a connected tool or a host eligibility check. Keep restricted identifiers and credentials out of examples and artifacts.

## Apply destination rules

Write self-contained GFM on GitHub and plain text in terminals. At checkpoints and completion boundaries include a Next session kickoff. For a restricted action, stop and identify the clause, action, target, risk and fallback. Recommendations, copied replies and controls grant no authorization. Before acting, quote the live Owner authorization with its time and your platform in an issue or PR comment (H02 §5.8.3). Keep the separate R2 warning, repeated instruction and confirmation rules.

In a chat report, you may omit the labels if all three status items are clear. In a pull request, keep the labels **Done**, **Not done and why** and **Next**. In a PR body, retain the primary canonical `Platform:` field, contributor attribution, all three Status fields and recorded self-re-review result under §§5.1.5 and 5.5.8–5.5.9. Use the repository PR template and check against `08_Tools/pr_body_check.py`. Never claim a review pass that has not happened.

## Worked examples

The examples below use hypothetical requests and results.

**Invented layout · “Which checks changed since the previous run?”**

Two of four checks changed. One failure was fixed and one new failure appeared. The overall pass count stayed at three of four.

- **Recovered** — Copy labels went from failed to passed.
- **Regressed** — Phone wrapping went from passed to failed.
- **Unchanged** — Links and headings passed in both runs.

This grouping conveys what a pass-rate bar would hide. It is readable as plain text and needs no separate fallback.

**Same evidence · “Put the two runs side by side.”**

Three of four passed in both runs. Phone wrapping is the new failure.

| Check | Previous | Current |
| --- | --- | --- |
| Copy labels | Failed | Passed |
| Phone wrapping | Passed | Failed |
| Links | Passed | Passed |
| Headings | Passed | Passed |

**Same evidence · “One sentence, no visual.”**

Both runs passed three of four checks, with copy labels recovering, phone wrapping newly failing and links and headings passing both times.

**Diagram with a text equivalent · “What order should the retirement steps follow?”**

Sync downstream instructions first, then disconnect the connectors and verify Markdown-only operation. If verification fails, keep the service available and fix the gap before retrying. After verification passes, archive the repository before removing the Worker and DNS route.

```mermaid
flowchart TD
    A[Sync downstream] --> B[Disconnect connectors]
    B --> C{Markdown verified?}
    C -->|No| D[Keep service and fix gap]
    D --> C
    C -->|Yes| E[Archive repository]
    E --> F[Remove Worker and DNS route]
```

This is a proposed sequence. The diagram grants no authorization to perform the steps.

**Tutorial · “Teach me how to write a copyable reply.”**

Put the explanation above the fence so the Owner can paste the reply without editing.

1. Write the option label and rationale on a separate line.
2. Put only the intended reply inside an unlabeled fence.
3. Copy the contents into a blank draft. Check that the label and bullet are absent.

**Expected result** — The draft contains only “Check wrapping” without quotation marks.

**Audit · “Check these sample replies for the same issue. Use finding, evidence and fix.”**

**Finding** — One of three supplied examples includes the option label in the copied text.

**Evidence** — In sample B the first line inside the fence reads `2. Review wording now`. The other two fences contain only reply text.

**Fix** — Move the number above the fence. Leave `Review wording now` inside it.

**Done** — Inspected all three supplied Markdown snippets.

**Not done and why** — Clipboard behavior remains unverified because only source text was supplied.

**Next** — The author can correct sample B before testing it on a phone.

Copy prompt audit · ChatGPT (Work)

**Owner override on the same audit · “One paragraph, no headings.”**

I inspected the three Markdown snippets for the copy prompt audit. Only sample B puts the option number inside the fence. Move `2.` above it, then check the pasted text on a phone. Clipboard behavior remains unverified because I had only the source text. — ChatGPT (Work)

**Automatic progress update**

> The wording draft is ready. I’ll check the two long reply prompts on a phone next.

**Owner asks “Brief. Decision only.” and a choice is needed**

> **Not verified** — Phone wrapping is still untested. The prompts may require sideways scrolling.

**Should the wording review start now?**

1. **Check wrapping first (recommended)** — Reviewers can assess the final line breaks.

```
Check wrapping
```

2. **Start wording review now** — Review can begin sooner, with layout still open.

```
Review now
```

Choosing an option does not grant Owner Authorization.

G01 draft · ChatGPT (Work)

**Owner asks “Just say yes or no. Did every check pass?”**

> No. Four passed, one failed and one was skipped.

**Owner asks “Visual, no tables.”**

> - Passed · 4 of 6
> - Failed · 1 of 6
> - Skipped · 1 of 6

## Before sending

Read the response without rendered visuals. Can the Owner still understand the outcome, evidence, remaining uncertainty and next safe action? Is each risk visible before the choice it affects? Are the units, comparisons and missing values clear without color or interaction? If you removed the pattern name, would the required evidence, warnings and status still be present? Remove anything that adds no information.
