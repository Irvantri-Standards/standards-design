# REC-A04-083 — Consolidated Platform Registry Pilot Decision

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-083` |
| **Record Type** | Decision Record |
| **Date** | `2026-12-16` |
| **Status** | `Approved` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v4.0.0)`, `A04 (v1.3.0)`, `G01 (v4.2.0)`, `H02 (v2.0.0)`, `Library-Index.md (v2.6.5)` |
| **Supersedes** | `None` |
| **Expiry Date** | `None` |

## 1. Context

`G01 (v4.2.0) §§5.2.17–5.2.21` and `TPL-G01-11 (v0.2.0) §4` (approved in PR `#266` / `REC-A04-082` at `7d85b735a36e013d2fbf8a506a853ff28bb9cadf`) introduced an optional consolidated platform capability assessment model. The existing single-repository registry (`08_Tools/platform-registry/registry.json`, schema `1.0.0`, `G01 v4.1.0`) enforces unique `(operation, mode)` pairs per platform name, single-repository acceptance scope, `PA-YYYYMMDD-NNN` report IDs, and dual SHA-256 digests (`fixture_digest` and `evidence_digest`). Standards Array Framework (`Irvantri-Standards/standards-array-framework`, baseline `51d60e8c8d20f0fed9725f1b41a43cd024a71863`) holds repository-specific `PA-SAF-*` Owner decisions and issue-comment evidence snapshots that cannot be coerced into schema `1.0.0` without breaking existing contracts or fabricating integrity digests.

Issue `#267` proposed a pilot covering **Standards Design** and **Standards Array Framework (SAF)** only. On `2026-12-16`, the Repository Owner and Approver approved the companion-ledger architecture, exact seven-path implementation scope, and routine `Library-Index.md` errata increment to `v2.6.4` (`#267#issuecomment-7759045835`), while keeping consolidated activation disabled and requiring separate review before any downstream adoption or new acceptance.

## 2. Decision

### 2.1 Companion contract and compatibility policy

| Item | Decision | Clause |
| :--- | :--- | :--- |
| **Companion ledger** | Add opt-in central ledger `08_Tools/platform-registry/consolidated.json` with explicit `schema_id` `irvantri.platform-assessment-ledger`, `schema_version` `1.0.0`, `g01_version` `4.2.0`, catalog `TPL-G01-11 (v0.2.0)` at `7d85b735a36e013d2fbf8a506a853ff28bb9cadf`, and `pilot_status` `active` (activated by separate Owner approval after PR `#268` merged at `4bd70d8d16cf4bd9360a953b6e532baac4f019f7`). | `G01 §5.2.17–§5.2.21` |
| **Read-only tooling** | Add standard-library-only validator, inventory, review-due, and fail-closed resolver `08_Tools/platform-registry/consolidated.py` with no network access, subprocess execution, repository mutation, automatic promotion, or permission grants. | `G01 §5.2.8`, `§5.2.19`, `H02 §5.4` |
| **Legacy preservation** | Keep `08_Tools/platform-registry/registry.json`, `08_Tools/platform-registry/registry.py`, `08_Tools/tests/test_platform_registry.py`, `AGENTS.md`, and `08_Tools/platform-assessment/` byte-unchanged. They remain authoritative for single-repository registrations and ordinary preflight routing (`G01 §5.2.15`) until a separate major-version migration or activation is explicitly approved. | `G01 §5.2.13`, `§5.2.15` |
| **Pilot repository boundary** | Restrict pilot repositories strictly to `Irvantri-Standards/standards-design` and `Irvantri-Standards/standards-array-framework`. `standards-pageworks` and `standards-bridgeworks` remain out of scope; any unauthorized repository fails closed. | `G01 §5.2.17`, `§5.2.18` |
| **Surface separation** | Keep `ChatGPT (Web)` and SAF `Codex (Cloud)` distinct with explicit prohibited-alias lists; never alias `Codex (Cloud)` to Standards Design `ChatGPT (Codex)` or historical `Codex` registrations. | `G01 §5.2.5`, `§5.2.18` |
| **Deterministic IDs** | Derive claim IDs deterministically from `(repo_key, surface_key, assessment_id, operation, mode, target_slug)` with canonical key tuples and wildcard rejection; namespace evidence IDs as `<assessment_id>@<version>/<local_id>` and decision IDs from `<repo_key>.owner.<comment_id>`. | `G01 §5.2.19` |
| **Safety & integrity** | Bind every assessment to a `safety_snapshots` record requiring both `CAP-SAFE-01` and independent `CAP-SAFE-02` PASS results. Preserve actual provenance (`sealed_report_sha256`, `git_blob_sha`, `reviewed_issue_comment_snapshot`, or `none`); missing integrity stays `unverified` and never fabricates digests. | `G01 §5.2.18`, `§5.2.20`, `TPL-G01-11 §4` |
| **Fail-closed resolution** | Require `pilot_status: active`, exact local profile commit/decision pins, and verified current context; otherwise fail closed as `unverified` (never `PASS`) while exposing historical disposition separately. Enforce local prohibition precedence, explicit dependency DAG cycle/invalidation traversal, revocation events, and per-claim expiry without resetting dates. | `G01 §5.2.19`, `§5.2.20` |

