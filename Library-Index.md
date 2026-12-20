# Standards Design — Library Index

| Field | Value |
| :--- | :--- |
| **Register** | `Library-Index.md` *(Uncoded master register)* |
| **Entity** | Irvantri Standards |
| **Version** | `v2.8.0` |
| **Status** | `Approved` |
| **Effective Date** | `2026-11-20` |
| **Last Updated** | `2026-12-20` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Governing Rules** | `A01` (Document Control), `A02` (Taxonomy & Naming) |

---

## 1. Purpose & Scope

This register is the authoritative directory of **Standards Design** (authored in GitHub `Irvantri-Standards/standards-design` per `A01 §5.9`). It tracks every normative standard, master asset, executable template, compiled publication, and governance record across the organization, and references the internal third-party dependency manifest (`06_Dependencies/Dependencies-Manifest.md`).

### In Scope
* **Normative Standards (`A01`–`H99`):** Reusable, testable company-wide rules. Strictly one code per standalone Markdown file.
* **Master Assets (`AST-`) & Executable Templates (`TPL-`):** Production files directly governed by an active standard.
* **Compiled Publications (`PUB-`):** Human-facing handbooks or portals synthesized from normative standards.
* **Governance Records (`REC-`):** Dated consistency reviews, audit logs, and approved exception waivers.
* **Third-Party Dependencies (`06_Dependencies/`):** Unmodified externally licensed packages and binaries (typeface suites and International Color Consortium (`ICC`) profiles) tracked in `06_Dependencies/Dependencies-Manifest.md` per `A02 §5.5.4`.
* **Documentation & Tooling Layers (`07_Documentation/`, `08_Tools/`):** Uncoded layer hubs registered in Section 8 per `A02 §5.5.6`–`§5.5.7`.

### Out of Scope
* Statutory regulations, external standards, and client contracts (sit above this library in precedence).
* Product specifications, feature Product Requirement Documents (`PRD`s), client briefs, and project deliverables (consume standards without living in this register).
* Fast-changing operational runbooks, tool click-paths, and task checklists.
* Transient business records, meeting notes, invoices, and active work-in-progress.

---

## 2. Authority & Precedence

*Summarized from `A01 §5.1.4`; `A01` is authoritative.*

Where two controlled items conflict, precedence resolves strictly from top to bottom:
1. **Statutory, regulatory, and contractual obligations.**
2. **Series `A` (Governance & Traceability)** — governs how all other standards are created, amended, verified, and waived.
3. **Normative Standards (`B`–`H`)** — where two standards overlap, the more specific standard prevails and the conflict is logged under `A04`.
4. **Master Assets & Executable Templates (`AST-`, `TPL-`)** — authoritative for physical and visual execution; any drift from a governing standard is flagged `Sync Required` and reconciled per `A04 §5.2.1`.
5. **Compiled Publications (`PUB-`)** — informative reference copies; never override their underlying normative standards.
6. **Project & Product Specifications** — SHALL conform to applicable standards unless backed by a time-boxed waiver logged under `A04`.

---

## 3. Series Overview

| Series | Domain | Phase | Allocation |
| :--- | :--- | :--- | :--- |
| **A** | Governance & Traceability | Active | `A01`–`A04` |
| **B** | Visual Foundations | Active | `B01`–`B05` |
| **C** | Information & Verbal Standards | Active | `C01`–`C04` |
| **D** | Digital Systems & Interfaces | Active | `D01`–`D05` |
| **E** | Formal Documents & Print | Active | `E01`–`E05` |
| **F** | Systems & Engineering | Reserved | Activated when operational need justifies formal standards |
| **G** | Processes & Delivery | Active | `G01`–`G03` |
| **H** | Quality, Security & Information Integrity | Active | `H01`–`H02` |

*Letters `I` onward remain unallocated for future expansion. Retired codes are locked permanently and never reused.*

---

## 4. Normative Standards Register

**Controlled Status Values:** `Planned` · `Draft` · `In Review` · `Approved` · `Deprecated`

### Series A — Governance & Traceability
| Code | Standard | File | Version | Status | Owner | Next Review | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `A01` | Document Control & Lifecycle | `01_Standards/A_Governance/A01_Document-Control.md` | `v5.1.0` | `Approved` | Hary Irfantri | `2027-02-20` | Ownership, approval, versioning (`vMAJOR.MINOR.ERRATA`), normative keywords, `Governs` header rule, Section 7 errata syncs, Git canonical history + Drive Cold Archive (`5.7`), register sync rules, hybrid GitHub Authoring Repository & Google Drive Distribution Mirror (`5.9`, `v2.0.0`; staged `01_Standards/`–`08_Tools/` mirror scope, `v4.0.0`) |
| `A02` | Taxonomy, Coding & File Naming | `01_Standards/A_Governance/A02_Taxonomy-and-Naming.md` | `v6.1.0` | `Approved` | Hary Irfantri | `2027-02-20` | Series `A`–`H`, Authoring Repository root (`5.5.1`), `CODE_Title-Words.ext`, extensionless Cloud-Native Office Files (`§5.4.6`, `§5.6.3`), English Title Case, artifact prefixes, `06_Dependencies/`, `07_Documentation/` & `08_Tools/` naming and nested-README contract (`5.5.6`–`5.5.7`, `v5.0.0`), `90`–`99` Drive reservation (`5.5.5`), `99_Archive/` Cold Archive with collision-free suffixes (`5.6.1`), retirement, library citations |
| `A03` | Entity & Brand Architecture | `01_Standards/A_Governance/A03_Entity-and-Brand-Architecture.md` | `v1.4.0` | `Approved` | Hary Irfantri | `2027-02-20` | `Irvantri Standards Pte. Ltd.`, `Irvantri Group Pte. Ltd.`, Branded House model, Endorsement Line, co-branding, legal attribution |
| `A04` | Compliance, Reviews & Exceptions | `01_Standards/A_Governance/A04_Compliance-and-Exceptions.md` | `v2.0.0` | `Approved` | Hary Irfantri | `2027-02-20` | Consistency audits, Section 6 conformance verification, non-conformity Service Level Agreements (`SLA`s), cross-standard conflicts, time-boxed waivers, `REC-` retention, recorded Pre-Release Gates (`5.1.5`–`5.1.7`), and `G03 (v1.0.0)` product-inspection finding storage & `SLA` alignment (`5.2.1`, `5.2.3`, `5.4.1`) |

