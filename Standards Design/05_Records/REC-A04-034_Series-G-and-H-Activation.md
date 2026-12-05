# REC-A04-034 — Series G and H Activation

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-034` |
| **Record Type** | Series Activation Approval |
| **Date** | `2026-12-05` |
| **Status** | `Approved` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v2.0.0)`, `A02 (v3.0.0)`, `G01 (v1.0.0)`, `G02 (v1.0.0)`, `H01 (v1.0.0)`, `H02 (v1.0.0)`, `Library-Index.md (v2.2.0)` |
| **Expiry Date** | `None` |

## 1. Decision Summary

This Governance Record (`REC-`) records the Approver decision under `A01 (v2.0.0) §5.4.4` to activate two reserved series of Standards Design:

| Series | Domain | Previous Status | New Status | Standards Released |
| :--- | :--- | :--- | :--- | :--- |
| `G` | Processes & Delivery | Reserved | Active | `G01 (v1.0.0)` Change Workflow & Roles; `G02 (v1.0.0)` Release, Deploy & Rollback |
| `H` | Quality, Security & Information Integrity | Reserved | Active | `H01 (v1.0.0)` Verification Gates & CI; `H02 (v1.0.0)` Agent Access & Supply-Chain Security |

Series `F` (Systems & Engineering) stays reserved (`A02 (v3.0.0) §5.1.3`, `§5.5.3`).

The four standards carry the stable rules of the standalone *Multi-Platform AI-Assisted Development Standard* (`v2.1`, `2026-12-05`). Once they are approved, the standalone file stops being an authority and is kept for history only, outside the repository (`A01 §5.9.4`).

The same release includes these items:

| Item | Change | Version or Pin |
| :--- | :--- | :--- |
| `A02` | `G` and `H` marked `Active`; `§5.1.3`, `§5.5.3` and `A02-C8` name only `F` as reserved; series folders shown as created | `v2.0.0` → `v3.0.0` (`MAJOR`) |
| `C02` | Terms shared across `G01`–`H02` added (*Repository Owner*, *Change Reviewer*, *Risk Class*, *Required Check*, *Deployed-App Profile*) | `v1.3.0` → `v1.4.0` (`MINOR`) |
| `G01`, `G02`, `H01`, `H02` | Initial approved baselines | `v1.0.0` |
| `TPL-G01-01`–`TPL-G01-07` | Executable templates governed by `G01` | `G01 (v1.0)` |
| `TPL-G02-01`–`TPL-G02-03` | Executable templates governed by `G02` | `G02 (v1.0)` |
| `TPL-H01-01`–`TPL-H01-02` | Executable templates governed by `H01` | `H01 (v1.0)` |
| `PUB-05` | AI-Assisted Development Adoption Guide | `v1.0.0` |

## 2. Justification and Evidence (`A01 §5.4.4`)

`A01 §5.4.4` says activation SHOULD occur only when a recurring operational risk, repeat client requirement, or cross-project failure justifies formal company-wide rules. The evidence is the set of failures already hit while adopting the development standard, listed in Part E5 of the standalone `v2.1` file. The adopting repository is **Standards Pageworks** (`haryirfantri/standards-pageworks`), which adopted the standard by Architecture Decision Records (`ADR`) `0011`–`0017`.

| Failure (Part E5) | What happened | Clause Now Preventing It |
| :--- | :--- | :--- |
| Closing keyword in prose | A pull request body that said a pull request did *not* close an issue closed that issue on merge | `G01 §5.5.6` |
| Path-filtered Required Check | Pull requests outside the path filter waited forever for a check that never reported | `H01 §5.3.2`, `§5.3.3` |
| Bot pull request without checks | Pull requests opened by the workflow token did not start the pull request workflows | `H01 §5.6.3` |
| Missing repository permission | A scheduled job could not open pull requests until the repository allowed it | `H01 §5.2.3` |
| Lockfile from a different package-manager version | A different version wrote a different lockfile, which failed the frozen install | `H01 §5.4.2`, `G01 §5.2.2` |
| Deploy tool chosen at build time | The build used whatever deploy-tool version it found | `G02 §5.1.3`, `H01 §5.4.6` |
| Dashboard-only deploy configuration | The hosting platform reconfigured the project on every build | `G02 §5.1.2` |
| Symlinked skills | On Windows without Developer Mode, Git checked a symbolic link out as a text file, so the agent saw no repository skills | `G01 §5.8.7`, `§5.8.9` |
| Stale text after a decision | A file header still promised enforcement after a later decision removed it | `G01 §5.7.2` |
| Stale settings read | An agent reported a setting as off after the Repository Owner had turned it on | `G01 §5.10.4` |
| Brittle text checks | A text search for one element type missed links, inputs and helpers | `H01 §5.8.2` |
| `CRLF` line endings | Exact-match text replacements failed on Windows files | None; an editing practice, recorded in `PUB-05` |

**Cross-project recurrence.** Two of these failures also occur in the Authoring Repository (`haryirfantri/irvantri-standards`) on a Windows checkout. The agent-shim test fails because `.claude/skills` is checked out as a file, not a symbolic link. The `dependencies` library check reports changed checksums for four vendored script files because Git converted their line endings to `CRLF`. The risk therefore recurs across repositories, which meets the cross-project criterion of `A01 §5.4.4`.

