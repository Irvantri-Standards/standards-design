# REC-A04-100 — Reply Screen with Every Agent Response Decision

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-100` |
| **Record Type** | Decision Record |
| **Date** | `2026-12-24` |
| **Status** | `Approved` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v6.0.0)`, `G01 (v7.0.0)`, `H02 (v3.0.0)`, `Library-Index.md (v2.8.9)` |
| **Supersedes** | None. Amends `REC-A04-049` §2.2 and §2.3 |
| **Expiry Date** | `None` |

## 1. Context

`G01 (v6.0.0) §5.5.10` said that agents should omit extra views on brief factual replies and single-step confirmations. `AGENTS.md` and the `response-form` skill applied that by showing the reply screen only for decisions, finished or stopped tasks, and comparisons.

On `2026-12-24`, in a `Claude (Code / Web)` session, the Repository Owner instructed: "And the MCP should be call every time." and "Standardised it". Issue [#362](https://github.com/Irvantri-Standards/standards-design/issues/362) records the instructions and the scope.

## 2. Decision

* **Every reply.** On a chat surface where a reply-screen tool is connected, an agent shows the reply screen once with every Agent Response to the Repository Owner, including short answers and confirmations.
* **Short answers stay short.** A short answer uses only the fields it needs.
* **Fallback.** Where the tool is unavailable or fails, the agent writes the complete text.
* **Tool.** In this repository the tool is `standards_agent_response` from `standards-mcp`. `AGENTS.md`, the `response-form` skill, `TPL-G01-01` and `TPL-G01-07` name it. `G01` and `TPL-G01-08` do not (`A01 §5.3.6`–`§5.3.10`).
* **Unchanged.** The single-delivery conditions and listed surfaces (`REC-A04-097`), complete text on GitHub, and the rule that no view or control is an Owner Authorization (`H02 §5.8`).

## 3. Version

`G01` moves to `v7.0.0`. The change adds a `SHALL` to `§5.5.10` in place of the opposite recommendation. A short chat reply without a view followed `v6.0.0` and does not follow the new rule where the tool is connected. `A01 §5.5.3` classes that as `MAJOR`, and `A01 §5.5.4` allows `MINOR` only where compliant work stays compliant.

## 4. Alternatives Rejected

* **Change only `AGENTS.md` and the skill.** They would then contradict the recommendation in `G01 §5.5.10`, and other repositories would not receive the rule.
* **Recommend the screen instead of requiring it.** The Repository Owner asked for it every time.
* **Name the tool in `G01`.** The standard stays platform-neutral.

## 5. Limits

* No new trial was run for this decision. The trial in `REC-A04-097` used one made-up reply with one decision, not short answers.
* The rule is an instruction to agents. No automated check confirms that an agent called the tool in a chat.
* A completed tool call does not show that the Repository Owner saw the screen.
* Other repositories keep their current text until each one adopts this version (`G01 §5.9.3`).

## 6. Review Triggers

* The Repository Owner finds the screen unhelpful on short answers.
* Calls to the tool fail often or slow down replies noticeably.
* A listed surface stops showing the screen (`REC-A04-097` §6).

## 7. Approver Sign-Off

Merging the pull request that adds this record records Approver sign-off (`A01 §5.9.2`). This record has no effect before that merge.