### Series B — Visual Foundations
| Code | Standard | File | Version | Status | Owner | Next Review | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `B01` | Marks & Lockups | `01_Standards/B_Visual-Foundations/B01_Marks-and-Lockups.md` | `v2.2.0` | `Approved` | Hary Irfantri | `2027-03-22` | Symbols, lockups, `260 px`/`64 mm` Parent-Endorsed Lockup minimums, clear space, co-branding, misuse; Small-Format Symbol, favicon, and App Icon Tile rules (`v2.1.0`); Tier 3 Endorsed Sub-Brand Lockup category with `260 px`/`64 mm` minimums (`v2.2.0`); `AST-B01-01`–`AST-B01-23` Approved (Noto Sans curve-outlined lockups synced `2026-11-26`; Primary Master Lockup, black colorway, and `PNG` derivatives added `2026-11-27`; favicon and app icon set added `2026-11-27`); `AST-B01-24` Approved `2026-12-06` |
| `B02` | Color System | `01_Standards/B_Visual-Foundations/B02_Color-System.md` | `v2.3.0` | `Approved` | Hary Irfantri | `2027-03-22` | Core, neutral (with `Surface Tint` and `Border Subtle`; **Text Muted** `#475569` for interactive control boundaries and document strokes per `5.2.2`, `v2.0.0`), digital-only control & strong-tint surfaces (`5.2.3`, `v2.3.0`), 5-state semantic palettes (Hexadecimal (`HEX`), Red-Green-Blue (`RGB`), Cyan-Magenta-Yellow-Key (`CMYK`)), fixed `ISO` Coated v2 `CMYK` builds for neutral and semantic colors (`5.6.1`), digital dark-surface neutral, interactive, and semantic palettes & pairing rules (`5.7`, widened `v2.3.0`), Irvantri brand-surface palette (`5.8`, widened `v2.3.0`), usage ratios, contrast |
| `B03` | Typography | `01_Standards/B_Visual-Foundations/B03_Typography.md` | `v3.0.0` | `Approved` | Hary Irfantri | `2027-03-22` | Unified Noto Sans superfamily (`Noto Sans Display`, `Noto Sans`, `Noto Sans Mono`, `SIL OFL-1.1`), `Dependencies-Manifest.md` logging, Desktop/Mobile role type scale, uppercase restraint, fallbacks, tabular legibility |
| `B04` | Grids, Spacing & Graphic Devices | `01_Standards/B_Visual-Foundations/B04_Grids-and-Graphic-Devices.md` | `v1.3.0` | `Approved` | Hary Irfantri | `2027-03-22` | Layout geometry, spacing scales, `12 px` Compact touch spacing, border radii, neutral elevation, horizontal or `4 mm` vertical spine cover accent bar, dense work-surface ornament ban |
| `B05` | Iconography, Diagrams & Visuals | `01_Standards/B_Visual-Foundations/B05_Iconography-and-Visuals.md` | `v1.2.0` | `Approved` | Hary Irfantri | `2027-03-22` | Icon grid, technical schematics, charts, photography, illustration, `300 ms` motion guideline & objective flashing/erratic-motion limits; `16 px`–`27 px` brand symbols use the `B01` Small-Format Symbol (`5.1.4`, `v1.2.0`) |

### Series C — Information & Verbal Standards
| Code | Standard | File | Version | Status | Owner | Next Review | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `C01` | Voice, Tone & Plain Language | `01_Standards/C_Information-and-Verbal/C01_Voice-Tone-and-Plain-Language.md` | `v1.1.2` | `Approved` | Hary Irfantri | `2027-04-15` | Editorial posture, tone register matrix, plain-language rules, objectivity, approved company descriptions, United States English (`en-US`) mechanics |
| `C02` | Terminology & Controlled Vocabulary | `01_Standards/C_Information-and-Verbal/C02_Terminology-and-Vocabulary.md` | `v2.0.0` | `Approved` | Hary Irfantri | `2027-04-15` | Shared library glossary, acronym expansion exemptions, `Tier 2`/`Tier 3` offering register (including `Irvantri Standards Design System`, short name `Standards Design`), controlled status vocabularies, and prohibited terms |
| `C03` | Technical & User Experience (`UX`) Writing | `01_Standards/C_Information-and-Verbal/C03_Technical-and-UX-Writing.md` | `v1.0.1` | `Approved` | Hary Irfantri | `2027-04-15` | User Interface (`UI`) copy, sentence-case microcopy, error messages, confirmations, empty states, and procedural writing (normative keywords governed by `A01 §5.3`) |
| `C04` | Data, Dates & Citation Formatting | `01_Standards/C_Information-and-Verbal/C04_Data-Dates-and-Citations.md` | `v1.0.2` | `Approved` | Hary Irfantri | `2027-04-15` | International Organization for Standardization (`ISO`) 8601 dates/timestamps, units, tables, numbering, and external/bibliographic citations (complements `A02 §5.7`) |

### Series D — Digital Systems & Interfaces
| Code | Standard | File | Version | Status | Owner | Next Review | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `D01` | Design Tokens & Architecture | `01_Standards/D_Digital-Systems/D01_Design-Tokens.md` | `v1.4.0` | `Approved` | Hary Irfantri | `2027-05-05` | Semantic token naming, light/dark/Irvantri theming (`themes.dark`, `[data-theme="dark"]`, `[data-theme="irvantri"]`, `prefers-color-scheme: dark`, `v1.1.0`–`v1.4.0`), Motion Tokens with reduced-motion override and Paired Ink (`on-*`) Tokens (`5.2.4`–`5.2.5`, extended `v1.4.0` with digital control & strong-tint surfaces), design-to-code synchronization, `AST-D01-01` and generated `AST-D01-02` Approved and synced to `B02 (v2.3.0)` and `B03 (v3.0.0)` |
| `D02` | Responsive Shells & Navigation | `01_Standards/D_Digital-Systems/D02_Responsive-Shells-and-Navigation.md` | `v2.1.0` | `Approved` | Hary Irfantri | `2027-05-05` | Breakpoints, `320 px` reflow floor, tenant/parent brand separation, headers, sidebars, structural layouts, Status Line, Transient Notices, and Local Scroll Regions (`5.4`, `v2.1.0`) |
| `D03` | Interface Components & Patterns | `01_Standards/D_Digital-Systems/D03_Interface-Components.md` | `v2.2.0` | `Approved` | Hary Irfantri | `2027-05-05` | Inputs, forms, blur/submit validation, `320 px`–`767 px` Compact table cards, provenance callouts, `C02`-aligned lifecycle statuses & distinct domain flags, dialogs, operational interface discipline, Custom Listbox, input states, sticky table headers, Interactive Badges, modal dialogs and Command Palette (`5.2.5`–`5.2.6`, `5.3.4`–`5.3.5`, `5.6`, `v2.1.0`); governs `AST-D03-01` and `AST-D03-02` (`v2.0.1`) |
| `D04` | Accessibility & Usability | `01_Standards/D_Digital-Systems/D04_Accessibility-and-Usability.md` | `v2.0.0` | `Approved` | Hary Irfantri | `2027-05-05` | Web Content Accessibility Guidelines (`WCAG`) conformance targets, `12 px` Compact touch spacing, `3 px` Focus Indicator default (light `#074C96`, dark/Deep Navy `#66B2FF`, `v1.3.0`), keyboard navigation, Accessible Rich Internet Applications (`ARIA`) rules |
| `D05` | Generated Outputs & Exports | `01_Standards/D_Digital-Systems/D05_Generated-Outputs-and-Exports.md` | `v1.1.1` | `Approved` | Hary Irfantri | `2027-05-05` | System-generated documents, Comma-Separated Values (`CSV`) and Portable Document Format (`PDF`) exports, Coordinated Universal Time (`UTC`) storage/local display, explicit export triggers, `Draft`/`In Review` export marking |

