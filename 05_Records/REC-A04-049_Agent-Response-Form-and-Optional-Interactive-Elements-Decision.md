# REC-A04-049 — Agent Response Form and Optional Interactive Elements Decision

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-049` |
| **Record Type** | Decision Record |
| **Date** | `2026-12-11` |
| **Status** | `Approved` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `G01 (v2.3.0)`, `Library-Index.md (v2.5.9)` |
| **Supersedes** | None |
| **Expiry Date** | `None` |

## 1. Context

`G01` standardized two agent messages only: the Handoff Note (`TPL-G01-05`, `§5.5.7`) when work stops, and the **Done**, **Not done and why**, **Next** status (`§5.5.8`). Answers to questions, acknowledgements of orders, task reports, and reviews had no common form. The `Platform:` first line used on pull request and comment bodies was a convention that no clause stated. In practice each platform worded these messages differently, so the Repository Owner had to search each one for the verdict, the evidence, and the decision being asked of them.

The Repository Owner asked (issue `#112`) for one standard way for registered agents to respond, in a platform chat and in GitHub comments, and asked whether tables, charts, or interactive elements should be allowed where they help.

## 2. Decision

### 2.1 One form for every Agent Response (`G01 §5.5.10`, `TPL-G01-08`)

Every answer, order acknowledgement, task report, and review to the Repository Owner carries: the canonical platform name; a one-sentence **Verdict**; the **Evidence**, separating what was verified from what was not; the **Decision needed** where the Repository Owner must act, naming the exact action and target; and **Done / Not done and why / Next** for a task report. The Handoff Note stays the form for stopping mid-task. The four variants (answer, order acknowledgement, task report, review) differ only in the extra lines each requires; the review variant must state whether it is or is not an approval, freeze, or authorization.

### 2.2 Interactive elements are an optional layer, never a replacement

A platform chat may add tables, charts, diagrams, or an interactive view. A GitHub comment may add GitHub-Flavored Markdown tables, task lists, collapsed sections, and Mermaid diagrams, and may link a published page, because GitHub removes scripts. The clause sets four conditions: the Verdict, Evidence, and Decision needed are also written in plain text; every figure in a chart also appears in text; the response stays complete if the interactive view is gone; and an interactive control is never an Owner Authorization, so a Restricted Action still needs the authorization that `H02 §5.8` describes.

### 2.3 Rejected alternatives

**A separate form per platform.** Rejected: the point is that the Repository Owner reads every platform the same way; `AGENTS.md` stays the single source and `TPL-G01-07` carries the same line for platforms that cannot read it.

**Mandatory charts or tables.** Rejected: most responses are one verdict and a few lines of evidence, and a forced visual adds length without information. The clause permits a visual and sets the limits; it does not require one.

**Treating an artifact's button or form as authorization.** Rejected: it would put a restricted action behind a control that the platform, not the Repository Owner's named written statement on the issue or pull request, records. `H02 §5.8` is unchanged.

## 3. Dependent Items (`A01 §5.5.3`, `§5.6.3`)

| Item | Action |
| :--- | :--- |
| `G01` | `v2.3.0` (`MINOR`): new `§5.5.10`, new defined term `Agent Response`, `TPL-G01-08` in `Governs` and Section 7, `G01-C5` check text extended |
| `TPL-G01-08` | New template `03_Templates/TPL-G01-08_Agent-Response.md`, pinned `G01 (v2.3)` |
| `TPL-G01-07` | One line added so chat-only platforms apply the same form |
| `AGENTS.md` | One `§2` bullet citing `G01 §5.5.10` by reference (`G01 §5.8.2`) |
| `PUB-02`, `PUB-05` | Governing Standards and manifests re-pinned to `G01 (v2.3.0)` |
| `standards-pageworks` | Mirror of the `AGENTS.md` bullet and its chat instruction block, in a separate issue and pull request that follows this one merging |

## 4. Review Triggers

Revisit this decision when any of the following occurs:

* A response is found where the Verdict or Decision needed is only in a chart or an interactive view.
* A control in a rendered artifact is treated as an Owner Authorization.
* The Repository Owner finds the form too long for short chat answers and wants a shorter variant.
* A platform appears whose output cannot hold the frame (for example no Markdown).

## 5. Approver Sign-Off

| Role | Name | Date | Decision |
| :--- | :--- | :--- | :--- |
| **Owner** | Hary Irfantri | `2026-12-11` | Submitted |
| **Approver** | Hary Irfantri | `2026-12-11` | `Approved` |

Merging the pull request that adds this record records Approver sign-off (`A01 §5.9.2`).