**Adopting repository decisions.** Standards Pageworks recorded its adoption in these `ADR`s:

| `ADR` | Decision |
| :--- | :--- |
| `0011` | Adopt the development standard (`v2`) |
| `0012` | Allow `window.open` |
| `0013` | Mirror repository skills by copy, not by symbolic link |
| `0014` | Commit the deploy configuration; turn on pull request preview deployments |
| `0015` | Manual rollback; automatic regression issue |
| `0016` | One owner identity (now the single-identity model); zero required approvals; attribution rule |
| `0017` | Keep existing platform credentials (amends `0016`) |

Standards Pageworks conforms to the source standard already, which shows the four standards can be met in practice. Its configuration, frozen at commit `5aa7537`, is the reference implementation in `PUB-05`.

## 3. Scope, Hosting Precondition and Conformance Date

**Scope.** The core tier of `G01`, `H01` and `H02` applies to every repository under the `haryirfantri` GitHub account or any Irvantri organization in which an AI agent creates branches, commits, or pull requests. This includes the Authoring Repository (`A01 §5.9.1`). The deployed-app profile (`G02`, and the `G01` and `H01` clauses that open with "Where the repository deploys to production, …") applies in addition to every such repository whose `main` deploys automatically to a production environment. A repository outside the profile marks those clauses `N/A` in its conformance record and needs no exception.

**Hosting precondition.** H01's ruleset clauses and H02's secret-scanning clauses apply as written. A repo in scope is therefore public, or private on a GitHub plan that provides rulesets and secret scanning. This is an accepted consequence, not a conditional clause (Owner decision).

**Conformance Date.** `§2.3` of each of `G01`, `G02`, `H01` and `H02` sets the Conformance Date `2027-03-05`, 90 days after release. Repositories in scope conform from that date. Before it, nonconformity with these standards is not a finding under `A04`. A repository that misses the date needs an ordinary per-repository waiver under `A04` from then on. No transition waivers are issued.

> **Informative Note:** `A01 §5.4.2` makes every `Approved` standard enforceable whatever its Effective Date, and `tools/bump.py` rewrites the Effective Date on every bump. The fixed Conformance Date clause therefore carries the 90-day window, not the Effective Date.

## 4. Owner Decisions

The Owner approved the design on `2026-12-05`. The decisions are:

| No. | Decision | Effect |
| :--- | :--- | :--- |
| 1 | **Binding but thin.** The standards are binding, but only the stable rules are normative. Volatile material (tool versions, platform choices, click-paths, checklists, reference implementations) goes to `TPL-`, `PUB-` or `REC-` items, or stays in each repository's own profile. | Tool and platform changes do not force a `MAJOR` bump of a standard. |
| 2 | **Two applicability tiers.** A core tier for every repository in scope, and a deployed-app profile for repositories that deploy to production. | The split falls on standard boundaries: `G02` is the deployed-app standard; `G01`, `H01` and `H02` are core, and any of their clauses that open with "Where the repository deploys to production, …" apply only in the profile. |
| 3 | **ADRs in product repositories, `REC-` for the library.** `ADR`s remain the decision log inside product repositories. `REC-` records remain the governance trail of Standards Design. In `haryirfantri/irvantri-standards`, `REC-A03` and `REC-A04` records satisfy the `ADR` requirement. | No `ADR` folder is added to the Authoring Repository. |
| 4 | **Option 3: Series `G` and `H`, four standards.** One standard (option 1) and three series with five standards (option 2) were rejected. Series `F` stays reserved for future architecture and technology-stack standards. | `G01`, `G02`, `H01`, `H02` released; `F` unchanged. |
| 5 | **Approval now with a fixed Conformance Date.** The four standards are released `Approved` on `2026-12-05`, with Conformance Date `2027-03-05` in `§2.3`. | Existing repositories migrate within 90 days without waivers. |
| 6 | **`A02` as a `MAJOR` bump.** The activation alters `SHALL` text in `A02` (`§5.1.3`, `§5.5.3`), so `A02` moves to `v3.0.0` (`A01 §5.5.3`). | The event-driven review of every standard citing `A02` is recorded in `REC-A04-035` (`A01 §5.6.3`). |

The scope sentence and the hosting precondition in Section 3 are also Owner decisions.

## 5. Follow-Up Work (Outside This Record)

* Migrate `haryirfantri/irvantri-standards` to the core tier before `2027-03-05`.
* Amend Standards Pageworks `ADR` `0011` so that it cites `G01`–`H02` instead of the standalone file.
* Add a header line to the standalone `v2.1` file stating that `G01`–`H02` supersede it.

## 6. Approver Sign-Off

| Role | Name | Date | Decision |
| :--- | :--- | :--- | :--- |
| **Owner** | Hary Irfantri | `2026-12-05` | Submitted |
| **Approver** | Hary Irfantri | `2026-12-05` | `Approved` |

Merging the release pull request records Approver sign-off (`A01 §5.9.2`).