### Series E — Formal Documents & Print
| Code | Standard | File | Version | Status | Owner | Next Review | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `E01` | Formal Document Layout | `01_Standards/E_Documents-and-Print/E01_Formal-Document-Layout.md` | `v2.7.2` | `Approved` | Hary Irfantri | `2027-05-23` | Cover geometry (horizontal or `4 mm` vertical spine accent bar), `B03`-decoupled Display Typeface rule, metadata panels, headers, footers, pagination, interactive `HTML` authoring masters (`§5.3.3`), press exports (`§5.3.4`), `HTML` Authoring Master Profile (`§5.5`), free-body `E05` rendering (`§5.5.11`), **Standards Pageworks** (`REC-A03-001`) designated as authoritative authoring environment (`§5.5.12`), Digital Distribution `PDF` Profile (`§5.4`); all legacy `TPL-E01` templates (`01`–`04`, `06`) `Deprecated` (`REC-A04-027`) |
| `E02` | Versioning & Draft Marking | `01_Standards/E_Documents-and-Print/E02_Versioning-and-Draft-Marking.md` | `v2.0.0` | `Approved` | Hary Irfantri | `2027-05-23` | Semantic version display, `C02` status badges, non-approved banners, `B03`-decoupled Display Typeface watermarks, waiver disclosures, archival marking |
| `E03` | Print & Production Specifications | `01_Standards/E_Documents-and-Print/E03_Print-and-Production-Specifications.md` | `v1.1.1` | `Approved` | Hary Irfantri | `2027-05-23` | A4 trim, `4 mm`/`16 mm`/`20 mm` margins measured to the outermost ink, `3 mm` bleed, `100`–`250 g/m²` stocks, `ISO` Coated v2 `CMYK`, `PDF/X-4` prepress, Owner color proofs |
| `E04` | Correspondence & Presentations | `01_Standards/E_Documents-and-Print/E04_Correspondence-and-Presentations.md` | `v2.4.2` | `Approved` | Hary Irfantri | `2027-05-23` | A4 print and digital letterheads/memos (`E01 §5.4`), `16:9` slide masters (`B03` Display/Text roles, `64`/`40`/`24 px` slide type scale), six-line corporate email signatures, `C01` boilerplates, operational spreadsheets and workbooks (`§5.5`); **Standards Pageworks** (`REC-A03-001`) designated as authoritative `16:9` presentation authoring environment (`§5.4.6`); governs `TPL-E04-01` and `TPL-E04-03` (`Approved`; `TPL-E04-02` `Deprecated` per `REC-A04-027`) |
| `E05` | Document Body Elements | `01_Standards/E_Documents-and-Print/E05_Document-Body-Elements.md` | `v2.2.2` | `Approved` | Hary Irfantri | `2027-05-23` | Markdown body syntax and paste conversion for formal documents; heading, text, list, table (captions, repeated headers, blank-cell blocking, Totals Rows, rotated landscape tables), code, quotation, callout, summary, note, clause, sign-off, figure and diagram (`B05`), footnote, cross-reference and References styles; part order, appendices (`A`–`Z` cap), glossary, two-sided handling, `PDF` bookmarks and properties, and `HTML` Authoring Master Export Block / URI / `SVG` / placeholder rules (`v2.2.0`); rendered by **Standards Pageworks** (`E01 §5.5.12`, superseding `TPL-E01-06`) |

### Series G — Processes & Delivery
| Code | Standard | File | Version | Status | Owner | Next Review | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `G01` | Change Workflow & Roles | `01_Standards/G_Processes-and-Delivery/G01_Change-Workflow-and-Roles.md` | `v4.4.0` | `Approved` | Hary Irfantri | `2027-06-05` | Core tier for every repository where AI agents open pull requests: Repository Owner merge authority, Capability Codes and platform table, `R0`–`R2` Risk Classes, issue → branch → squash-merged pull request workflow, Decision Records (`REC-` in the Authoring Repository), `AGENTS.md` ≤ 150 lines with Project Profile and Conformance block; Conformance Date `2027-03-05`; governs `TPL-G01-01`–`TPL-G01-11` |
| `G02` | Release, Deploy & Rollback | `01_Standards/G_Processes-and-Delivery/G02_Release-Deploy-and-Rollback.md` | `v2.0.0` | `Approved` | Hary Irfantri | `2027-06-05` | Deployed-app profile for repositories whose `main` deploys automatically to production: committed deploy configuration and pinned deploy tool, Preview Deployments, Build Manifest `{sha, branch, builtAt}`, Live Smoke waiting for the merged SHA, Regression Issue, Merge Freeze, manual Production Rollback by the Repository Owner, revert and fix forward, Rollback Runbook with its "cannot undo" list, automatic rollback only by Decision Record; Authoring Repository release stays under `A01 §5.9`; Conformance Date `2027-03-05`; governs `TPL-G02-01`–`TPL-G02-03` |
| `G03` | Inspection, Audit & Review | `01_Standards/G_Processes-and-Delivery/G03_Inspection-Audit-and-Review.md` | `v1.2.0` | `Approved` | Hary Irfantri | `2027-06-07` | Cross-product quality-assessment vocabulary and routing (`5.1`) plus `Inspection` method across Subject Profiles (`5.2`–`5.11`): triggers and cadence via `AGENTS.md` and `tools/product-inspections.json`, criteria catalog with version-pinned citations, eighteen-field finding schema with `Priority`, `Classification`, subject-owned `Defect Class`, universal `Status`, and tiered `Advisory` recording, roles and Protected-Area Authorization, platform-neutral `Inspector` execution under Approver run authorization with per-batch attribution and per-finding `5.7.5` independence (`5.3.5`, `5.7.7`), opaque restricted-evidence CI handoff (`5.6.5`), deterministic release recommendation, and checks `G03-C1`–`G03-C13`; Conformance Date `2027-03-07`; governs `TPL-G03-01`; validated by UI (`standards-pageworks`) and non-UI (`PUB-05`, `REC-G03-001`) pilots (`REC-A04-044`, `REC-A04-045`) |

### Series H — Quality, Security & Information Integrity
| Code | Standard | File | Version | Status | Owner | Next Review | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `H01` | Verification Gates & CI | `01_Standards/H_Quality-Security-and-Integrity/H01_Verification-Gates-and-CI.md` | `v2.1.0` | `Approved` | Hary Irfantri | `2027-06-05` | Core tier for every repository where AI agents open pull requests, written for any toolchain: squash-only `main` Ruleset with up-to-date Required Checks and an Incident Bypass for the Repository Owner only, repository settings, Required Checks that always report, `verify` with Frozen Install, foreign-lockfile rejection, type check, lint, tests, build, Static Policy Gate and doc checks, scheduled jobs never as gates, SHA-pinned least-privilege workflows; deployed-app Build Manifest check, gzipped Bundle Budgets and `e2e` with one retry and Flaky Test issues; Conformance Date `2027-03-05`; governs `TPL-H01-01`–`TPL-H01-02` |
| `H02` | Agent Access & Supply-Chain Security | `01_Standards/H_Quality-Security-and-Integrity/H02_Agent-Access-and-Supply-Chain-Security.md` | `v2.0.0` | `Approved` | Hary Irfantri | `2027-06-05` | Core tier for every repository where AI agents open pull requests, on a GitHub plan with rulesets and secret scanning: single-identity or separate-identity model (separate where agents may merge or a second person reviews), per-platform least-privilege tokens expiring within 90 days or existing sign-ins with the trade-off recorded, secret scanning and push protection, Untrusted Input as data with Repository Owner confirmation before sensitive pushes, Pins and bundled-script review for third-party skills, plugins and `MCP` servers, agents never change settings, rulesets or credentials; Conformance Date `2027-03-05`; governs no templates |

