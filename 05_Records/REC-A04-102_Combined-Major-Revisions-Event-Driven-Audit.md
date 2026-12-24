# REC-A04-102 — Combined Major Revisions Event-Driven Audit

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-102` |
| **Record Type** | Event-Driven Audit |
| **Date** | `2026-12-24` |
| **Status** | `Closed` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v6.0.0)`, `A02 (v6.1.0)`, `A04 (v2.0.0)`, `B02 (v2.3.0)`, `B03 (v3.0.0)`, `C02 (v2.0.0)`, `D04 (v2.0.0)`, `E02 (v2.0.0)`, `E05 (v2.2.2)`, `G01 (v7.0.0)`, `G02 (v2.0.0)`, `G03 (v1.2.0)`, `H01 (v3.0.0)`, `H02 (v3.0.0)`, `Library-Index.md (v2.8.9)` |
| **Expiry Date** | `None` |

## 1. Review Scope & Trigger

This Governance Record (`REC-`) documents one combined Event-Driven Audit (`A04 (v2.0.0) §5.1.2`) and event-driven review (`A01 (v6.0.0) §5.6.3`) of every `MAJOR` revision that had no audit of its own. The Repository Owner chose the combined scope on `2026-12-24` ("Start combined audit"). Tracked in [#366](https://github.com/Irvantri-Standards/standards-design/issues/366).

| Released | Revisions | Initiate by | On time |
| :--- | :--- | :--- | :--- |
| `2026-11-28` | `A01 (v2.0.0)`, `A02 (v2.0.0)`, `B02 (v2.0.0)`, `E05 (v2.0.0)` | `2026-12-18` | No (`F-102-01`) |
| `2026-12-03` | `B03 (v3.0.0)`, `D04 (v2.0.0)` | `2026-12-24` | Yes |
| `2026-12-05`, `2026-12-06` | `G01`, `G02`, `H01`, `H02` (`v1.0.0` and `v2.0.0`), `A01 (v3.0.0)`, `A02 (v4.0.0)` | `2026-12-25` | Yes |
| `2026-12-07` | `G03 (v1.0.0)` | `2026-12-28` | Yes |
| `2026-12-12` | `G01 (v3.0.0)`, `G01 (v4.0.0)` | `2027-01-01` | Yes |
| `2026-12-14` | `A01 (v4.0.0)`, `A02 (v5.0.0)` | `2027-01-04` | Yes |
| `2026-12-20` | `A01 (v5.0.0)`, `A02 (v6.0.0)`, `A04 (v2.0.0)`, `C02 (v2.0.0)`, `E02 (v2.0.0)` | `2027-01-08` | Yes |
| `2026-12-22` | `H02 (v3.0.0)` | `2027-01-12` | Yes |
| `2026-12-23`, `2026-12-24` | `G01 (v6.0.0)`, `G01 (v7.0.0)` | `2027-01-13`, `2027-01-14` | Yes |

Dates count weekdays only and ignore public holidays. The other `MAJOR` revisions were audited in `REC-A04-005`, `REC-A04-006`, `REC-A04-007`, `REC-A04-035` and `REC-A04-093`.

**Limit.** The audit covers the current text only, because later versions replaced most of these revisions. It is not a full review under `A01 §5.6.2`, so no `Next Review` date changes (precedent: `REC-A04-093`).

## 2. Method

* Subject: `main` at `0d11df1`.
* A script resolved 1,887 clause and check citations to all standards across 58 files: the standards, text templates, `PUB-02` to `PUB-05`, `AGENTS.md`, `CONTRIBUTING.md`, documentation chapters and three repository skills. None was missing. A planted false citation was caught.
* Two subagents of the same platform read the current text for contradictions, citations that changed meaning, retired items still in use, and checks that do not match their clause. One covered `G01`–`G03`, `H01` and `H02`; the other `A01`, `A02`, `A04`, `C02` and `E02`.
* The main session read the citations to `B02`, `B03`, `D04` and `E05`, and checked every finding below against the files.

Reviewed by Claude (Code / Web) on `2026-12-24`. This is not an independent review.

## 3. Results

* **Contradictions:** no two `SHALL` clauses were found that cannot both be met.
* **`G01 §5.5.10` and `H02 §5.4.7`–`§5.4.8`, `§5.8`:** consistent. The reply screen goes with every reply, an `R2` warning also forces complete text, and no control is an Owner Authorization.
* **Register split:** `A01 §5.8.3` covers the records table in `05_Records/Records-Index.md`, so `A04 §5.5.2` still holds.
* **Adoption of `G01 (v7.0.0) §5.5.10`:** in `AGENTS.md` on `main` in this repository, `standards-pageworks`, `standards-array-framework` and `standards-mcp`. `standards-bridgeworks` awaits a merge by the Repository Owner.
* **Known history limit:** some early versions predate Git (`REC-A04-005`, `F-04`). Not raised again.

## 4. Non-Conformity Register (`A04 (v2.0.0) §5.2.2`)

| Finding ID | Affected Item | Violated Clause / Check ID | Severity | Assigned Owner | Due Date | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `F-102-01` | Audit process | `A04 §5.1.2` | `Major` | Hary Irfantri | `2027-01-14` | `Closed` |
| `F-102-02` | `G03`, `E05`, `E01`, `D01`, `D03`, `TPL-G01-01`, `PUB-04`, `PUB-05`, `Library-Index.md` | `A02 §5.5.1`; `G03 §5.2.3`, `G03-C11`; `E05 §5.9.2` | `Major` | Hary Irfantri | `2027-01-14` | `Closed` |
| `F-102-03` | `H02` | `H02 §5.1.2` / `H02-C1` | `Major` | Hary Irfantri | `2027-01-14` | `Closed` |
| `F-102-04` | `G01` | `G01 §5.5.10` / `G01-C5` | `Major` | Hary Irfantri | `2027-01-14` | `Closed` |
| `F-102-05` | `AGENTS.md`, Gemini (Task) block | `H02 §5.4.7`, `§5.8.7` | `Major` | Hary Irfantri | `2027-01-14` | `Closed` |
| `F-102-06` | `E01`, `B05` | `E01 §5.2.1`, `B05 §5.2.1` | `Major` | Hary Irfantri | `2027-01-14` | `Closed` |
| `F-102-07` | `TPL-G01-08` | `H02 §5.8.3` | `Minor` | Hary Irfantri | `2027-01-23` | `Closed` |
| `F-102-08` | `Library-Index.md` Section 3, `G02`, `E04`, documentation chapters 1, 2 and 4 | `A01 §5.9.3` | `Minor` | Hary Irfantri | `2027-01-23` | `Closed` |
| `F-102-09` | `PUB-05`, `G03` | Editorial | `Minor` | Hary Irfantri | `2027-01-23` | `Closed` |
| `F-102-10` | `A01`, `A02` | Editorial | `Minor` | Hary Irfantri | `2027-01-23` | `Closed` |
| `F-102-11` | `standards-release-gate` skill | `A01 §5.7.5` | `Minor` | Hary Irfantri | `2027-01-23` | `Closed` |

**Severity.** A defect that changes what a `SHALL` clause or a Section 6 check requires, read literally, is `Major`. One that sits in notes or guidance, where the governing rule is clear elsewhere, is `Minor`. The subagents proposed `Minor` for `F-102-02` to `F-102-05`; this record rates them higher, because `Minor` requires zero normative impact (`A04 §5.2.1`).

### 4.1 Evidence and Proposed Remediation

* **`F-102-01`:** four revisions of `2026-11-28` had no audit by `2026-12-18`. This audit now covers them. Proposed: open an audit issue as part of every `MAJOR` release, as a step in the `standards-release-gate` skill.
* **`F-102-02`:** `G03 §5.2.3` and `G03-C11` require registration in `tools/product-inspections.json`, and `E05 §5.9.2` names `tools/pdf_finish.py`. The directory is `08_Tools/` since `REC-A04-080`. The same path remains in notes and tables of the other listed items, and in `standards-pageworks/AGENTS.md`. Proposed: replace the paths.
* **`F-102-03`:** `H02-C1` requires the separate-identity model "wherever agents may merge `R0`". `H02 §5.1.2` requires it only for the value `R0 only`, and its note exempts `on authorization`. Read literally, the check fails a compliant repository. Proposed: name the value `R0 only` in the check.
* **`F-102-04`:** `G01-C5` requires the view with every chat response where the tool is connected. It omits the fallback of `§5.5.10` for a tool that is unavailable or fails. Proposed: add the fallback.
* **`F-102-05`:** the block tells the agent to merge a pull request that the Repository Owner names, without the `R2` warning and repeated instruction. `AGENTS.md` §2 states the full rule and prevails, but the pasted text alone directs a breach. Proposed: add a short `R2` line.
* **`F-102-06`:** `E01 §5.2.1` and `B05 §5.2.1` rely on `B03 §5.2.2` for legibility. Until `B03 (v3.0.0)` that clause set minimum sizes. It now sets the application interface scale and refers formal documents back to `E01`, so running headers and diagram labels have no minimum there. Proposed: state the minimum in `E01` and `B05`, or cite a clause that has one.
* **`F-102-07`:** the template says a Restricted Action needs written authorization "on the issue or pull request". `H02 §5.8.3` has the agent record there what the Repository Owner said in the session. Proposed: reword.
* **`F-102-08`:** these places still describe the retired Google Drive mirror or archive suffixes as current. `REC-A04-087` §4 reported none outside a known note in `G02`, so its search was incomplete. That record stays unchanged. Proposed: remove or correct the text.
* **`F-102-09`:** `PUB-05` §11 and a note in `G03 §5.8` name `A04 (v1.3.0)`. The rules they describe are unchanged. Proposed: drop the version.
* **`F-102-10`:** `A02 §5.5` still describes the move to `07_Documentation/` and `08_Tools/` as pending, and `A01 §5.4.4` lists the active series `G` and `H` as reserved. Proposed: correct both at the next revision.
* **`F-102-11`:** the skill lists `PUB-01` to `PUB-04` for refresh and omits `PUB-05`. Proposed: add it.

No clause changes under this record. Each remediation needs its own issue and version increment.

### 4.2 Closure Evidence Accepted (`A04 §5.2.3`)

Prepared by Claude (Code / Web) on `2026-12-24` in [#369](https://github.com/Irvantri-Standards/standards-design/issues/369). The Approver accepted this evidence on `2026-12-24` (Section 6).

| Finding ID | Evidence | Limit |
| :--- | :--- | :--- |
| `F-102-01` | `.agents/skills/standards-release-gate/SKILL.md` §6 requires an audit issue in the same session as every `MAJOR` release, with the start date. `test_agent_shims.py` checks that the step stays. | It is an instruction to agents. No check detects a missing audit issue. |
| `F-102-05` | The Gemini (Task) block in `AGENTS.md` §5 states the `R2` warning and repeated instruction. `test_agent_shims.py` checks the line. | It takes effect in Gemini only after the Repository Owner pastes the updated block there. |
| `F-102-11` | §2 of the same skill lists `PUB-01` to `PUB-05`. `test_agent_shims.py` compares the range with `04_Publications/`. | None. |

### 4.3 Closure Evidence Accepted for Issue #368 (`A04 §5.2.3`)

Prepared by Claude (Code / Web) on `2026-12-24` in [#368](https://github.com/Irvantri-Standards/standards-design/issues/368). The Approver accepted this evidence on `2026-12-24` (Section 6).

| Finding ID | Evidence | Limit |
| :--- | :--- | :--- |
| `F-102-02` | `G03 (v1.2.1)`, `E05 (v2.2.3)`, `E01 (v2.8.0)`, `D01 (v1.4.1)`, `D03 (v2.2.1)`, `TPL-G01-01`, `PUB-04 (v1.4.2)`, `PUB-05 (v1.21.1)` and `Library-Index.md` name `08_Tools/`. A text search finds the old path only in history, test data, older-revision support and the migration note of `A02 §5.5.1`. | Resolved downstream in [Pageworks #346](https://github.com/Irvantri-Standards/standards-pageworks/pull/346) at `de14e0b`. All four active references now point to `08_Tools/product-inspections.json`. |
| `F-102-03` | `H02-C1` in `H02 (v3.1.0)` names the value `R0 only`, as `§5.1.2` does. | None. |
| `F-102-04` | `G01 (v8.0.0)` `§5.5.10` and `G01-C5` both require complete text with or without a view (#372). `REC-A04-105` §4.2 confirms the wording. | Behavior on every host is not shown. |
| `F-102-06` | `E01 (v2.8.0) §5.2.1` sets `8 pt` for running headers and footers and `7 pt` for a header status banner. `B05 (v1.3.0) §5.2.1` sets `9 pt` in print or `12 px` on screen for diagram labels. The Repository Owner chose these values on `2026-12-24` ("Use current sizes"). | Sizes in use were read from the `standards-pageworks` styles at `a8dfab9` and from tracked `SVG` files, not measured in an exported `PDF`. |
| `F-102-07` | `TPL-G01-08` describes the authorization record as `H02 §5.8.3` does (#372). `REC-A04-105` §4.2 confirms the wording. | None. |
| `F-102-08` | `Library-Index.md` Section 4, `G02 (v2.0.1) §2.1`, `E04 (v2.4.3) §2.2` and documentation chapters 1, 2 and 4 no longer describe the mirror or archive suffixes as current. The stale register text was in Section 4, not Section 3. | None. |
| `F-102-09` | `PUB-05 (v1.21.1)` §11 and two notes in `G03 (v1.2.1)` cite `A04` without a version. | None. |
| `F-102-10` | `A02 (v6.2.0) §5.5.1` and `A02-C5` state the two layers as active. `A01 (v6.0.1) §5.4.4` lists only series `F` as reserved. | None. |

## 5. Not Covered

`TPL-G01-09` to `TPL-G01-11`, `TPL-G02-*` and `TPL-H01-*` were checked by script only. `PUB-01` was searched for retired terms, not read. Live GitHub settings were not checked. `G01 §5.12` and `H01 §5.10` are not assessed before their Conformance Date of `2027-03-05`.

## 6. Closure Verification (`A04 (v2.0.0) §5.2.3`, `§5.1.7`)

* **Audit Outcome:** 11 findings: 6 `Major`, 5 `Minor`, 0 `Critical`. All `Closed` on `2026-12-24`.
* **Automated Check:** `python3 08_Tools/library_checks.py` passed with zero failing findings. The continuous integration (`CI`) `library-checks` run [`51501802021`](https://github.com/Irvantri-Standards/standards-design/actions/runs/51501802021) on commit `85f04e5` completed with `success` (`A04 §5.1.7`).
* **Closure decision (`2026-12-24`).** Hary Irfantri accepted the evidence in §4.2 for `F-102-01`, `F-102-05` and `F-102-11` and in §4.3 for the other eight findings. The merged corrections are [#371](https://github.com/Irvantri-Standards/standards-design/pull/371), [#372](https://github.com/Irvantri-Standards/standards-design/pull/372) and [#375](https://github.com/Irvantri-Standards/standards-design/pull/375).
* **Accepted limitations.** The audit process relies on agents opening the issue. Installation of the Gemini instructions, behavior on every host and text sizes in exported PDFs remain unverified. The original scope exclusions in Section 5 still apply.
* **Decision source.** ChatGPT (Codex) recorded the Approver’s instruction in the session on `2026-12-24` under `A04 §5.2.3` and `G03 §5.7.5`.

> I accept the closure evidence for all eleven REC-A04-102 findings and all four REC-A04-105 findings, including the documented limitations.

* **Approver:** Hary Irfantri
