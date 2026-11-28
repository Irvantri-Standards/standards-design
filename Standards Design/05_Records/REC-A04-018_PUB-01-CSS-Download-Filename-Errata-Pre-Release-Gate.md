# REC-A04-018 — PUB-01 CSS Download Filename Errata Pre-Release Gate

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-018` |
| **Record Type** | Pre-Release Gate |
| **Date** | `2026-11-28` |
| **Status** | `Closed` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v2.0.0)`, `A02 (v2.0.0)`, `A04 (v1.2.1)`, `D01 (v1.0.4)`, `Library-Index.md (v2.0.2)` |
| **Expiry Date** | `None` |

## 1. Review Scope & Trigger

This Governance Record (`REC-`) documents the Pre-Release Gate (`A04 (v1.2.1) §5.1.2`, `§5.1.5`) for the items below, released together with `Library-Index.md (v2.0.2)`:

| Item | Change | Version Gated |
| :--- | :--- | :--- |
| `PUB-01` | Errata `v2.1.1`: corrected the CSS token download filename from `AST-D01-01_Design-Tokens.css` to `AST-D01-02_Design-Tokens.css` and resynchronized embedded `GENERATED_CSS` and `GENERATED_JSON` via `tools/sync_pub01.py`. | `v2.1.1` |
| `Library-Index.md` | Errata `v2.0.2`: updated `PUB-01` row in Section 6 and registered `REC-A04-018` in Section 7 (`A01 §5.5.6`, `§5.8.1`). | `v2.0.2` |

**Trigger.** Inspection of `04_Publications/PUB-01_Brand-and-Design-System-Guide.html` on `2026-11-28` found the CSS download button emitted `AST-D01-01_Design-Tokens.css` instead of `AST-D01-02_Design-Tokens.css`. The Owner approved fixing the errata using `tools/sync_pub01.py`.

## 2. Method

* **Automated check:** `python3 tools/library_checks.py --report-dir check-report` and `python3 -m unittest discover -s tools/tests -v` (35 tests).
* **Targeted drift guards:** `python3 tools/sync_pub01.py --check`, `python3 tools/build_tokens_css.py --check`, `python3 tools/build_document_master.py --check`, `python3 tools/build_readme.py --check`.

## 3. Section 6 Verification (`A04 (v1.2.1) §5.1.6`–`§5.1.7`)

| Item | Check ID | Status | Measured Evidence |
| :--- | :--- | :--- | :--- |
| `PUB-01 (v2.1.1)` | `D01-C3`, `A02-C3` | Pass | `tools/sync_pub01.py --check` passed: embedded `GENERATED_JSON` equals `AST-D01-01_Design-Tokens.json`, embedded `GENERATED_CSS` equals `AST-D01-02_Design-Tokens.css`, and the download trigger uses `AST-D01-02_Design-Tokens.css`. |
| `PUB-01 (v2.1.1)` | `A01-C10` | Pass | `pub-manifest` verified all 23 cited normative standards match live versions in `Library-Index.md` Section 4, with visible precedence notice and compile date `2026-11-28`. |
| `Library-Index.md (v2.0.2)` | `A01-C7`, `A04-C7` | Pass | `register-sync`, `revision-history`, and `readme-sync` (`tools/build_readme.py --check`) passed with zero findings (`README.md` synced to `v2.0.2`, 18 records). |

## 4. Non-Conformity Register (`A04 (v1.2.1) §5.2.2`)

None.

## 5. Closure Verification (`A04 (v1.2.1) §5.2.3`, `§5.1.7`)

* **Gate Verdict:** `Pass`. The items in Section 1 are released as listed (`ERRATA`, in-place update on Google Drive mirror per `A01 §5.5.5`–`§5.5.6`).
* **Automated Check:** `python3 tools/library_checks.py` passed with zero failing findings. The continuous integration (`CI`) `library-checks` run [`46152611345`](https://github.com/haryirfantri/irvantri-standards/actions/runs/46152611345) on commit `b3bc328` completed with `success` (`A04 §5.1.7`).
* **Approver Sign-Off:** Merging the release pull request records Approver sign-off (`A01 §5.9.2`).
* **Approver:** Hary Irfantri