---

## 5. Master Assets & Executable Templates Register

**Controlled Status Values:** `Planned` · `Approved` · `Sync Required` · `Deprecated`

| Code | Type | File | Governing Standard | Pinned Version | Status | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `AST-B01-01` | Master Asset | `02_Assets/AST-B01-01_Primary-Symbol.svg` | `B01` | `B01 (v2.0)` | `Approved` | Full-color primary emblem master (`28 px` / `12 mm` minimum, `#074C96` & `#DE0029`; re-pinned `2026-11-25`) |
| `AST-B01-02` | Master Asset | `02_Assets/AST-B01-02_White-Symbol.svg` | `B01` | `B01 (v2.0)` | `Approved` | Reversed single-color `#FFFFFF` symbol master for dark surfaces (re-pinned `2026-11-25`) |
| `AST-B01-03` | Master Asset | `02_Assets/AST-B01-03_Parent-Lockup.svg` | `B01` | `B01 (v2.0)` | `Approved` | Full-color `664 × 160` (`4.15:1`) curve-outlined Parent-Endorsed Lockup for light surfaces (`260 px` / `64 mm` minimum, `9.26 px` / `6.46 pt` Endorsement Line cap height; synced to `B03 v2.0.0` Noto Sans and Approved `2026-11-26`) |
| `AST-B01-04` | Master Asset | `02_Assets/AST-B01-04_Parent-Lockup-White.svg` | `B01` | `B01 (v2.0)` | `Approved` | Reversed `#FFFFFF` `664 × 160` (`4.15:1`) curve-outlined Parent-Endorsed Lockup for dark surfaces (`260 px` / `64 mm` minimum, `9.26 px` / `6.46 pt` Endorsement Line cap height; synced to `B03 v2.0.0` Noto Sans and Approved `2026-11-26`) |
| `AST-B01-05` | Master Asset | `02_Assets/AST-B01-05_Primary-Lockup.svg` | `B01` | `B01 (v2.0)` | `Approved` | Full-color `800 × 160` (`5:1`) symbol and single-line `IRVANTRI STANDARDS` wordmark without Endorsement Line for light surfaces (`140 px` / `38 mm` minimum) (Approved `2026-11-27` per `REC-A04-008`) |
| `AST-B01-06` | Master Asset | `02_Assets/AST-B01-06_Primary-Lockup-White.svg` | `B01` | `B01 (v2.0)` | `Approved` | Reversed `#FFFFFF` `800 × 160` (`5:1`) Primary Master Lockup for dark surfaces (`140 px` / `38 mm` minimum) (Approved `2026-11-27` per `REC-A04-008`) |
| `AST-B01-07` | Master Asset | `02_Assets/AST-B01-07_Primary-Lockup-Black.svg` | `B01` | `B01 (v2.0)` | `Approved` | Solid `#000000` `800 × 160` (`5:1`) Primary Master Lockup for single-ink print and monochrome reproduction (`140 px` / `38 mm` minimum) (Approved `2026-11-27` per `REC-A04-008`) |
| `AST-B01-08` | Master Asset | `02_Assets/AST-B01-08_Black-Symbol.svg` | `B01` | `B01 (v2.0)` | `Approved` | Solid `#000000` symbol master for single-ink print and monochrome reproduction (`28 px` / `12 mm` minimum) (Approved `2026-11-27` per `REC-A04-008`) |
| `AST-B01-09` | Master Asset | `02_Assets/AST-B01-09_Primary-Symbol.png` | `B01` | `B01 (v2.0)` | `Approved` | Lossless `1080 × 1080` `300 DPI` derivative exported directly from `AST-B01-01` (Approved `2026-11-27` per `REC-A04-008`) |
| `AST-B01-10` | Master Asset | `02_Assets/AST-B01-10_White-Symbol.png` | `B01` | `B01 (v2.0)` | `Approved` | Lossless transparent `1080 × 1080` `300 DPI` derivative exported directly from `AST-B01-02` (Approved `2026-11-27` per `REC-A04-008`) |
| `AST-B01-11` | Master Asset | `02_Assets/AST-B01-11_Parent-Lockup.png` | `B01` | `B01 (v2.0)` | `Approved` | Lossless `2656 × 640` `300 DPI` derivative exported directly from `AST-B01-03` (Approved `2026-11-27` per `REC-A04-008`) |
| `AST-B01-12` | Master Asset | `02_Assets/AST-B01-12_Parent-Lockup-White.png` | `B01` | `B01 (v2.0)` | `Approved` | Lossless transparent `2656 × 640` `300 DPI` derivative exported directly from `AST-B01-04` (Approved `2026-11-27` per `REC-A04-008`) |
| `AST-B01-13` | Master Asset | `02_Assets/AST-B01-13_Primary-Lockup.png` | `B01` | `B01 (v2.0)` | `Approved` | Lossless `3200 × 640` `300 DPI` derivative exported directly from `AST-B01-05` (Approved `2026-11-27` per `REC-A04-008`) |
| `AST-B01-14` | Master Asset | `02_Assets/AST-B01-14_Primary-Lockup-White.png` | `B01` | `B01 (v2.0)` | `Approved` | Lossless transparent `3200 × 640` `300 DPI` derivative exported directly from `AST-B01-06` (Approved `2026-11-27` per `REC-A04-008`) |
| `AST-B01-15` | Master Asset | `02_Assets/AST-B01-15_Primary-Lockup-Black.png` | `B01` | `B01 (v2.0)` | `Approved` | Lossless `3200 × 640` `300 DPI` derivative exported directly from `AST-B01-07` (Approved `2026-11-27` per `REC-A04-008`) |
| `AST-B01-16` | Master Asset | `02_Assets/AST-B01-16_Black-Symbol.png` | `B01` | `B01 (v2.0)` | `Approved` | Lossless `1080 × 1080` `300 DPI` derivative exported directly from `AST-B01-08` (Approved `2026-11-27` per `REC-A04-008`) |
| `AST-B01-17` | Master Asset | `02_Assets/AST-B01-17_Small-Format-Symbol.svg` | `B01` | `B01 (v2.1)` | `Approved` | Full-color `16 × 16` Small-Format Symbol for screen renders from `16 px` to below `28 px`, switching to Reversed White under `prefers-color-scheme: dark`; the `SVG` favicon (Approved `2026-11-27` per `REC-A04-011`) |
| `AST-B01-18` | Master Asset | `02_Assets/AST-B01-18_White-Small-Format-Symbol.svg` | `B01` | `B01 (v2.1)` | `Approved` | Fixed `#FFFFFF` `16 × 16` Small-Format Symbol for dark interface surfaces (Approved `2026-11-27` per `REC-A04-011`) |
| `AST-B01-19` | Master Asset | `02_Assets/AST-B01-19_Favicon.ico` | `B01` | `B01 (v2.1)` | `Approved` | Lossless `16`, `32`, and `48 px` favicon frames exported from `AST-B01-17` (`16 px`) and `AST-B01-01` (`32`, `48 px`) (Approved `2026-11-27` per `REC-A04-011`) |
| `AST-B01-20` | Master Asset | `02_Assets/AST-B01-20_App-Icon.svg` | `B01` | `B01 (v2.1)` | `Approved` | `512 × 512` **Pure White** App Icon Tile carrying the `AST-B01-01` paths at two thirds of the tile width (Approved `2026-11-27` per `REC-A04-011`) |
| `AST-B01-21` | Master Asset | `02_Assets/AST-B01-21_Apple-Touch-Icon.png` | `B01` | `B01 (v2.1)` | `Approved` | Lossless opaque `180 × 180` derivative exported directly from `AST-B01-20` (Approved `2026-11-27` per `REC-A04-011`) |
| `AST-B01-22` | Master Asset | `02_Assets/AST-B01-22_App-Icon-192.png` | `B01` | `B01 (v2.1)` | `Approved` | Lossless opaque `192 × 192` web app manifest icon exported directly from `AST-B01-20` (Approved `2026-11-27` per `REC-A04-011`) |
| `AST-B01-23` | Master Asset | `02_Assets/AST-B01-23_App-Icon-512.png` | `B01` | `B01 (v2.1)` | `Approved` | Lossless opaque `512 × 512` web app manifest icon exported directly from `AST-B01-20` (Approved `2026-11-27` per `REC-A04-011`) |
| `AST-B01-24` | Master Asset | `02_Assets/AST-B01-24_Pageworks-Lockup.svg` | `B01` | `B01 (v2.2)` | `Approved` | Full-color `713 × 160` `Tier 3` Endorsed Sub-Brand lockup for `Standards Pageworks` (`REC-A03-001`): symbol, `PAGEWORKS` wordmark, verbatim Endorsement Line `a product of Irvantri Standards` (`A03 §5.1.5`); first asset in the new Tier 3 Endorsed Sub-Brand Lockup category (Approved `2026-12-06` per `REC-A04-041`) |
| `AST-D01-01` | Master Asset | `02_Assets/AST-D01-01_Design-Tokens.json` | `D01` | `D01 (v1.4)` | `Approved` | Canonical single-source design token schema generating `CSS` custom properties; re-pinned `2026-12-07` to `D01 (v1.4)` with digital control/strong-tint surfaces (`bg-control`, `bg-control-hover`, `bg-tint-strong`), Paired Ink Tokens (`on-bg-control`, `on-bg-tint-strong`), and widened Dark/Irvantri steps synced to `B02 (v2.3.0)` |
| `AST-D01-02` | Master Asset | `02_Assets/AST-D01-02_Design-Tokens.css` | `D01` | `D01 (v1.4)` | `Approved` | `119` unique `CSS` custom properties (`:root` light theme plus `[data-theme="dark"]`, `@media (prefers-color-scheme: dark)`, `[data-theme="irvantri"]`, and `@media (prefers-reduced-motion: reduce)` blocks) generated from `AST-D01-01` by `tools/build_tokens_css.py` and verified drift-free by `library_checks.py` (`token-css`) |
| `AST-D03-01` | Master Asset | `02_Assets/AST-D03-01_Component-Kit.css` | `D03` | `D03 (v2.2)` | `Approved` | Component kit stylesheet consuming `--is-*` custom properties from `AST-D01-02` with zero raw hexadecimal colors (Approved `2026-11-28` per `REC-A04-016`); re-pinned `2026-11-30` with Custom Listbox, input states, Interactive Badges, sticky headers, Command Palette, and `D02 §5.4` shell feedback classes (`REC-A04-030`) |
| `AST-D03-02` | Master Asset | `02_Assets/AST-D03-02_Component-Gallery.html` | `D03` | `D03 (v2.2)` | `Approved` | Reference component gallery rendering every `AST-D03-01` component and state with interactive light/dark theme switcher (`[data-theme="dark"]`); loads `AST-D01-02` and `AST-D03-01` (Approved `2026-11-28` per `REC-A04-016`; dark-theme toggle added `2026-11-28`; `D03 (v2.2)` components and keyboard demos added `2026-11-30`, verified by `tools/e2e/verify_component_gallery.mjs`) |
| `TPL-E01-01` | Executable Template | `99_Archive/TPL-E01-01_Header-and-Footer-Print_v2.0.0.pdf` | `E01` | `E01 (v2.0)` | `Deprecated` | Static press-ready A4 running header and footer `PDF` (`E03` `PDF/X-4`, `FOGRA39`, `2 mm` top `24%` / `76%` accent bar with `3 mm` bleed, `72 mm` `AST-B01-03` lockup, `Page [X] of [Y]` footer). Superseded by `TPL-E01-06`, whose running header and footer and press export (`E01 §5.3.4`) replace it, and moved unmodified to `99_Archive/` on `2026-11-28` per `REC-A04-015` (`A01 §5.7.3`); code locked against reuse |
| `TPL-E01-02` | Executable Template | `99_Archive/TPL-E01-02_Formal-Cover-Print_v2.0.0.pdf` | `E01` | `E01 (v2.0)` | `Deprecated` | Static press-ready A4 cover `PDF` (`E03` `PDF/X-4`, `FOGRA39`, `3 mm` bleed, `80 mm` `AST-B01-03` lockup, `4 mm` vertical left-spine bar). Failed `E01-C3` (`§5.3.2`) against `TPL-E01-03` geometry and had no fillable fields. Superseded by `TPL-E01-03` (press export, `E01 §5.3.4`) and moved to `99_Archive/` on `2026-11-27` per `REC-A04-013` (`A01 §5.7.3`); code locked against reuse |
| `TPL-E01-03` | Executable Template | `99_Archive/TPL-E01-03_Formal-Cover-Digital_2026-11-29.html` | `E01` | `E01 (v2.4)` | `Deprecated` | Editable interactive `HTML`/`CSS` A4 cover authoring master (`E01 §5.3.3`, `§5.3.4`, `§5.4`). Superseded by **Standards Pageworks** (`v1.0`, `REC-A03-001`, `E01 §5.5.12`) following measured Phase 4 output parity verification and moved unmodified to `99_Archive/` on `2026-11-29` per `REC-A04-027` (`A01 §5.7.3`); code locked against reuse |
| `TPL-E01-04` | Executable Template | `99_Archive/TPL-E01-04_Header-and-Footer-Digital_v2.0.0.pdf` | `E01` | `E01 (v2.0)` | `Deprecated` | Static digital A4 running header and footer `PDF` (`E01 §5.4` `sRGB`, `2 mm` top accent bar, `72 mm` `AST-B01-03` lockup, `Page [X] of [Y]` footer). Superseded by `TPL-E01-06` and moved unmodified to `99_Archive/` on `2026-11-28` per `REC-A04-015` (`A01 §5.7.3`); code locked against reuse |
| `TPL-E01-06` | Executable Template | `99_Archive/TPL-E01-06_Formal-Document-Master_2026-11-29.html` | `E01` | `E01 (v2.6)` | `Deprecated` | Single-file `HTML` Authoring Master (`E01 §5.5`) for full formal documents rendered to `E05 (v2.2)`. Superseded by **Standards Pageworks** (`v1.0`, `REC-A03-001`, `E01 §5.5.12`) following measured Phase 4 output parity verification and moved unmodified to `99_Archive/` on `2026-11-29` per `REC-A04-027` (`A01 §5.7.3`); code locked against reuse |
| `TPL-E04-01` | Executable Template | `03_Templates/TPL-E04-01_Official-Letterhead-Print.pdf` | `E04` | `E04 (v2.0)` | `Approved` | Press-ready A4 official letterhead (`E03` `PDF/X-4`, `FOGRA39` / `ISO` Coated v2 `CMYK`, `2 mm` full-bleed top `24%` / `76%` split accent bar with `3 mm` bleed and `3 mm`-offset `100%` K crop marks, `20 mm` L/R and `16 mm` T/B Safe Margins, rule-free header with `72 mm` curve-outlined `AST-B01-03` lockup and `ISO` 8601 Date/Reference block, rule-free stationery footer with `A03` attribution, embedded `B03 (v3.0.0)` Noto fonts; print on `≥ 120 g/m²` archival stock; Approved `2026-11-26`; empty `/F1` text object removed with a pixel-identical render on `2026-11-27` per `REC-A04-009` (`F-04`); footer raised one `4 mm` step (lowest ink `19.39 mm` above trim) and neutral inks moved to `B02 (v1.3.0) §5.6.1` builds on `2026-11-27` per `REC-A04-009` (`F-03`, `U-01`)) |
| `TPL-E04-02` | Executable Template | `99_Archive/TPL-E04-02_Presentation-Master_2026-11-29.html` | `E04` | `E04 (v2.3)` | `Deprecated` | Single-file offline `16:9` (`1920 px × 1080 px`) `HTML` Authoring Master (`E04 §5.2`, `§5.4.4`; `E01 §5.5`). Superseded by **Standards Pageworks** (`v1.0`, `REC-A03-001`, `E04 §5.4.6`) following measured Phase 4 output parity verification and moved unmodified to `99_Archive/` on `2026-11-29` per `REC-A04-027` (`A01 §5.7.3`); code locked against reuse |
| `TPL-E04-03` | Executable Template | `03_Templates/TPL-E04-03_Official-Letterhead-Digital.pdf` | `E04` | `E04 (v2.0)` | `Approved` | Digital A4 official letterhead (`E01 §5.4` `sRGB`, zero bleed/crop marks, `2 mm` top-edge `24%` / `76%` split accent bar, `20 mm` L/R and `16 mm` T/B Safe Margins, rule-free header with `72 mm` curve-outlined `AST-B01-03` lockup and `ISO` 8601 Date/Reference block, rule-free stationery footer with `A03` attribution, embedded `B03 (v3.0.0)` Noto fonts, live selectable text; Approved `2026-11-26`; empty `/F1` text object removed with a pixel-identical render on `2026-11-27` per `REC-A04-009` (`F-04`); footer raised one `4 mm` step (lowest ink `19.30 mm` above trim) on `2026-11-27` per `REC-A04-009` (`F-03`)) |
| `TPL-G01-01` | Executable Template | `03_Templates/TPL-G01-01_Agents-Playbook-Skeleton.md` | `G01` | `G01 (v4.4)` | `Approved` | `AGENTS.md` Playbook Skeleton: `AGENTS.md` skeleton with canonical platform naming, the Project Profile, Conformance block, `G01 §5.5.10` proactive interactive UI guidance, `G01 §5.10` context-window rules, and `G03 §5.2.2` `Inspection cadence` field (`5.1.5`, `5.2.5`, `5.5.10`, `5.8.1`–`5.8.5`, `5.10.6`) |
| `TPL-G01-02` | Executable Template | `03_Templates/TPL-G01-02_Issue-Template.md` | `G01` | `G01 (v4.4)` | `Approved` | Issue Template: Saved as `.github/ISSUE_TEMPLATE/task.md` (`5.4.1`) |
| `TPL-G01-03` | Executable Template | `03_Templates/TPL-G01-03_Pull-Request-Template.md` | `G01` | `G01 (v4.4)` | `Approved` | Pull Request Template: canonical platform attribution guidance saved as `.github/pull_request_template.md` (`5.1.5`, `5.5.5`) |
| `TPL-G01-04` | Executable Template | `03_Templates/TPL-G01-04_Decision-Record-Template.md` | `G01` | `G01 (v4.4)` | `Approved` | Decision Record (`ADR`) Template: Saved as `docs/adr/NNNN-title.md`, with index-row instructions (`5.8.8`) |
| `TPL-G01-05` | Executable Template | `03_Templates/TPL-G01-05_Handoff-Note.md` | `G01` | `G01 (v4.4)` | `Approved` | Handoff Note: Posted as a pull request or issue comment (`5.5.7`) |
| `TPL-G01-06` | Executable Template | `03_Templates/TPL-G01-06_Code-Owners.txt` | `G01` | `G01 (v4.4)` | `Approved` | `CODEOWNERS` for R2 Paths: Saved as `.github/CODEOWNERS` (`5.3.5`) |
| `TPL-G01-07` | Executable Template | `03_Templates/TPL-G01-07_Chat-Platform-Instruction.txt` | `G01` | `G01 (v4.4)` | `Approved` | Chat-Platform Instruction: System instruction for platforms that cannot read `AGENTS.md`, including `G01 §5.5.10` proactive interactive UI and `G01 §5.10` context-window rules (`5.5.10`, `5.8.6`, `5.10.6`) |
| `TPL-G01-08` | Executable Template | `03_Templates/TPL-G01-08_Agent-Response.md` | `G01` | `G01 (v4.4)` | `Approved` | Agent Response: Form of every answer, acknowledgement, report, and review to the Repository Owner, in chat or in a GitHub comment, with proactive native interactive UI guidance on capable chat surfaces (`5.5.10`) |
| `TPL-G01-09` | Executable Template | `03_Templates/TPL-G01-09_Platform-Capability-Assessment-Handoff.md` | `G01` | `G01 (v4.4)` | `Approved` | Platform Capability Assessment Handoff: authorizes one assessment of a candidate platform (scope, modes, baseline, safety boundaries) |
| `TPL-G01-10` | Executable Template | `03_Templates/TPL-G01-10_Platform-Capability-Assessment-Report.md` | `G01` | `G01 (v4.4)` | `Approved` | Platform Capability Assessment Report: per-operation results, evidence register, proposed registration, and a separate acceptance section |
| `TPL-G01-11` | Executable Template | `03_Templates/TPL-G01-11_Platform-Capability-Test-Catalog.md` | `G01` | `G01 (v4.4)` | `Approved` | Platform Capability Test Catalog: versioned operation tests with outcomes, modes, and negative cases |
| `TPL-G02-01` | Executable Template | `03_Templates/TPL-G02-01_Wait-for-Deploy.sh` | `G02` | `G02 (v2.0)` | `Approved` | Wait-for-Deploy Script: Saved as `scripts/wait-for-sha.sh`; polls the Build Manifest for the merged SHA with cache bypass and a timeout (`5.4.2`) |
| `TPL-G02-02` | Executable Template | `03_Templates/TPL-G02-02_Regression-Issue.sh` | `G02` | `G02 (v2.0)` | `Approved` | Regression Issue Script: Saved as `scripts/report-regression.sh`; opens or comments on the Regression Issue when Live Smoke fails (`5.5.1`) |
| `TPL-G02-03` | Executable Template | `03_Templates/TPL-G02-03_Rollback-Runbook.md` | `G02` | `G02 (v2.0)` | `Approved` | Rollback Runbook Skeleton: Saved as `docs/rollback.md` (`5.7`) |
| `TPL-G03-01` | Executable Template | `03_Templates/TPL-G03-01_Inspection-Report-Template.md` | `G03` | `G03 (v1.2)` | `Approved` | Inspection Report Template: YAML-fronted ten-section cross-product inspection report carrying the `G03 §5.5.5` finding schema, `§5.5.8` tiered summary table, optional `§5.3.5`/`§5.6.5` multi-platform attribution and opaque evidence-handle guidance, and `A04 §5.5.1` header mapping note (`G03 §5.8.1`–`§5.8.2`, backward-compatible with `G03 (v1.0)` reports) |
| `TPL-H01-01` | Executable Template | `03_Templates/TPL-H01-01_CI-Workflow.yml` | `H01` | `H01 (v2.1)` | `Approved` | CI Workflow Skeletons: Saved as `.github/workflows/ci.yml` (Verify Check) and `.github/workflows/e2e.yml` (E2E Check with in-job change detection) (`5.3`–`5.5`) |
| `TPL-H01-02` | Executable Template | `03_Templates/TPL-H01-02_Scheduled-Sync-Job.yml` | `H01` | `H01 (v2.1)` | `Approved` | Scheduled Sync Job: Job fragment that opens or updates a sync pull request and dispatches the Required Checks (`5.6.2`, `5.6.3`) |

