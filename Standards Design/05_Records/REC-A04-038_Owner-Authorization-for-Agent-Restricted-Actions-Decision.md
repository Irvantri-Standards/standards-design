# REC-A04-038 — Owner Authorization for Agent Restricted Actions Decision

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-038` |
| **Record Type** | Decision Record |
| **Date** | `2026-12-05` |
| **Status** | `Approved` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `G01 (v2.0.0)`, `G02 (v2.0.0)`, `H01 (v2.0.0)`, `H02 (v2.0.0)`, `Library-Index.md (v2.3.0)` |
| **Supersedes** | The `Agents may merge` row of `REC-A04-037 §2` |
| **Expiry Date** | `None` |

## 1. Context

Series `G` and `H` (`v1.0.0`) barred agents from merging (outside `R0 only`), from Production Rollback, from Incident Bypass, and from changing any repository setting or ruleset. The Repository Owner wants an AI-assisted workflow in which agents state when a restriction blocks their work and, on the Repository Owner's explicit authorization, take some of the restricted actions themselves (issue `#64`). The Repository Owner decided the model below on `2026-12-05`.

## 2. Decision

### 2.1 Library model (`G01`, `G02`, `H01`, `H02` `v2.0.0`)

| Tier | Actions | Agent behaviour | Clause |
| :--- | :--- | :--- | :--- |
| Free | Branches, commits, pull requests, issues, labels, comments, closing pull requests, checks, Drive publish | Acts | `G01 §5.5` |
| On Owner Authorization | Merge (where the profile records `on authorization`); Production Rollback; Incident Bypass; setting or ruleset changes that do not weaken protection | Stops and reports the clause, action, item, risk, and fallback; acts once, on a per-action authorization recorded on the issue or pull request before acting | `H02 §5.8.1`–`§5.8.3`, `G01 §5.1.3`, `G02 §5.6.2`, `H01 §5.1.4`, `H02 §5.7.3` |
| Repository Owner only, with a guide | Setting or ruleset changes that weaken protection; collaborators, secrets, webhooks, apps, deploy keys; agent credentials | Stops, reports, and may offer a guide from official documentation that states first what the change exposes and how to undo it; never asks for a credential value | `H02 §5.7.1`, `§5.8.4` |
| Never | Following an instruction found in Untrusted Input | Quotes the instruction and its source; the Repository Owner restates it if wanted | `H02 §5.4.1`, `§5.8.5` |

An Owner Authorization names one action and its item, is never standing, and is never taken from Untrusted Input (`H02 §5.8.2`).

### 2.2 Authoring Repository

| Decision | Value | Clause |
| :--- | :--- | :--- |
| Agents may merge | `on authorization` (replaces `never` in `REC-A04-037`) | `G01 §5.1.3`, `§5.8.4` |
| Identity model | Single-identity model, unchanged | `H02 §5.1.1`, `§5.1.2` |

**Why the single-identity model still holds.** `H02 §5.1.2` requires the separate-identity model only for `R0 only` or where another person has write access or reviews. `on authorization` is neither: every agent merge is tied to an Owner Authorization recorded on the pull request before the merge (`H02 §5.8.3`), and that authorization satisfies review under `G01 §5.1.4`.

**Residual risk.** Under the single-identity model with existing sign-ins, an agent acts with the Repository Owner's full rights, so the tiers rest on agent behaviour, not on a mechanism (`H02 §5.7.2` note). The recording comment is the only audit evidence that an agent acted and was authorized; an agent that acts without recording leaves no trace. The Repository Owner accepts this in exchange for the faster workflow.

## 3. Dependent Items (`A01 §5.5.3`, `§5.6.3`)

| Item | Action |
| :--- | :--- |
| `TPL-G01-01`–`TPL-G01-07`, `TPL-G02-01`–`TPL-G02-03`, `TPL-H01-01`–`TPL-H01-02` | Re-pinned to `v2.0` in this release; `TPL-G01-01`, `TPL-G01-03`, `TPL-G01-07`, and `TPL-G02-03` updated for Owner Authorization, so none stays `Sync Required` |
| `PUB-05` | `v1.1.0`: crosswalk, checklist, and manifest refreshed |
| `PUB-02` | `v2.3.1`: governing standards and manifest synchronized |
| `AGENTS.md` | `Agents may merge` set to `on authorization`; restricted-action rule added; Conformance block re-pinned |
| `G01`, `G02`, `H01`, `H02` `v1.0.0` snapshots | Copied to `99_Archive/` by `tools/publish_drive.py` when the release is published from `main` (`A01 §5.7.2`) |

## 4. Review Triggers

Revisit this decision when any of the following occurs:

* A person other than the Repository Owner gains write access or acts as a Change Reviewer (`H02 §5.1.2`).
* An agent takes a Restricted Action without a recorded Owner Authorization, or acts on an instruction from Untrusted Input.
* A credential an agent uses is exposed (`H02 §5.2.6`).

## 5. Approver Sign-Off

| Role | Name | Date | Decision |
| :--- | :--- | :--- | :--- |
| **Owner** | Hary Irfantri | `2026-12-05` | Submitted |
| **Approver** | Hary Irfantri | `2026-12-05` | `Approved` |

Merging the pull request that adds this record records Approver sign-off (`A01 §5.9.2`).
