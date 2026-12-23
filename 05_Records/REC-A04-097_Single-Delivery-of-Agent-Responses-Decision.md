# REC-A04-097 — Single Delivery of Agent Responses Decision

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-097` |
| **Record Type** | Decision Record |
| **Date** | `2026-12-23` |
| **Status** | `Approved` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v6.0.0)`, `G01 (v6.0.0)`, `H02 (v3.0.0)`, `Library-Index.md (v2.8.8)` |
| **Supersedes** | None. Amends `REC-A04-049` §2.2 |
| **Expiry Date** | `None` |

## 1. Context

`G01 (v5.0.0) §5.5.10` required the complete plain text beside every interactive view, so the Repository Owner read the same reply twice. Issue [#344](https://github.com/Irvantri-Standards/standards-design/issues/344) proposes an exception, based on Part A of [standards-mcp issue 88](https://github.com/Irvantri-Standards/standards-mcp/issues/88). In that trial, each surface showed one made-up reply as a screen, followed only by a short message.

The results are in [`docs/host-check.md` at `8d4ce82`](https://github.com/Irvantri-Standards/standards-mcp/blob/8d4ce8204ffc68327fc81b53c33233ea193e1686/docs/host-check.md), dated `2026-12-23`:

| Trial platform | Canonical platform | Surfaces that passed | Result |
| :--- | :--- | :--- | :--- |
| Claude | `Claude (Code / Web)` | Chat and Code cloud sessions, each in the mobile app, desktop app and browser | Qualifies |
| ChatGPT | `ChatGPT (Web)` | Chat in the mobile app and browser | Qualifies |
| Antigravity | `Antigravity` | The surface in normal use | Qualifies |
| Codex | `ChatGPT (Codex)` | Browser only. In the Android app the tool completed but no screen appeared | Does not qualify |

The trial record uses short names. The canonical names are this record's mapping; ChatGPT chat in the mobile app is read as `ChatGPT (Web)`, which has no separate mobile row.

## 2. Decision

* **Default unchanged.** Every Agent Response carries the complete plain text.
* **Exception.** On a chat surface listed in the Project Profile, a view with the complete `TPL-G01-08` content plus a short message may replace that text. `G01 §5.5.10` sets the conditions.
* **Listing.** The Project Profile (`AGENTS.md` §5) lists the three platforms that qualified, limited to the surfaces that passed. `ChatGPT (Codex)`, `ChatGPT (Work)`, the Claude Code local command line and every other untested surface keep complete text.
* **More than one decision.** The complete text stays, because the trial covered one decision only.
* **Removal.** If a view stops appearing, a pull request removes the platform. Only a new recorded trial restores it.
* **Unchanged limits.** GitHub comments and pull request bodies stay complete. No view, control or copied reply is an Owner Authorization (`H02 §5.8`).

## 3. Version and Related Clauses

* `G01` moves to `v6.0.0`. The change relaxes the condition that a response stays complete without its view, and `A01 §5.5.3` classes altering a `SHALL` clause as `MAJOR`.
* `A01 §5.3.9` needs no change. It keeps "the complete text required by `G01 §5.5.10`". Under the exception that text is still delivered in the view and stays recoverable without it.

## 4. Alternatives Rejected

* **Allow it wherever the tool call succeeds.** Codex in the Android app reported a completed call and showed no screen.
* **Allow it per surface within a platform.** An agent cannot always tell which app the Repository Owner is reading in, so one failing surface excludes the platform.
* **Name the platforms in `G01`.** The standard stays platform-neutral (`A01 §5.3.6`–`§5.3.10`).

## 5. Limits of the Evidence

* The trial used one made-up reply with one decision. Longer replies and several decisions were not tested.
* Results are the Repository Owner's own reports, without app versions or screenshots. Mobile was Android only and the browser was Chrome only.
* The server log could not confirm every Claude, ChatGPT and Codex result separately.
* A host update can change a result.

## 6. Review Triggers

* The Repository Owner reports a missing or unreadable screen on a listed surface.
* The Repository Owner starts using a surface that is not listed, including iOS or another browser.
* A short message is found to have left out a decision, a material risk or an unverified item.

## 7. Approver Sign-Off

Merging the pull request that adds this record records Approver sign-off (`A01 §5.9.2`). This record has no effect before that merge.
