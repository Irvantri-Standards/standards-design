# REC-A04-040 — GitHub Repository Flatten and Rename Decision

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-040` |
| **Record Type** | Decision Record |
| **Date** | `2026-12-06` |
| **Status** | `Approved` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v3.0.0)`, `A02 (v4.0.0)`, `A04 (v1.2.1)`, `C02 (v1.4.0)`, `Library-Index.md (v2.3.2)` |
| **Supersedes** | None |
| **Expiry Date** | `None` |

## 1. Context

The Authoring Repository (`A01 §5.9.1`) today nests every controlled item one level inside a `Standards Design/` directory on `main`, inside the GitHub repository `haryirfantri/irvantri-standards`. The Google Drive Distribution Mirror (`A01 §5.9.3`) is already flat: its root folder, itself named `Standards Design` (folder ID `[removed]`), holds `01_Standards/` through `06_Dependencies/` directly, with no further nesting. The GitHub side carries a redundant directory layer that the Drive side does not.

The Repository Owner proposed (`2026-12-06`) renaming the GitHub repository to `standards-design` and moving every file out of `Standards Design/` to the repository root, deleting that directory, so the two sides of the hybrid architecture (`A01 §5.9`) match. This record captures that decision, what it changes and does not change, and what it requires of `A01` and `A02` as a result.

## 2. Decision

### 2.1 What changes

| Item | Change | Clause |
| :--- | :--- | :--- |
| GitHub repository | Renamed `haryirfantri/irvantri-standards` → `haryirfantri/standards-design` | `A01 §5.9.1` (Authoring Repository definition) |
| Repository tree | Every file under `Standards Design/` moved to the repository root via `git mv`; the `Standards Design/` directory is deleted | `A01 §5.9.1`, `A02 §5.5.1` |
| `tools/publish_drive.py` | `LIB = ROOT / "Standards Design"` becomes `LIB = ROOT`, so the Authoring Repository root maps 1:1 to the Drive root folder | `A01 §5.9.3` |
| Tooling, CI, templates, `AGENTS.md`/`CLAUDE.md`/`GEMINI.md`, `README.md`, `CODEOWNERS` | Every `Standards Design/`-prefixed path reference, and the old repository slug, updated to match | `G01 §5.8.1`–`§5.8.6` |

### 2.2 What does not change

| Item | Stays as-is | Why |
| :--- | :--- | :--- |
| The name "Standards Design" | Remains the short name of the `Irvantri Standards Design System` Tier 2 offering (`C02 §5.3.2`) and the name of the Google Drive Distribution Mirror folder, unchanged ID `[removed]` (`A01 §5.9.3`) | The decision moves where files sit in the GitHub tree; it does not retire or rename the offering or the Drive mirror |
| Git history | Preserved with `git mv`, not delete-and-recreate, so `git log --follow` and blame survive the move | `A01 §5.7.2` (Git history as canonical record) |
| `05_Records/` content already written | Historical records that narrate "Standards Design" as the prior GitHub subfolder or as the pre-unification Drive fork (e.g. `REC-A04-016`) are not rewritten | `A04 §5.5.3` (terminal records immutable) |
| `99_Archive/` on Drive | Untouched; the flatten is a working-tree and Authoring Repository change only | `A01 §5.9.3` |

### 2.3 Consequential normative amendment

`A01 §5.9.1` currently reads: *"The Authoring Repository of Record SHALL be the GitHub repository `haryirfantri/irvantri-standards` (`Standards Design/` directory on the `main` branch). Only controlled items committed to `main` inside `Standards Design/` SHALL count as active binding editions of this library."* This names both the old repository and the subfolder nesting as binding text, so the flatten and rename cannot land as a tooling-only change: `A01 §5.9.1` (and its Definitions entry for "Authoring Repository" in `§4`, and conformance check `A01-C11`) must be amended to name `haryirfantri/standards-design` and drop the "inside `Standards Design/`" qualifier.

`A02 §4` (Scope) and `§5.5.1` normatively define the active directory layout as living "inside `Standards Design/`" and separately scope "repository-root automation directories (`tools/`, `.github/`) outside `Standards Design/`" — the very distinction this decision erases. `A02 §5.5.1`'s directory tree diagram, `§5.7.4`, and conformance check `A02-C5` need the same amendment.