---

## 6. Compiled Publications Register

**Controlled Status Values:** `Planned` · `Approved` · `Sync Required` · `Deprecated`

| Code | Publication | File | Compiled Date | Source Manifest | Status | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `PUB-01` | Brand and Design System Guide (`v2.2.18`) | `04_Publications/PUB-01_Brand-and-Design-System-Guide.html` | `2026-12-20` | `A01 (v5.1.0)`, `A02 (v6.1.0)`, `A03 (v1.4.0)`, `A04 (v2.0.0)`, `B01 (v2.2.0)`, `B02 (v2.3.0)`, `B03 (v3.0.0)`, `B04 (v1.3.0)`, `B05 (v1.2.0)`, `C01 (v1.1.2)`, `C02 (v2.0.0)`, `C03 (v1.0.1)`, `C04 (v1.0.2)`, `D01 (v1.4.0)`, `D02 (v2.1.0)`, `D03 (v2.2.0)`, `D04 (v2.0.0)`, `D05 (v1.1.1)`, `E01 (v2.7.2)`, `E02 (v2.0.0)`, `E03 (v1.1.1)`, `E04 (v2.4.2)`, `E05 (v2.2.2)`, `AST-B01-01`–`AST-B01-24`, `AST-D01-01`–`AST-D01-02`, `AST-D03-01`–`AST-D03-02`, `TPL-E04-01`, `TPL-E04-03`, `Dependencies-Manifest.md (v2.1.1)`, `Library-Index.md (v2.8.0)` | `Approved` | Errata `v2.2.18` (`2026-12-20`): Synchronized Table 6 and hero metadata to `A01 (v5.1.0)`, `A02 (v6.1.0)`, `A04 (v2.0.0)`, `C02 (v2.0.0)`, `E02 (v2.0.0)`, and `Library-Index.md (v2.8.0)` following Google Drive mirror retirement (issue `#283`). |
| `PUB-02` | Company Overview (`v2.15.2`) | `04_Publications/PUB-02_Company-Overview.md` | `2026-12-20` | `A01 (v5.1.0)`, `A02 (v6.1.0)`, `A03 (v1.4.0)`, `A04 (v2.0.0)`, `B01 (v2.2.0)`, `B02 (v2.3.0)`, `B03 (v3.0.0)`, `B04 (v1.3.0)`, `B05 (v1.2.0)`, `C01 (v1.1.2)`, `C02 (v2.0.0)`, `C03 (v1.0.1)`, `C04 (v1.0.2)`, `D01 (v1.4.0)`, `D02 (v2.1.0)`, `D03 (v2.2.0)`, `D04 (v2.0.0)`, `D05 (v1.1.1)`, `E01 (v2.7.2)`, `E02 (v2.0.0)`, `E03 (v1.1.1)`, `E04 (v2.4.2)`, `E05 (v2.2.2)`, `G01 (v4.4.0)`, `G02 (v2.0.0)`, `G03 (v1.2.0)`, `H01 (v2.1.0)`, `H02 (v2.0.0)`, `AST-B01-01`–`AST-B01-24`, `AST-D01-01`–`AST-D01-02`, `AST-D03-01`–`AST-D03-02`, `TPL-E04-01`, `TPL-E04-03`, `PUB-01 (v2.2.17)`, `Dependencies-Manifest.md (v2.1.1)`, `Library-Index.md (v2.8.0)` | `Approved` | Errata `v2.15.2` (`2026-12-20`): Synchronized manifest to `A01 (v5.1.0)`, `A02 (v6.1.0)`, `A04 (v2.0.0)`, `C02 (v2.0.0)`, `E02 (v2.0.0)`, `PUB-01 (v2.2.17)`, and `Library-Index.md (v2.8.0)` following Google Drive mirror retirement (issue `#283`). |
| `PUB-03` | AI Design System Context (`v1.6.7`, `DESIGN.md`) | `04_Publications/PUB-03_AI-Design-System-Context.md` | `2026-12-20` | `A01 (v5.1.0)`, `A02 (v6.1.0)`, `A03 (v1.4.0)`, `A04 (v2.0.0)`, `B01 (v2.2.0)`, `B02 (v2.3.0)`, `B03 (v3.0.0)`, `B04 (v1.3.0)`, `B05 (v1.2.0)`, `C01 (v1.1.2)`, `C02 (v2.0.0)`, `C04 (v1.0.2)`, `D01 (v1.4.0)`, `D02 (v2.1.0)`, `D03 (v2.2.0)`, `D04 (v2.0.0)`, `E01 (v2.7.2)`, `E02 (v2.0.0)`, `E04 (v2.4.2)`, `E05 (v2.2.2)`, `AST-B01-01`–`AST-B01-24`, `AST-D01-01`–`AST-D01-02`, `AST-D03-01`–`AST-D03-02`, `Dependencies-Manifest.md (v2.1.1)`, `Library-Index.md (v2.8.0)` | `Approved` | Errata `v1.6.7` (`2026-12-20`): Synchronized Table 5 manifest to `A01 (v5.1.0)`, `A02 (v6.1.0)`, `A04 (v2.0.0)`, `C02 (v2.0.0)`, `E02 (v2.0.0)`, and `Library-Index.md (v2.8.0)` following Google Drive mirror retirement (issue `#283`). |
| `PUB-04` | Standards Pageworks Quick-Start (`v1.4.1`) | `04_Publications/PUB-04_Standards-Pageworks-Quick-Start.md` | `2026-12-20` | `C03 (v1.0.1)`, `C04 (v1.0.2)`, `E01 (v2.7.2)`, `E02 (v2.0.0)`, `E03 (v1.1.1)`, `E04 (v2.4.2)`, `E05 (v2.2.2)`, `Library-Index.md (v2.7.0)` | `Approved` | Errata `v1.4.1` (`2026-12-20`): Synchronized governing standards and Section 5.1 source manifest to `E02 (v2.0.0)` and `Library-Index.md (v2.7.0)` following Google Drive mirror retirement (issue `#283`). |
| `PUB-05` | AI-Assisted Development Adoption Guide (`v1.13.2`) | `04_Publications/PUB-05_AI-Assisted-Development-Adoption-Guide.md` | `2026-12-20` | `A01 (v5.1.0)`, `A02 (v6.1.0)`, `A04 (v2.0.0)`, `C01 (v1.1.2)`, `C02 (v2.0.0)`, `C04 (v1.0.2)`, `E02 (v2.0.0)`, `G01 (v4.4.0)`, `G02 (v2.0.0)`, `G03 (v1.2.0)`, `H01 (v2.1.0)`, `H02 (v2.0.0)`, `Library-Index.md (v2.8.0)` | `Approved` | Errata `v1.13.2` (`2026-12-20`): Synchronized Section 1.1 manifest to `A01 (v5.1.0)`, `A02 (v6.1.0)`, `A04 (v2.0.0)`, `C02 (v2.0.0)`, `E02 (v2.0.0)`, and `Library-Index.md (v2.8.0)` following Google Drive mirror retirement (issue `#283`). |

