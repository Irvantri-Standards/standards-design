<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="Standards%20Design/02_Assets/AST-B01-04_Parent-Lockup-White.svg" />
    <source media="(prefers-color-scheme: light)" srcset="Standards%20Design/02_Assets/AST-B01-03_Parent-Lockup.svg" />
    <img src="Standards%20Design/02_Assets/AST-B01-03_Parent-Lockup.svg" alt="Irvantri Standards — A member of Irvantri Group" width="320" />
  </picture>
</p>

# Standards Design

The authoritative standards library and design system of **Irvantri Standards** (`Irvantri Standards Pte. Ltd.`). Turns organizational requirements into controlled normative standards, single-source design tokens, executable authoring templates, and verifiable governance records.

[![Library checks](https://github.com/haryirfantri/irvantri-standards/actions/workflows/library-checks.yml/badge.svg)](https://github.com/haryirfantri/irvantri-standards/actions/workflows/library-checks.yml)

[Start here](#start-here) · [Library inventory](#library-inventory) · [Standards architecture](#standards-architecture) · [Workflow & governance](#workflow--governance) · [Tooling & verification](#tooling--verification) · [Authority & precedence](#authority--precedence)

---

<!-- BEGIN:README-STATUS -->
> **Status:** Approved · **Register:** `v2.3.0` · **Last updated:** 2026-12-05
<!-- END:README-STATUS -->

## Start here

Select the entry point that matches the task:

| Task | Primary entry points |
| :--- | :--- |
| **Browse the full controlled catalog** | [Library Index (`Library-Index.md`)](Standards%20Design/Library-Index.md) — active versions, statuses, owners, review dates, and artifact pins |
| **Author a formal document, cover, or `16:9` deck** | [**Standards Pageworks**](https://github.com/haryirfantri/standards-pageworks) (`REC-A03-001`) · [Quick-Start Guide (`PUB-04`)](Standards%20Design/04_Publications/PUB-04_Document-Master-Quick-Start.md) · [Official Letterheads (`TPL-E04-01`/`03`)](Standards%20Design/03_Templates/) |
| **Build a web interface or product** | [Brand & Design System Guide (`PUB-01`)](Standards%20Design/04_Publications/PUB-01_Brand-and-Design-System-Guide.html) · [Tokens `JSON`](Standards%20Design/02_Assets/AST-D01-01_Design-Tokens.json) & [`CSS`](Standards%20Design/02_Assets/AST-D01-02_Design-Tokens.css) · [Component Kit](Standards%20Design/02_Assets/AST-D03-01_Component-Kit.css) & [Gallery](Standards%20Design/02_Assets/AST-D03-02_Component-Gallery.html) |
| **Configure an AI coding assistant** | [AI Design System Context (`PUB-03` / `DESIGN.md`)](Standards%20Design/04_Publications/PUB-03_AI-Design-System-Context.md) |
| **Read the institutional overview** | [Company Overview (`PUB-02`)](Standards%20Design/04_Publications/PUB-02_Company-Overview.md) |
| **Contribute or release a change** | [Agent & Contributor Playbook (`AGENTS.md`)](AGENTS.md) · [Tooling Reference (`tools/README.md`)](tools/README.md) |

---

## Library inventory

Counts and register metadata below are synchronized directly from [Library-Index.md](Standards%20Design/Library-Index.md) via `tools/build_readme.py` and verified on every pull request.

<!-- BEGIN:README-COUNTS -->
| Resource | Count | Purpose |
| --- | ---: | --- |
| Normative standards | 27 | Binding rules across active Series A–H (`A01`–`H02`) |
| Master assets | 27 | Canonical marks, favicons/app icons, design tokens (`JSON` + `CSS`), component kit, and gallery |
| Executable templates | 14 active | Official print and digital letterheads (`TPL-E04-01`/`03`); interactive documents, covers, and decks authored in **Standards Pageworks** |
| Compiled publications | 5 | Human-facing and AI-facing reference documents (`PUB-01`–`PUB-05`) |
| Governance records | 38 | Reviews, audits, and measured Pre-Release Gates (`REC-A03-001`–`039`) |
<!-- END:README-COUNTS -->

---

## Standards architecture

Normative rules are organized into coded series (`A02`). Series **A–E**, **G** and **H** are active and binding; Series **F** is reserved for future activation.

| Series | Domain | Scope | Active codes |
| :---: | :--- | :--- | :---: |
| [**A**](Standards%20Design/01_Standards/A_Governance/) | **Governance & Traceability** | Document control, taxonomy & naming, entity architecture, compliance & exceptions | `A01`–`A04` |
| [**B**](Standards%20Design/01_Standards/B_Visual-Foundations/) | **Visual Foundations** | Marks & lockups, color system, typography, grids & graphic devices, iconography | `B01`–`B05` |
| [**C**](Standards%20Design/01_Standards/C_Information-and-Verbal/) | **Information & Verbal** | Voice & plain language, terminology, technical & UX writing, data, dates & citations | `C01`–`C04` |
| [**D**](Standards%20Design/01_Standards/D_Digital-Systems/) | **Digital Systems** | Design tokens, responsive shells, interface components, accessibility, generated exports | `D01`–`D05` |
| [**E**](Standards%20Design/01_Standards/E_Documents-and-Print/) | **Documents & Print** | Formal layout, versioning & draft marking, print specs, correspondence, body elements | `E01`–`E05` |
| **F** | **Systems & Engineering** | Reserved for future activation | *Reserved* |
| **G** | **Processes & Delivery** | Development workflow, agent-assisted delivery | `G01`–`G02` |
| **H** | **Quality, Security & Information Integrity** | Quality gates, security, information integrity | `H01`–`H02` |

---

## Workflow & governance

Per [A01 §5.9](Standards%20Design/01_Standards/A_Governance/A01_Document-Control.md), **Standards Design** separates controlled authoring from stakeholder distribution:

```mermaid
flowchart LR
  BR["Feature Branch"] --> PR["Pull Request"]
  PR --> CI["CI: library-checks.yml (15 checks + tests)"]
  CI -->|"Squash merge"| MAIN["GitHub main (Repository of Record)"]
  MAIN -->|"Auto on register bump"| TAG["Annotated Tag (register-vX.Y.Z)"]
  MAIN -->|"One-way publish_drive.py"| DRV["Google Drive Mirror (01_–06_ + Index)"]
  DRV -->|"MAJOR / MINOR / removals"| ARC["99_Archive/ (Append-only Cold Archive)"]
```

- **GitHub (`main`) — Authoring Repository of Record (`A01 §5.9.1`–`§5.9.2`):** All revisions are authored on feature branches, validated by `library-checks.yml`, and squash-merged to protected `main`. Annotated release tags (`register-vX.Y.Z`) are created automatically by [tag-release.yml](.github/workflows/tag-release.yml).
- **Google Drive (`Standards Design/`) — Distribution Mirror & Cold Archive (`A01 §5.9.3`):** Published strictly one-way from `main` via `tools/publish_drive.py`. Active files update in place to preserve file IDs and shared links; outgoing `MAJOR`/`MINOR` snapshots and retired files are preserved immutably in `99_Archive/`.
- **Measured Pre-Release Gates (`A04 §5.1.5`–`§5.1.7`):** Controlled releases record objective, reproducible measurements and cite the verifying CI run in `05_Records/REC-A04-0xx`.

---

## Repository structure

```text
Standards Design/               Controlled library root (mirrored one-way to Google Drive)
├── Library-Index.md            Authoritative master register
├── 01_Standards/               Normative standards (Series A–E, G–H)
├── 02_Assets/                  Brand marks (SVG/PNG/ICO), tokens (JSON/CSS), component kit & gallery
├── 03_Templates/               Official letterheads (TPL-E04-01/03) and Series G–H templates (TPL-G01/G02/H01)
├── 04_Publications/            Compiled handbooks, AI context (DESIGN.md), and quick-start guide
├── 05_Records/                 Immutable reviews, audits, and Pre-Release Gate records (REC-A04-*)
└── 06_Dependencies/            Tracked third-party fonts, scripts, ICC profile & SHA-256 manifest

tools/                          Automated checks, release helpers, builders, E2E suite, PDF tools, and tests
.github/                        CI workflows (library-checks, browser-e2e, governance-watch, tag-release)
Makefile                        Single-command setup, verification, build, and Drive publish targets
AGENTS.md                       Contributor and AI agent playbook & release checklist
```

---

## Tooling & verification

Generated artifacts (`AST-D01-02_Design-Tokens.css` and the status/count blocks in `README.md`) are built from source and verified for zero drift in CI. Never edit generated outputs by hand.

| Command | Purpose |
| :--- | :--- |
| `make setup` | Create `.venv` and install `pypdf` (`tools/requirements.txt`) for PDF preflight and press export |
| `make check` | Run all unit tests, drift checks (`build_* --check`), and all 15 library checks |
| `python3 tools/bump.py <CODE\|INDEX> <major\|minor\|errata> --note "..."` | Bump versions across headers, Revision History, `Library-Index.md`, `Sync Required` pins, and `README.md` |
| `python3 tools/new_rec.py --title "..." --report check-report/check-report.json --register` | Scaffold the next `REC-A04-NNN` with measured CI evidence and register it in `Library-Index.md` |
| `python3 tools/governance_watch.py` | Check upcoming standard reviews, Scheduled Consistency Review cadence, and waiver/known-issue expiries |
| `make build` / `make build-check` | Regenerate or drift-check `AST-D01-02`, `PUB-01` embedded tokens, and `README.md` stats |
| `make build-dist` | Build downstream `@irvantri/design-system` bundle (`tokens.css`, `components.css`, `tokens.ts`, Tailwind v3/v4) in `dist/` |
| `make publish-dry` / `make publish` | Preview or execute one-way publish from `main` to the Google Drive Distribution Mirror |
| `node tools/e2e/verify_component_gallery.mjs` | Run Chromium E2E, `320`/`768`/`1280 px` reflow, and `axe-core` WCAG 2.2 AA verification on `AST-D03-02` |
| `python3 tools/press_export.py <file.pdf>` / `tools/pdf_finish.py <file.pdf>` | Convert press layout exports to `PDF/X-4` (`FOGRA39`) or finalize digital A4 PDF bookmarks/metadata |

See [tools/README.md](tools/README.md) for detailed check coverage and [Dependencies-Manifest.md](Standards%20Design/06_Dependencies/Dependencies-Manifest.md) for third-party checksums and licenses.

---

## Authority & precedence

Where two controlled items conflict, precedence resolves strictly from top to bottom (`A01 §5.1.4`):

1. Statutory, regulatory, and contractual obligations
2. Series A governance and traceability (`A01`–`A04`)
3. Active normative standards (`B01`–`E05`)
4. Master assets (`AST-`) and executable templates (`TPL-`)
5. Compiled publications (`PUB-`)
6. Project and product specifications

Compiled publications are informative and do not override underlying normative standards. Where the Google Drive Distribution Mirror differs from GitHub `main`, GitHub `main` prevails (`A01 §5.9.3`).

---

**Irvantri Standards** (`Irvantri Standards Pte. Ltd.`) — *A member of Irvantri Group*  
Maintained by the Irvantri Standards Owner and Approver. Canonical changes are recorded in [Library-Index.md](Standards%20Design/Library-Index.md) and Git history.