Altering a `SHALL` requirement is a Breaking Change (`A02 §4` Definitions) and a `Major` revision by this library's own precedent — `A01 v2.0.0` and `A02 v2.0.0` were both `Major` bumps for the inverse change (nesting the library inside `Standards Design/` in the first place, per `REC-A04-016`). This decision is adopted on the condition that `A01` and `A02` receive matching `Major` amendments before or together with the file move, not after. That condition is satisfied by this record: `A01 (v3.0.0)` and `A02 (v4.0.0)` land in the same pull request as this record, per the Step 2 sequencing below.

### 2.4 Sequencing

| Step | Scope | Risk |
| :--- | :--- | :--- |
| 1. Repository rename | `haryirfantri/irvantri-standards` → `haryirfantri/standards-design` on GitHub; fix hardcoded repository-name references in docs | Done (`#75`) |
| 2. This Decision Record + the `A01`/`A02` amendments | Land together in one pull request, per `G01 §5.7.1`/`§5.7.3` (a `REC-` satisfies the Decision Record requirement in the Authoring Repository) | Done (this record) |
| 3. The file move | `git mv` every file out of `Standards Design/` to root; delete the directory; update `tools/`, `.github/`, templates, `AGENTS.md`/`CLAUDE.md`/`GEMINI.md`, `README.md`, `CODEOWNERS` path references; re-run `make check` and `publish_drive.py --dry-run` before merge | `risk:R2`, mechanical, kept free of any unrelated change (`G01` scope discipline) |
| 4. Post-merge | `tools/bump.py` per `A01 §5.7`/`A04 §5.1.5`–`§5.1.7` gate, then `publish_drive.py --dry-run`, `--apply`, `--dry-run --fail-on-drift` | Verifies the Drive mirror still matches after the rename and flatten |

## 3. Dependent Items (`A01 §5.5.3`, `§5.6.3`)

| Item | Action |
| :--- | :--- |
| `A01` | `Major` amendment: `§5.9.1` repository name and subfolder qualifier, `§4` Authoring Repository definition, `A01-C11` |
| `A02` | `Major` amendment: `§4` Scope, `§5.5.1` directory layout, `§5.7.4`, `A02-C5` |
| `tools/publish_drive.py` | `LIB = ROOT / "Standards Design"` → `LIB = ROOT`; re-verify diffing and archive-copy logic against the flat tree |
| `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `README.md`, `.github/CODEOWNERS`, `.github/pull_request_template.md`, `tools/README.md`, every script under `tools/` and its tests | Repository-name and `Standards Design/`-prefixed path references updated to match |
| `Library-Index.md` | Register header and any repository-name mentions synced on the same calendar date as the `A01`/`A02` releases (`A01 §5.8.1`) |
| `C02` | No change: the Tier 2 offering registration and short name "Standards Design" are explicitly preserved (`§2.2`) |
| `05_Records/` history (e.g. `REC-A04-016`) | No change: terminal records stay immutable (`A04 §5.5.3`) |

## 4. Review Triggers

Revisit this decision when any of the following occurs:

* The file move (Step 3) is not completed within 90 days of the `A01`/`A02` amendment landing, leaving the standards and the tree out of step.
* `publish_drive.py --dry-run --fail-on-drift` reports drift against the Google Drive Distribution Mirror after the flatten.
* A future decision proposes retiring or changing the "Standards Design" offering name itself (`C02 §5.3.2`) — distinct from this decision, which does not touch it.

## 5. Approver Sign-Off

| Role | Name | Date | Decision |
| :--- | :--- | :--- | :--- |
| **Owner** | Hary Irfantri | `2026-12-06` | Submitted |
| **Approver** | Hary Irfantri | `2026-12-06` | Approved |

Merging the pull request that adds this record records Approver sign-off (`A01 §5.9.2`).

> **Redaction, 2026-12-24 (#364):** the retired Google Drive mirror's folder ID was removed (`G03 §5.6.5`). The record is otherwise unchanged.