---

## 7. Governance Records Register

**Controlled Status Values:** `Open` · `Approved` · `Rejected` · `Expired` · `Revoked` · `Closed`

[Governance record table](05_Records/Records-Index.md)

---

## 8. Controlled Layers & Third-Party Dependencies Reference

### Controlled Layer Hubs (`A02 §5.5.6`–`§5.5.7`)

| Layer | Hub | Path | Status | Governing Standard | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `07_Documentation` | Documentation Hub | `07_Documentation/README.md` | `Approved` | `A02` | Contributor documentation hub, ordered `NN_Title-Words/` chapters, and separate `99_Plans/` (`REC-A04-078`) |
| `08_Tools` | Tools & Library Checks Hub | `08_Tools/README.md` | `Approved` | `A02` | Verification, build, and release scripts (`snake_case.py`) and lowercase `kebab-case/` domain guides (`REC-A04-078`) |

### Third-Party Dependencies (`A02 §5.5.4`)

*Authoritative package inventory, rights holders, licenses, and checksums reside in `06_Dependencies/Dependencies-Manifest.md` (`v3.0.0`, `Approved`, governed by `A02 §5.5.4` and `A03 §5.6.2`).*

| Category | Directory | Packages / Files | Governing Standards | License / Scope |
| :--- | :--- | :--- | :--- | :--- |
| **Brand Typefaces** | `06_Dependencies/Fonts/` | `3` packages (`Noto Sans Display/`, `Noto Sans/`, `Noto Sans Mono/` — static template binaries + `OFL.txt`) | `B03` | `SIL OFL-1.1` |
| **Print Color Profiles** | `06_Dependencies/Color-Profiles/` | `1` profile (`ISOcoated_v2_eci.icc`) | `B02`, `E03` | European Color Initiative (`ECI`) / Heidelberger Druckmaschinen AG (`ISO Coated v2 (ECI)`, internal prepress & `PDF/X-4` OutputIntent only) |

