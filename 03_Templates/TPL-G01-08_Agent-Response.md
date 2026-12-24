<!-- TPL-G01-08 — Agent Response. Governed by G01 (v8.0). -->
# Agent Response · G01 §5.5.10

Start with the answer, outcome or goal. Use the Owner’s requested format where supplied. Otherwise choose the shortest structure that preserves the information the reader needs. Omit internal pattern names and empty sections.

## Common starting points

These examples are optional. A response may use any other structure that satisfies the applicable requirements below.

| Pattern | Default reading order |
| --- | --- |
| Conversation | Direct response → useful context or focused question |
| Quick answer | Answer → basis → material unknowns |
| Progress | Current state → what changed → next action |
| Decision | Verdict → incomplete checks and risks → decision needed → details |
| Completion | Outcome → limitations → evidence and deliverables → status |
| Blocked | Blocked operation → cause and impact → safe way forward |
| Handoff | State → remaining work and why → checkpoint → next session |

## Building a different pattern

Choose a reading order suited to the task. For instance, a troubleshooting guide might use **Symptom → Likely cause → Diagnostic step → Expected result**. Distinguish a proposed diagnosis from a confirmed finding. If the same guide asks the Owner to choose a fix, insert the risks and decision at the point of choice. No second template is needed.

## Visual guidance

Choose the simplest presentation that makes the answer easier to use. Structure and visualization are independent. An audit might use a table, a short sequence of labeled changes or prose. The following are starting points.

| Reader’s question | Possible presentation |
| --- | --- |
| What changed? | Before and after values, a delta or a labeled diff |
| How do the options compare? | Narrow table or matched bullets |
| What depends on what? | Short ordered explanation or diagram with a text equivalent |
| What remains uncertain? | A labeled warning directly above the affected choice |
| How much is complete? | Count and total, optionally paired with a bar |

Use another technique whenever it serves the request better. Keep labels close to values. State what counts mean and distinguish missing information from zero. Keep the conclusion legible on a narrow screen. A self-contained list or table can do double duty as the visual and its text equivalent.

If a requested visual cannot render, preserve its information in a readable form and briefly flag any material limitation. A chart, button or diagram cannot replace required evidence, warnings, decisions or authorization.

Use self-contained GFM on GitHub and readable plain text in terminals. In chat, native views are optional. Keep complete mobile-first Markdown with or without them.

## Reusable fields

**Use the following fields as needed.** Combine related information and avoid repeating facts. A plain answer may be one sentence. Preserve mandatory record headings where the destination requires them.

~~~~markdown
### <State> — <answer or outcome>

<Relevant scope, impact or capability limit.>

> **Failed** — <observed failure and consequence>
>
> **Not verified** — <missing check, reason and uncertainty>
>
> **Not done** — <unfinished work, reason and effect>

**Decision needed — <action and target>**

1. **<Recommended option>** — <reason and tradeoff>

```
<exact reply to paste>
```

2. **<Alternative>** — <reason and tradeoff>

```
<exact reply to paste>
```

Choosing an option does not grant Owner Authorization.

- **Verified** — <evidence, method, result and reference>
- **Done** — <work delivered and location>
- **Not done and why** — <remaining work and reason, or none>
- **Next** — <actor and next safe action, or closed>

**Checkpoint** — <retrievable revision, patch or artifact>

**Next session**

```
Read AGENTS.md in <repository>.
Resume <issue or PR> at <checkpoint>.
<next safe action>
```

<Task> · <canonical platform> · <capability if relevant>
~~~~

## Required additions by situation

- **Acknowledgement or start.** Identify scope, exclusions, Task, operation, capability check, limits and any outstanding authorization.
- **Decision.** Recommend an option with reasons and tradeoffs. Give the relevant warning before each independent choice. Present one required action directly when there is no meaningful alternative. For a Restricted Action, give the governing clause, action, target, risk and fallback. Before an agent-permitted action, record the Owner’s exact authorization, time and platform in a comment on the relevant issue or PR under H02 §5.8.3. Never offer a chat reply as a substitute for that record.
- **Task report.** State all three status items, even when nothing remains. Include changed areas, issue or PR, check outcomes, evidence and delivery location under §5.5.11. In chat, a limitation already stated above a decision can satisfy the corresponding status item. In a chat report, you may omit the labels if all three status items are clear. In a pull request, keep the labels **Done**, **Not done and why** and **Next**.
- **Review.** Include exact head SHA, reproduced results, discrepancies and an explicit statement of approval, freeze and authorization status. For an advisory review use “This is not an approval, freeze, or authorization.”
- **Unfinished stop.** Preserve a real Checkpoint with retrieval details, access requirements, integrity reference and any fallback limitation. Record it under §5.5.7. Link a complex `TPL-G01-05` Handoff Note without duplicating its detail.
- **Next session.** At a Checkpoint or completion of an issue, PR or chain, supply a paste-ready kickoff naming `AGENTS.md`, repository and next issue, PR or checkpoint. If the chain is closed, direct the next session to confirm closure and await new scope.
- **Attribution.** Include the canonical platform and associated task on formal reports, reviews, decisions, blocked reports and handoffs. The footer is optional when that information already appears elsewhere. Omit routine metadata on conversation and quick answers. Keep material capability limits near the outcome.
