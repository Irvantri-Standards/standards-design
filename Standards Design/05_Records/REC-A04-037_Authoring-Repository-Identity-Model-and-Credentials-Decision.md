# REC-A04-037 — Authoring Repository Identity Model and Credentials Decision

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-037` |
| **Record Type** | Decision Record |
| **Date** | `2026-12-05` |
| **Status** | `Approved` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `G01 (v1.0.0)`, `H02 (v1.0.0)`, `Library-Index.md (v2.2.1)` |
| **Expiry Date** | `None` |

## 1. Context

`H02 §5.1.1` and `§5.2.1` require each repository to record its identity model and its credentials approach in an `Accepted` Decision Record and in the Project Profile (`G01 §5.8.4`). In the Authoring Repository a Governance Record (`REC-`) serves as that Decision Record (`G01 §5.7.3`, `H02 §5.1.4`); this record's `Approved` status is its accepted state.

The Project Profile in `AGENTS.md` already stated both choices, but cited `REC-A04-034`, which records the activation of Series `G` and `H` and not this repository's choices. This record supplies the missing decision (issue `#57`).

## 2. Decision

| Decision | Value | Clause |
| :--- | :--- | :--- |
| Identity model | Single-identity model: agents work through the Repository Owner's GitHub account | `H02 §5.1.1` |
| Credentials approach | Existing sign-ins: agents reach GitHub through the Repository Owner's existing signed-in sessions on each platform | `H02 §5.2.1`, `§5.2.5` |
| Agents may merge | `never` | `G01 §5.1.3` |
| Agent identities | `none` | `H02 §5.1.3` (separate-identity model only) |

**Why the single-identity model is permitted.** `H02 §5.1.2` requires the separate-identity model only where `Agents may merge` is `R0 only`, or where a person other than the Repository Owner has write access or reviews pull requests as a Change Reviewer. Neither holds: agents never merge, and the Repository Owner is the only person with write access. Agent work stays attributable through the platform named in each pull request body and the `Co-Authored-By:` trailers (`G01 §5.1.5`).

**Trade-off of existing sign-ins (`H02 §5.2.5`).** A leaked credential reaches every repository the signed-in account can reach and does not expire. The controls that remain are secret scanning, push protection, and the `main` Ruleset. The Repository Owner accepts this trade-off in exchange for not issuing and rotating a token per platform.

## 3. Review Triggers

Revisit this decision, and amend the Project Profile in the same pull request, when any of the following occurs:

* A person other than the Repository Owner gains write access or acts as a Change Reviewer (`H02 §5.1.2`).
* `Agents may merge` changes from `never`.
* A credential an agent uses is exposed (`H02 §5.2.6`).

## 4. Approver Sign-Off

| Role | Name | Date | Decision |
| :--- | :--- | :--- | :--- |
| **Owner** | Hary Irfantri | `2026-12-05` | Submitted |
| **Approver** | Hary Irfantri | `2026-12-05` | `Approved` |

Merging the pull request that adds this record records Approver sign-off (`A01 §5.9.2`).
