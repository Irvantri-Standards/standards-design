# REC-A04-078 — Documentation and Tools Controlled Layers Decision

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-078` |
| **Record Type** | Decision Record |
| **Date** | `2026-12-14` |
| **Status** | `Approved` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v4.0.0)`, `A02 (v5.0.0)`, `A04 (v1.3.0)`, `Library-Index.md (v2.6.0)` |
| **Supersedes** | `None` |
| **Expiry Date** | `None` |

## 1. Context

`A01 (v3.0.1) §5.9.3` and `A02 (v4.1.0) §5.5.1` cap the active controlled library tree at `01_Standards/` through `06_Dependencies/`, while `A02 §2.2` excludes `tools/` and does not cover `docs/`. In practice, `tools/` is already an `R2` path in `.github/CODEOWNERS` governing controlled builds and verification evidence (`H01`, `A04`), and pull requests `#241`, `#243`, and `#245` established a nested-README navigation pattern across `README.md`, `CONTRIBUTING.md`, `docs/contributor-handbook.html`, and `tools/`. Because GitHub is the public Authoring Repository (`A01 §5.9.1`) and Google Drive (`Standards Design`, folder ID `[removed]`) is the private one-way backup Distribution Mirror (`A01 §5.9.3`), promoting documentation and tooling into `07_Documentation/` and `08_Tools/` keeps the backup complete under one controlled-layer rule.

## 2. Decision

### 2.1 What changes

| Item | Decision | Clause |
| :--- | :--- | :--- |
| **`07_Documentation/` layer** | Controlled and backed up to Google Drive. Holds hub `README.md` plus ordered `NN_Title-Words/` chapters (`01_Getting-Started/`, `02_Standards-Map/`, `03_Assets-and-Tokens/`, `04_Governance-and-Records/`, `05_Release-and-Publication/`), with ephemeral working plans kept separate (for example `99_Plans/`) or retired post-merge. `docs/contributor-handbook.html` stays in `07_Documentation/` rather than promoting to `04_Publications/PUB-06`. | `A01 §5.9.3`, `A02 §5.5.1`, `§5.5.6` |
| **`08_Tools/` layer** | Controlled and backed up to Google Drive. Holds hub `README.md` plus lowercase `kebab-case/` domain subfolders (`ci-evidence/`, `drive-publication/`, `e2e/`, `pdf-finish/`, `platform-assessment/`, `platform-registry/`, `release-prep/`, `tests/`, `fixtures/`) and `snake_case.py` modules, exempted from `CODE_Title-Words.ext` on the `06_Dependencies/` precedent (`A02 §5.5.4`). | `A01 §5.9.3`, `A02 §5.5.1`, `§5.5.6` |
| **Nested README contract** | Root `README.md`, root `CONTRIBUTING.md`, and non-vendored `README.md` files in `07_Documentation/` and `08_Tools/` use the official light and dark Parent-Endorsed Lockups (`AST-B01-03` and `AST-B01-04`), a breadcrumb chain back to root `README.md` (including the layer hub where applicable), and checked relative links. | `A02 §5.5.7` |
| **Root numbering blocks** | `01`–`89` identify active controlled layers; `90`–`99` are reserved for Drive-mirror operational and archive directories (`97_Journals/`, `99_Archive/`). | `A02 §5.5.5` |
| **Layer registration** | Register the layer hubs (`07_Documentation/README.md`, `08_Tools/README.md`) as uncoded paths in `Library-Index.md` rather than assigning `AST-` or `TPL-` codes to every script or chapter README. | `A02 §5.5.6` |
| **Drive backup mirror scope** | Expands `ACTIVE_TOP` to `Library-Index.md` and `01_Standards/` through `08_Tools/` (Git-tracked files only) upon the follow-up migration cutover. | `A01 §5.9.3` |

### 2.2 What does not change

| Item | Stays as-is | Why |
| :--- | :--- | :--- |
| **GitHub-only host & agent scaffolding** | `.github/`, `.agents/`, `.claude/`, `Makefile`, `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `package.json`, `pyproject.toml`, root `README.md`, and root `CONTRIBUTING.md` stay GitHub-only and are not mirrored to Drive. | Host automation, agent instructions, and repo entrypoints belong to the Authoring Repository (`A02 §2.2`). |
| **Six-layer Drive mirror before cutover** | Until issue `#247` merges, `docs/` and `tools/` remain in place and the Drive mirror retains `Library-Index.md` plus `01_Standards/`–`06_Dependencies/`. | Matches the `REC-A04-040` two-step staged cutover so tooling and mirror state stay consistent. |
| **Historical `05_Records/` and `99_Archive/`** | Existing records preserve the `docs/` and `tools/` paths they originally recorded; `99_Archive/` remains append-only. | Terminal records are immutable (`A04 §5.5.3`, `A01 §5.7.3`). |