### 2.2 Initial source-mapping inventory (reference import only; no new acceptance)

| Source assessment | Repository and surface | Mapped claims | Original dates | Disposition |
| :--- | :--- | :--- | :--- | :--- |
| `PA-20261212-001` (`#141#issuecomment-7645618549`) | Standards Design · `ChatGPT (Web)` | 9 accepted direct conditional + 2 blocked (`CAP-EXEC-02`, `CAP-CI-02`) | Verified `2026-12-12`, due `2027-03-12` | Preserved verbatim by reference |
| `PA-SAF-20261215-001` (`SAF#6#issuecomment-7725929143`) | SAF · `ChatGPT (Web)` | 4 accepted direct conditional (corrected `E-03` synthetic sum; Issue `#6` only) | Verified `2026-12-15`, due `2027-03-15` | Preserved verbatim by reference |
| `PA-SAF-20261215-002` (`SAF#9#issuecomment-7726172676`) | SAF · `Codex (Cloud)` | 2 accepted direct conditional (public text and existing CI logs only) | Verified `2026-12-15`, due `2027-03-15` | Preserved verbatim by reference |
| `PA-SAF-20261216-003` (`SAF#28#issuecomment-7757872995`, `#issuecomment-7758090952`, Owner decision `#issuecomment-7759777525`) | SAF · `ChatGPT (Web)` | 3 accepted direct conditional (`READ:repo`, `CI:github-actions:read`, `GH:issue` `#28` only) + 1 blocked (`CAP-EXEC-01`) | Verified `2026-12-16`, due `2027-03-16` | Accepted by Owner decision `saf.owner.7759777525`; `CAP-EXEC-01` stays `BLOCKED` |

Earliest recorded review deadline across all imported source decisions is `2027-03-12`, subject to earlier event-driven lapse triggers (`G01 §5.2.12`).

### 2.3 Rollback and activation boundaries

* **Activation & pinning boundary:** Consolidated pilot activation (`pilot_status: active`) was approved separately by the Repository Owner after PR `#268` merged at `4bd70d8d16cf4bd9360a953b6e532baac4f019f7` (`library-checks` run `49721004428`, `drive-mirror.yml` run `49721508065`). Downstream SAF reliance still requires SAF's Phase 2 local profile commit/decision pins; no permission expansion or `G03` Inspector qualification is granted (`G01 §5.2.8`).
* **Rollback (`G01 §5.2.19`):** If a future central mapping or revision is found faulty, maintainers restore the last still-valid pinned central commit SHA while honoring every subsequent revocation event and local restriction; rollback never restores a revoked decision or resets review deadlines.
* **Consequential text search (`G01 §5.7.2`):** Searched `08_Tools/platform-registry/` and `AGENTS.md`; no existing single-repository text is superseded while the companion pilot remains inactive (`08_Tools/platform-registry/README.md` adds companion documentation alongside legacy documentation).

## 3. Dependent Items (`A01 §5.5.3`, `§5.5.6`)

| Item | Action |
| :--- | :--- |
| `08_Tools/platform-registry/consolidated.json` | Companion pilot ledger (`irvantri.platform-assessment-ledger`, schema `1.0.0`, 21 claims: 18 accepted, 0 pending, 3 blocked; `pilot_status: active`) |
| `08_Tools/platform-registry/consolidated.py` | Created stdlib-only read-only validator, inventory, review-due, and resolver CLI |
| `08_Tools/tests/test_consolidated_registry.py` | Discoverable unit tests covering structural, migration, resolver, safety, and compatibility criteria |
| `08_Tools/platform-registry/README.md` | Documented companion contract, CLI, limits, migration policy, and rollback while keeping legacy docs intact |
| `Library-Index.md` & `README.md` | Routine errata `v2.6.4` → `v2.6.5` updating `REC-A04-083` to `Approved` (`A01 §5.5.6`) and generated `README.md` sync |
| Downstream SAF profile pinning and Phase 3 gap assessments | Tracked as separate SAF Phase 2 PR and Phase 3 handoffs (Issue `#267`) |

## 4. Review Triggers

Revisit this decision if any of the following occurs:

* Earliest source review deadline (`2027-03-12`) approaches or any `PA-20261212-001` / `PA-SAF-*` lapse trigger fires.
* Consolidated activation (`pilot_status: active`), downstream SAF pinning, or retirement of legacy schema `1.0.0` is proposed.
* Additional repositories (such as `standards-pageworks` or `standards-bridgeworks`) are proposed for inclusion.

## 5. Approver Sign-Off

| Role | Name | Date | Decision |
| :--- | :--- | :--- | :--- |
| **Owner** | Hary Irfantri | `2026-12-16` | Architecture and scope approved (`#267#issuecomment-7759045835`); PR `#268` merged at `4bd70d8d16cf4bd9360a953b6e532baac4f019f7` (`library-checks` `49721004428`, `drive-mirror.yml` `49721508065`) |
| **Approver** | Hary Irfantri | `2026-12-16` | Approved `REC-A04-083`, `PA-SAF-20261216-003` conditional acceptance (`saf.owner.7759777525`), and `pilot_status: active` (no permission expansion) |

This record is `Approved` following Repository Owner review and measured verification (`A01 §5.5.6`, `A01 §5.9.2`, `A04 §5.1.7`).
