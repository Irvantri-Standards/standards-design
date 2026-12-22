# REC-A04-093 — A01, G01 and H01 Major Revisions Event-Driven Audit

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-093` |
| **Record Type** | Event-Driven Audit |
| **Date** | `2026-12-22` |
| **Status** | `Closed` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v6.0.0)`, `A04 (v2.0.0)`, `G01 (v5.0.0)`, `H01 (v3.0.0)`, `Library-Index.md (v2.8.5)` |
| **Expiry Date** | `None` |

## 1. Review Scope & Trigger

This Governance Record (`REC-`) documents the event-driven review (`A01 (v6.0.0) §5.6.3`) and Event-Driven Audit (`A04 (v2.0.0) §5.1.2`) triggered by three `MAJOR` revisions released on `2026-12-22` as `register-v2.8.5` (`0941da3`): `A01 (v6.0.0)`, `G01 (v5.0.0)` and `H01 (v3.0.0)`. Tracked in [#318](https://github.com/Irvantri-Standards/standards-design/issues/318).

**What changed.** Compared with `register-v2.8.4`, the three standards only gained text: `A01 §§5.3.6`–`5.3.10` and `A01-C12`–`C13`; `G01 §5.12` and `G01-C14`–`C17`; `H01 §5.4.6` item 4, `§5.10` and `H01-C11`–`C13`. No clause was removed, reworded or renumbered. Metadata, template pins and revision history also changed.

**Limit.** The reference review covers the effect of these changes on citing standards. It is not a full review under `A01 §5.6.2`, so `A01 §5.6.4` does not apply and no `Next Review` date changes (precedent: `REC-A04-006`, `REC-A04-035`). This departs from the wording of the `Next Review` acceptance criterion in #318. The content sample against `A01 §§5.3.6`–`5.3.10` is partial.

## 2. Method

* Compared the three standards with `git diff register-v2.8.4 0941da3`.
* Listed the standards that mention `A01`, `G01` or `H01` outside their own text: 21. `D02`–`D05` mention them only in revision history, which leaves the 17 of `REC-A04-092` §4.4.
* A script matched every `A01`, `G01` and `H01` clause, section and check number cited above each revision history against the current files. None was missing.
* Sampled Section 5 of every standard for product, host and tool names with a keyword list, then read each matching `SHALL` clause. Sampled three repository skills and the `TPL-H01` and `TPL-G01-07` templates.

## 3. Reference Review (`A01 §5.6.3`)

Reviewed by Claude (Code / Web) on `2026-12-22`.

| Standard | Verified Version | Citation Scope | Finding | Outcome |
| :--- | :--- | :--- | :--- | :--- |
| `A02` | `v6.1.0` | `A01` citations, including `§5.7.x`, `§5.8.1`, `§5.9.x` | Every cited clause or section still exists and its text is unchanged | No citation impact |
| `A03` | `v1.4.0` | `§5.1.4`, `§5.5` | Every cited clause or section still exists and its text is unchanged | No citation impact |
| `A04` | `v2.0.0` | `§5.1`, `§5.3`–`§5.8` citations | Every cited clause or section still exists and its text is unchanged | No citation impact |
| `B01` | `v2.2.0` | `§5.7.4` | Every cited clause or section still exists and its text is unchanged | No citation impact |
| `C01` | `v1.1.2` | `§5.2.7`, `§5.3.1`, `§5.3.5` | Every cited clause or section still exists and its text is unchanged | No citation impact |
| `C02` | `v2.0.0` | `§5.3.3`, `§5.4.x`, `§5.5` | Every cited clause or section still exists and its text is unchanged | No citation impact |
| `C03` | `v1.0.1` | `§5.3` | Every cited clause or section still exists and its text is unchanged | No citation impact |
| `C04` | `v1.0.2` | `§5.2.7`, `§5.5` | Every cited clause or section still exists and its text is unchanged | No citation impact |
| `D01` | `v1.4.0` | `§5.5.3`, `§5.7.4` | Every cited clause or section still exists and its text is unchanged | No citation impact |
| `E01` | `v2.7.2` | `§5.2.7`, `§5.5.1`, `§5.7.x` | Every cited clause or section still exists and its text is unchanged | No citation impact |
| `E02` | `v2.0.0` | `§5.2.x`, `§5.4.1`, `§5.5.x`, `§5.7.x` | Every cited clause or section still exists and its text is unchanged | No citation impact |
| `E03` | `v1.1.1` | `§2.2`, `§5.1.1` | Every cited clause or section still exists and its text is unchanged | No citation impact |
| `E04` | `v2.4.2` | `§5.5.1`, `§5.7.x` | Every cited clause or section still exists and its text is unchanged | No citation impact |
| `E05` | `v2.2.2` | `§5.2.6`, `§5.3` | Every cited clause or section still exists and its text is unchanged | No citation impact |
| `G02` | `v2.0.0` | `A01`, `G01` and `H01` citations | Every cited clause or section still exists and its text is unchanged | No citation impact |
| `G03` | `v1.2.0` | `A01`, `G01` and `H01` citations | Every cited clause or section still exists and its text is unchanged | No citation impact |
| `H02` | `v3.0.0` | `A01`, `G01` and `H01` citations | Every cited clause or section still exists and its text is unchanged | No citation impact |

## 4. Content Sample against the New Shared-Content Rules

| Item | Check ID | Status | Measured Evidence (subject `0941da3`) |
| :--- | :--- | :--- | :--- |
| `GitHub` requirements in `A01`, `G01`, `H01`, `H02` | `A01-C12` | Fail | For example `A01 §5.9.1`, `G01 §§5.1.1`, `5.4.1`, `H01 §5.1.1`, `H02 §5.2.1`. No clause or cited decision states the reason together with the alternative or unsupported scope. Reviewer judgment. See `F-093-01`. |
| `standards-release-gate` skill | `A01-C12` | Fail | `.agents/skills/standards-release-gate/SKILL.md` §4 and §5 give `gh` commands as required steps, with no environment or informative label. See `F-093-02`. |
| `TPL-H01-01`, `TPL-H01-02` | `A01-C12` | Pass | Both open with an informative label naming the environment. |
| Format and key names: `ICO` (`B01 §5.1.4`), `Cmd+K` (`D03 §5.6.2`), GitHub Flavored Markdown (`E05 §5.1.1`), office files (`A02`, `E01`, `E04`) | `A01-C12` | Pass | Reviewer judgment: each names a file format, syntax or conditional key, not a required host (`A01 §5.3.8`). |

Not sampled: the other skills in full, the remaining templates, publications, tools, workflows and `AGENTS.md`. `A01-C13` was not tested. `G01 §5.12` and `H01 §5.10` obligations are not assessed before their Conformance Date of `2027-03-05`.

## 5. Non-Conformity Register (`A04 (v2.0.0) §5.2.2`)

| Finding ID | Affected Item | Violated Clause / Check ID | Severity | Assigned Owner | Due Date | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `F-093-01` | `A01`, `G01`, `H01`, `H02` | `A01 §5.3.10` / `A01-C12` | `Major` | Hary Irfantri | `2027-01-12` | `Closed` |
| `F-093-02` | `standards-release-gate` skill | `A01 §5.3.7` / `A01-C12` | `Major` | Hary Irfantri | `2027-01-12` | `Closed` |

**Remediation proposed at audit time** (the outcome is in §5.1):

* `F-093-01`: one `Accepted` Decision Record that declares `GitHub` as the library's platform dependency, with the affected operations, reason and unsupported scope. No clause change is needed if the Approver agrees the record satisfies `A01 §5.3.10`.
* `F-093-02`: add an environment heading to the `gh` steps and state the required result without the command, then mirror the skill (`08_Tools/sync_skills.py`).

The `Due Date` applies the 15-business-day `Major` window (`A04 §5.2.1`) to weekdays from `2026-12-22`.

### 5.1 Closure evidence offered (`A04 §5.2.3`)

Prepared by Claude (Code / Web) on `2026-12-22`. The Approver inspected and accepted it ([sign-off](https://github.com/Irvantri-Standards/standards-design/issues/318#issuecomment-7949497702), `2026-12-22T11:45:24Z`).

| Finding ID | Evidence | Limit |
| :--- | :--- | :--- |
| `F-093-01` | `REC-A04-094`, `Approved` and on `main` (`58d0534`), declares `GitHub` with its affected operations, environments, governing clauses, reason, alternative and unsupported scope. | The standards do not link to the record. `A01 §5.3.10` accepts an accepted decision; whether this one is enough is the Approver's judgment. |
| `F-093-02` | `.agents/skills/standards-release-gate/SKILL.md` §4 and §5 state the required result without the command, label each `gh` command as an informative example with its environment, and give a safe handoff. Mirror regenerated. | Only these two steps were changed. The rest of the skill was not re-sampled. |

## 6. Closure Verification (`A04 (v2.0.0) §5.2.3`, `§5.1.7`)

* **Audit Outcome:** 17 standards show no citation impact. Two `Major` findings were raised and are now `Closed`.
* **Automated Check:** `python3 08_Tools/library_checks.py` passed with zero failing findings. The continuous integration (`CI`) `library-checks` run [`51045031198`](https://github.com/Irvantri-Standards/standards-design/actions/runs/51045031198) on commit `da2d2b1` completed with `success` (`A04 §5.1.7`).
* **Closure:** `Closed` on `2026-12-22` on the Approver's [sign-off](https://github.com/Irvantri-Standards/standards-design/issues/318#issuecomment-7949497702): "As Approver I inspected the closure evidence in commit 090f0dd and accept it: F-093-01 and F-093-02 are Closed, and REC-A04-093 is Closed." The sign-off authorizes no merge.
* **Approver:** Hary Irfantri