### 2.3 Consequential normative amendment

Promoting `docs/` and `tools/` into `07_Documentation/` and `08_Tools/` alters the active controlled tree and mirror scope in `A01 §5.9.3` (`A01-C11`) and the repository directory layout, scope, numbering, and naming rules in `A02 §2.1`–`§2.2`, `§5.5.1`, `§5.5.5`, new `§5.5.6`–`§5.5.7`, and `A02-C5`. Under `A01 §4` and the `REC-A04-040` precedent, both standards increment `MAJOR`: `A01 (v4.0.0)` and `A02 (v5.0.0)` land together with this Decision Record ahead of the mechanical move.

### 2.4 Sequencing

| Step | Scope | Risk |
| :--- | :--- | :--- |
| **1. Decision & normative amendments (`#246`)** | Record `REC-A04-078`, release `A01 (v4.0.0)` and `A02 (v5.0.0)`, refresh `PUB-01`, `PUB-02`, `PUB-03`, and `PUB-05`, and sync `Library-Index.md (v2.6.0)` and `README.md` with Pre-Release Gate `REC-A04-079`. | `risk:R2` |
| **2. Mechanical migration & enforcement (`#247`)** | After `#246` merges to `main`, execute `git mv docs 07_Documentation` and `git mv tools 08_Tools`, create `07_Documentation/README.md` and missing `08_Tools/` domain READMEs, register both layer hubs in `Library-Index.md`, update `ACTIVE_TOP` in `publish_drive.py` and active path references across workflows/configs, and enforce naming and nested-README checks in `library_checks.py`. | `risk:R2` |
| **3. Post-cutover Drive mirror check** | Confirm `drive-mirror.yml` runs cleanly on the `#247` merge commit with zero drift across `Library-Index.md` and `01_Standards/`–`08_Tools/`. | `A01 §5.9.3` |

## 3. Dependent Items (`A01 §5.5.3`, `§5.6.3`)

| Item | Action |
| :--- | :--- |
| `A01` | `Major` amendment (`v4.0.0`): `§5.9.3`, `A01-C11` |
| `A02` | `Major` amendment (`v5.0.0`): `§2.1`–`§2.2`, `§5.5.1`, `§5.5.5`, `§5.5.6`–`§5.5.7`, `A02-C5` |
| `PUB-01`, `PUB-02`, `PUB-03`, `PUB-05` | Errata refreshes (`v2.2.16`, `v2.11.4`, `v1.6.5`, `v1.9.4`) synchronizing source manifests to `A01 (v4.0.0)` and `A02 (v5.0.0)` |
| `Library-Index.md` & `README.md` | Synced to `v2.6.0` on `2026-12-14` (`A01 §5.8.1`) |
| `07_Documentation/`, `08_Tools/`, `.github/`, `Makefile`, `AGENTS.md`, `CONTRIBUTING.md`, `Library-Index.md` hubs | Deferred to issue `#247` after `#246` merges to `main` |

## 4. Review Triggers

Revisit this decision if any of the following occurs:

* Issue `#247` does not complete the directory migration, hub registration, and publisher cutover, leaving `A01`/`A02` staged past the active milestone.
* `07_Documentation/` or `08_Tools/` paths cannot preserve build, verification, or one-way Google Drive mirror behavior without drift.
* `docs/contributor-handbook.html` is later proposed for promotion to a numbered Compiled Publication (`PUB-`).

## 5. Approver Sign-Off

| Role | Name | Date | Decision |
| :--- | :--- | :--- | :--- |
| **Owner** | Hary Irfantri | `2026-12-14` | Submitted |
| **Approver** | Hary Irfantri | `2026-12-14` | Approved |

Merging the release pull request that adds this record records Approver sign-off (`A01 §5.9.2`).

> **Redaction, 2026-12-24 (#364):** the retired Google Drive mirror's folder ID was removed (`G03 §5.6.5`). The record is otherwise unchanged.