---

## 9. Coverage Summary

| Status | Count | Codes |
| :--- | :--- | :--- |
| **Approved** | `28` | `A01`, `A02`, `A03`, `A04`, `B01`, `B02`, `B03`, `B04`, `B05`, `C01`, `C02`, `C03`, `C04`, `D01`, `D02`, `D03`, `D04`, `D05`, `E01`, `E02`, `E03`, `E04`, `E05`, `G01`, `G02`, `G03`, `H01`, `H02` |
| **In Review** | `0` | `—` |
| **Draft** | `0` | `—` |
| **Planned** | `0` | `—` |
| **Deprecated** | `0` | `—` |
| **Reserved Series** | `1` | `F` |

---

## 10. Revision History

[Earlier revisions](07_Documentation/Library-Revision-History.md)

| Version | Date | Type | Summary of Changes | Approver |
| :--- | :--- | :--- | :--- | :--- |
| `v2.8.0` | `2026-12-20` | Minor | Separate governance records and older revisions and synchronize A01, A02 and H01. | Hary Irfantri |
| `v2.7.0` | `2026-12-20` | Minor | Issue #283: retire Google Drive Distribution Mirror and Cold Archive; sync A01 (v5.0.0), A02 (v6.0.0), A04 (v2.0.0), C02 (v2.0.0), E02 (v2.0.0), PUB-01..PUB-05, and REC-A04-087. | Hary Irfantri |
| `v2.6.8` | `2026-12-20` | Errata | Synced `G01` (`v4.4.0`, `MINOR`), re-pinned `TPL-G01-01`–`TPL-G01-11` (`G01 (v4.4)`), updated `PUB-02 (v2.15.0)` and `PUB-05 (v1.13.0)`, and registered `REC-A04-086` Pre-Release Gate under `A01 §5.5.6` (issue `#281`). | Hary Irfantri |
| `v2.6.7` | `2026-12-16` | Errata | Synced `G03` (`v1.2.0`, `MINOR`): Issues #277 and #278: codify platform-neutral Inspector execution under Approver run authorization with per-batch attribution and per-finding 5.7.5 closure independence (5.3.5, 5.7.7), opaque-handle restricted-evidence handoff with public CI fail-closed guard (5.6.5), and additive conformance check G03-C13; re-pin TPL-G03-01 to G03 (v1.2). | Hary Irfantri |
| `v2.6.6` | `2026-12-16` | Errata | Synced `G01` (`v4.3.0`, `MINOR`), re-pinned `TPL-G01-01`–`TPL-G01-11` (`G01 (v4.3)`), updated `PUB-02 (v2.13.0)` and `PUB-05 (v1.11.0)`, and registered `REC-A04-084` Pre-Release Gate under `A01 §5.5.6` (issue `#271`). | Hary Irfantri |
