# E04 — Correspondence & Presentations

| Field | Value |
| :--- | :--- |
| **Code** | `E04` |
| **Version** | `v2.4.3` |
| **Status** | `Approved` |
| **Effective Date** | `2026-12-24` |
| **Next Review** | `2027-05-23` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Supersedes** | `None` |
| **Governs** | `TPL-E04-01`, `TPL-E04-03` |

## 1. Purpose

This standard defines layout, attribution, typography, and template rules for official letterheads, memoranda, presentation slide decks, operational workbooks, and corporate email signatures across **Irvantri Standards** (`Irvantri Standards Pte. Ltd.`). It ensures daily institutional correspondence, external presentations, and structured spreadsheets maintain consistent brand identity and legal attribution.

## 2. Scope & Applicability

### 2.1 In Scope
This standard applies to:
* All official corporate letterheads, formal letters, and internal or external memoranda issued by **Irvantri Standards** (`Irvantri Standards Pte. Ltd.`).
* All external and internal presentation slide deck masters, pitch decks, and briefing decks.
* All manually authored operational spreadsheets and structured workbooks—such as Google Sheets templates—used for registers, trackers, and schedules.
* All corporate email signatures used on official **Irvantri Standards** accounts.
* All executable correspondence, presentation, and workbook templates (`TPL-E04`) registered in `Library-Index.md` and Section 7 of this standard.

### 2.2 Out of Scope
This standard does not govern:
* Multi-page formal report covers, metadata panels, or running headers and footers (governed by `E01`).
* Non-approved document banners, watermarks, or the preservation of historical revisions (governed by `E02`).
* Commercial press bleed, ink limits, or vendor color proofing procedures (governed by `E03`).
* System-generated Comma-Separated Values (`CSV`) exports and automated data feeds produced by software systems (governed by `D05`).
* Corporate website footers, navigation bars, or digital product interfaces (governed by `D02` and `D03`).

## 3. Normative References

The following documents are referenced in this standard. For undated references, the latest approved edition applies.
* `Library-Index.md` — Standards Design Library Index (`v2.0.0` or later).
* `A01` — Document Control & Lifecycle.
* `A02` — Taxonomy, Coding & File Naming.
* `A03` — Entity & Brand Architecture.
* `A04` — Compliance, Reviews & Exceptions.
* `B01` — Marks & Lockups.
* `B02` — Color System.
* `B03` — Typography.
* `B04` — Grids, Spacing & Graphic Devices.
* `C01` — Voice, Tone & Plain Language.
* `C02` — Terminology & Controlled Vocabulary.
* `C04` — Data, Dates & Citation Formatting.
* `D01` — Design Tokens & Architecture.
* `D03` — Interface Components & Patterns.
* `D04` — Accessibility & Usability.
* `E01` — Formal Document Layout.
* `E02` — Versioning & Draft Marking.
* `E03` — Print & Production Specifications.

## 4. Terms & Definitions

For terms shared across the library, refer to `Library-Index.md`, `C02`, `A02`, `A03`, `B01`, `B02`, `B03`, `B04`, `C01`, `C04`, `E01`, `E02`, and `E03`. For the purposes of this standard, the following definitions apply:
* **Corporate Email Signature:** A standardized text or `HTML` closing block appended to official email correspondence displaying sender identity, entity attribution, and contact details.
* **Letterhead:** A pre-formatted stationery layout carrying official brand marks, entity details, and margin geometry for formal letters and notices.
* **Operational Workbook:** A manually authored spreadsheet file—such as a Google Sheets template—structured with a controlled metadata tab and standardized data tabs for registers, trackers, or schedules.
* **Slide Deck Master:** A controlled presentation template defining aspect ratio, grid alignment, typography hierarchy, and cover or closing attribution slides.

## 5. Requirements

### 5.1 Official Letterheads & Memoranda
**5.1.1** Official letterheads and formal memoranda SHALL use A4 (`210 mm × 297 mm`) trim dimensions (`E03 §5.1.1`) and align margins to the `4 mm` Base Unit (`B04 §5.1.2`).

**5.1.2** Letterheads SHALL place the Parent-Endorsed Lockup (`B01 §5.2.1`) within `16 mm` Safe Margins (`E03 §5.1.2`) and maintain `0.25×` Primary Symbol width Clear Space (`B01 §5.3.1`).

**5.1.3** Formal correspondence SHALL display `Irvantri Standards Pte. Ltd.` (`A03 §5.2.3`), `A member of Irvantri Group` (`A03 §5.3.3`), and International Organization for Standardization (`ISO`) 8601 dates (`YYYY-MM-DD`) (`C04 §5.1.1`).

**5.1.4** Formal letters and memoranda SHALL use United States English (`en-US`) (`C01 §5.6.1`), SHALL NOT use contractions (`C01 §5.2.1`), and SHALL NOT bind `Irvantri Group Pte. Ltd.` (`A03 §5.2.4`).

**5.1.5** Printed single-sheet stationery SHALL use at least `120 g/m²` uncoated archival paper stock (`E03 §5.2.1`) and `B02` `ISO` Coated v2 color builds (`E03 §5.3.1`).

**5.1.6** Official letterheads and memoranda distributed electronically as `PDF` files SHALL conform to the `E01 §5.4` Digital Distribution `PDF` Profile.

### 5.2 Presentation Slide Deck Masters
**5.2.1** Official presentation slide decks SHALL use a `16:9` widescreen aspect ratio (`1920 px × 1080 px`) aligned to the `4 px` digital Base Unit (`B04 §5.1.1`, `C04 §5.3.2`).

**5.2.2** Presentation cover or closing slides SHALL display the Parent-Endorsed Lockup (`B01 §5.2.1`) and `A member of Irvantri Group` (`A03 §5.3.3`). Closing slides SHALL include `© [YYYY] Irvantri Standards Pte. Ltd. All rights reserved.` (`A03 §5.6.1`).

**5.2.3** Slide titles SHALL use the Display Typeface (`B03 §5.1.1`) and body copy SHALL use the Text Typeface (`B03 §5.1.1`) at `16 pt` minimum (`C04 §5.3.2`). Slide text SHALL meet Web Content Accessibility Guidelines (`WCAG`) 2.2 Level AA contrast (`B02 §5.5.1`).

**5.2.4** Slide layouts SHOULD follow the `75%` neutral, `20%` blue/navy, and `5%` **Signal Red** (`#DE0029`) balance (`B02 §5.4.1`). External presentations SHALL NOT display internal project codenames (`A03 §5.4.2`, `C02 §5.3.3`).

**5.2.5** Non-Approved presentation decks distributed externally for review SHALL display their controlled `C02 §5.4.1` status and version on the cover slide (`E02 §5.1.1`, `§5.2.1`).

**5.2.6** Slide decks on the `1920 px × 1080 px` canvas (`5.2.1`) SHALL apply the type scale below, published as `AST-D01-01` tokens (`D01`). At `96 px` per inch, `16 pt` equals `21.33 px`, so `24 px` is the smallest size on the `4 px` Base Unit that meets the `5.2.3` minimum. No slide text SHALL be set below `24 px`.

| Slide Role | Typeface | Size | Weight | Line Height | Token |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Slide title | Display Typeface (Noto Sans Display) | `64 px` | `800` | `1.2` | `primitive.font.size.slide-title` |
| Slide heading | Display Typeface (Noto Sans Display) | `40 px` | `700` | `1.2` | `primitive.font.size.slide-heading` |
| Slide body and captions | Text Typeface (Noto Sans) | `24 px` | `400` | `1.5` | `primitive.font.size.slide-body` |

### 5.3 Corporate Email Signatures
**5.3.1** Corporate email signatures SHALL use `HTML` or plain text with system sans-serif fallback fonts (`B03 §5.1.4`) and SHALL NOT replace the full signature with a raster image (`B01 §5.1.2`).

**5.3.2** Every corporate email signature SHALL follow the ordered block below, preserving `Irvantri Standards Pte. Ltd.` (`A03 §5.2.3`) and `A member of Irvantri Group` (`A03 §5.3.3`):

```text
[Full Name] | [Role Title]
Direct: +[Country Code] [Employee Number]
[Official Logo]
Irvantri Standards Pte. Ltd.
A member of Irvantri Group
[Official URL] | Office: +[Country Code] [Office Line]
```

> **Informative Note:** Omit the `Direct:` line when no employee-assigned corporate number exists, omit `| Office: +[Country Code] [Office Line]` when no main office line applies, and omit `[Official Logo]` in plain-text email clients (`C04 §5.4.1`).

**5.3.3** Where `[Official Logo]` appears in an `HTML` signature, it SHALL use a lossless `PNG` exported from an `AST-B01` `SVG` master with `0.25×` Clear Space (`B01 §5.1.2`, `§5.3.1`). The image SHALL use the Primary Master Lockup (`140 px` minimum) or Primary Symbol (`28 px × 28 px` minimum) with `alt="Irvantri Standards"` (`B01 §5.3.2`). Email signatures SHALL NOT embed the Parent-Endorsed Lockup image (`B01 §5.2.3`).

**5.3.4** Corporate email signatures SHALL omit unused telephone lines and trailing delimiters (`C04 §5.4.1`) and SHALL NOT use unofficial telephone abbreviations (`C02 §5.2.4`). Signatures SHALL NOT include personal phone numbers, personal quotes, promotional superlatives (`C01 §5.1.2`), unauthorized endorsement variants (`A03 §5.3.2`), or unauthorized badges (`A03 §5.5.4`).

### 5.4 Executable Templates (`TPL-E04`) & Corporate Boilerplates
**5.4.1** Shared letterhead, memorandum, and slide deck master files SHALL be registered as `TPL-E04` Executable Templates in `Library-Index.md` and Section 7, pinned to `E04 (vMAJOR.MINOR)` (`A01 §5.7.4`, `A02 §5.7.2`).

**5.4.2** External proposals and correspondence containing standardized company descriptions SHALL reproduce an approved `C01 §5.5.1` boilerplate verbatim without altering corporate names (`A03 §5.2.1`).

**5.4.3** Page-based letterhead and memorandum templates (`TPL-E04`) created or revised on or after `2026-11-28` SHALL meet the `HTML` Authoring Master Profile in `E01 §5.5`.

**5.4.4** A slide deck master maintained in `HTML` SHALL meet `E01 §5.5.3`, `§5.5.4`, `§5.5.6`, `§5.5.8`, and `§5.5.9`. It SHALL apply `E01 §5.5.5` to the `1920 px × 1080 px` slide canvas (`5.2.1`) in place of the A4 trim.

**5.4.5** Where users edit slides or workbooks in an office tool, a slide deck master or workbook template MAY also exist as a native or Cloud-Native Office File (`A02 §5.4.6`). It SHALL hold its own `TPL-E04` code. A slide file SHALL apply the `5.2.1` geometry and the `5.2.6` type scale. A workbook template SHALL meet Section `5.5`.

**5.4.6** **Standards Pageworks** (`REC-A03-001`, `Irvantri-Standards/standards-pageworks`) is the authoritative interactive authoring environment for `16:9` presentation slide decks governed by Section `5.2`. **Standards Pageworks** SHALL meet Clauses `5.2.1`–`5.2.6`, `5.4.4`, and `E01 §5.5.12`, operate offline without external runtime requests, and preserve backwards-compatible Filled Copy import from retired `TPL-E04-02` files.

### 5.5 Operational Spreadsheets & Workbooks
**5.5.1** Manually authored operational workbooks SHALL include a leading `Overview` tab recording title, version (`vMAJOR.MINOR.ERRATA`), `C02` status, Owner, and last updated date (`YYYY-MM-DD`) (`A01 §5.5.1`, `C04 §5.1.1`). The `Overview` tab SHALL display `Irvantri Standards Pte. Ltd.` and `A member of Irvantri Group` (`A03 §5.2.3`, `§5.3.3`).

**5.5.2** Data tabs in operational workbooks SHALL use the Text Typeface (`B03 §5.1.1`) with tabular numerals (`B03 §5.3.1`) and freeze header rows. Table headers SHALL use `B02` palette tokens meeting `WCAG` 2.2 Level AA contrast (`B02 §5.5.1`). Codes and version strings SHOULD use the Monospace Typeface (`B03 §5.1.2`).

**5.5.3** Data tabs SHALL declare shared units in column headers (`C04 §5.4.2`) and format calendar dates as `YYYY-MM-DD` (`C04 §5.1.1`). Empty cells SHALL display `None` or `—` (`C04 §5.4.1`), and status columns SHALL pair exact `C02 §5.4.1` strings with `B02 §5.3.1` semantic colors.

**5.5.4** Shared operational workbook templates SHALL be registered as `TPL-E04` Executable Templates in `Library-Index.md` and Section 7, pinned to `E04 (vMAJOR.MINOR)` (`A01 §5.7.4`, `A02 §5.4.6`).

## 6. Conformance & Verification

A letterhead, memorandum, presentation deck, operational workbook, email signature, or template conforms to `E04` if and only if all of the following objective checks pass:

| Check ID | Verification Criterion | Method |
| :--- | :--- | :--- |
| `E04-C1` | Letterheads and memoranda use A4 / `4 mm` geometry (`5.1.1`), `B01` lockup within `16 mm` Safe Margins (`5.1.2`), required `A03`/`ISO` 8601 attribution (`5.1.3`), formal `en-US` copy without contractions or parent-entity binding (`5.1.4`), `120 g/m²` archival stock when printed (`5.1.5`), and `E01 §5.4` digital `PDF` rules when distributed electronically (`5.1.6`). | Correspondence & channel audit |
| `E04-C2` | Slide decks use `16:9` (`1920 px × 1080 px`) aligned to `4 px` (`5.2.1`), display `B01`/`A03` cover and closing attribution (`5.2.2`), use the `B03` Display Typeface and `16 pt` minimum Text Typeface meeting `WCAG` 2.2 Level AA contrast (`5.2.3`), omit external codenames (`5.2.4`), mark non-Approved review decks (`5.2.5`), and apply the `64 px` / `40 px` / `24 px` slide type scale with no slide text below `24 px` (`5.2.6`). | Slide master & deck audit |
| `E04-C3` | Corporate email signatures use `HTML` or plain text with sans-serif fallbacks without full-signature raster images (`5.3.1`), follow the mandatory ordered block (`5.3.2`), use an `AST-B01`-derived Primary Master Lockup or Primary Symbol `PNG` without embedding the Parent-Endorsed Lockup (`5.3.3`), and omit unused lines, unofficial abbreviations, personal numbers, quotes, hype, altered endorsements, or unauthorized badges (`5.3.4`). | Email client & copy check |
| `E04-C4` | Shared correspondence and slide templates are registered as `TPL-E04` in `Library-Index.md` and Section 7 pinned to `E04 (vMAJOR.MINOR)` (`5.4.1`), company descriptions reproduce approved `C01 §5.5.1` boilerplates verbatim (`5.4.2`), page-based templates meet `E01 §5.5` (`5.4.3`), `HTML` slide masters meet the listed `E01 §5.5` clauses on the `16:9` canvas (`5.4.4`), native companion files meet `5.2.1` and `5.2.6` or Section `5.5` (`5.4.5`), and **Standards Pageworks** meets `5.2.1`–`5.2.6`, `5.4.4`, `E01 §5.5.12`, offline operation, and retired `TPL-E04-02` Filled Copy import (`5.4.6`). | Template, app & boilerplate audit |
| `E04-C5` | Operational workbooks include a leading `Overview` tab with required metadata and `A03` attribution (`5.5.1`), apply `B03` typography, frozen headers, and `WCAG` 2.2 Level AA `B02` styling (`5.5.2`), enforce `C04` units, `YYYY-MM-DD` dates, non-blank cells, and `C02` status styling (`5.5.3`), and register shared workbook templates as `TPL-E04` (`5.5.4`). | Workbook & template audit |

Exceptions to any requirement in this standard require a formal, time-boxed waiver approved and logged in accordance with `A04`.

## 7. Linked Artifacts

| Code | Artifact | File | Pinned Version | Status | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `TPL-E04-01` | Official Letterhead Template (Print) | `03_Templates/TPL-E04-01_Official-Letterhead-Print.pdf` | `E04 (v2.0)` | `Approved` | Press-ready A4 official letterhead (`E03` `PDF/X-4`, `FOGRA39` / `ISO` Coated v2 `CMYK`, `2 mm` full-bleed top `24%` / `76%` split accent bar with `3 mm` bleed and `3 mm`-offset `100%` K crop marks, `20 mm` L/R and `16 mm` T/B Safe Margins, rule-free header with `72 mm` curve-outlined `AST-B01-03` lockup and `ISO` 8601 Date/Reference block, rule-free stationery footer with `A03` attribution, embedded `B03 (v2.0.0)` Noto fonts; print on `≥ 120 g/m²` archival stock; Approved `2026-11-26`; footer raised one `4 mm` step (lowest ink `19.39 mm` above trim) and neutral inks moved to `B02 (v1.3.0) §5.6.1` builds on `2026-11-27` per `REC-A04-009` (`F-03`, `U-01`)) |
| `TPL-E04-02` | Presentation Deck Master | `99_Archive/TPL-E04-02_Presentation-Master_2026-11-29.html` | `E04 (v2.3)` | `Deprecated` | Single-file offline `16:9` (`1920 px × 1080 px`) `HTML` Authoring Master (`E04 §5.2`, `§5.4.4`; `E01 §5.5`). Superseded by **Standards Pageworks** (`v1.0`, `REC-A03-001`, `5.4.6`) following measured Phase 4 output parity verification and moved unmodified to `99_Archive/` on `2026-11-29` per `REC-A04-027` (`A01 §5.7.3`); code locked against reuse (`A02 §5.3.2`) |
| `TPL-E04-03` | Official Letterhead Template (Digital) | `03_Templates/TPL-E04-03_Official-Letterhead-Digital.pdf` | `E04 (v2.0)` | `Approved` | Digital A4 official letterhead (`E01 §5.4` `sRGB`, zero bleed/crop marks, `2 mm` top-edge `24%` / `76%` split accent bar, `20 mm` L/R and `16 mm` T/B Safe Margins, rule-free header with `72 mm` curve-outlined `AST-B01-03` lockup and `ISO` 8601 Date/Reference block, rule-free stationery footer with `A03` attribution, embedded `B03 (v2.0.0)` Noto fonts, live selectable text; Approved `2026-11-26`; footer raised one `4 mm` step (lowest ink `19.30 mm` above trim) on `2026-11-27` per `REC-A04-009` (`F-03`)) |

## 8. Revision History

| Version | Date | Type | Summary of Changes | Approver |
| :--- | :--- | :--- | :--- | :--- |
| `v2.4.3` | `2026-12-24` | Errata | Issue #368: removed the retired archive suffixes from the scope note in 2.2 (F-102-08). | Hary Irfantri |
| `v2.4.2` | `2026-12-13` | Errata | Corrected the Standards Pageworks repository path to Irvantri-Standards/standards-pageworks in 5.4.6 (issue #212). | Hary Irfantri |
| `v2.4.1` | `2026-12-03` | Errata | Updated Standards Pageworks repository location to haryirfantri/standards-pageworks in §5.4.6. | Hary Irfantri |
| `v2.4.0` | `2026-11-29` | Minor | Designated Standards Pageworks (REC-A03-001) as authoritative 16:9 presentation authoring environment (5.4.6), extended E04-C4, removed TPL-E04-02 from Governs, and deprecated TPL-E04-02 to 99_Archive/ per REC-A04-027. | Hary Irfantri |
| `v2.3.2` | `2026-11-29` | Errata | Promoted TPL-E04-02 (03_Templates/TPL-E04-02_Presentation-Master.html) from Planned to Approved and re-pinned to E04 (v2.3) in Section 7 per A01 §5.5.7. | Hary Irfantri |
| `v2.3.1` | `2026-11-28` | Errata | Renamed library references to `Standards Design` and raised the `Library-Index.md` reference floor to `v2.0.0` per `A01 §5.5.5`, `§5.5.7`, and `REC-A04-016`. | Hary Irfantri |
| `v2.3.0` | `2026-11-28` | Minor | Added `5.4.3` applying the `E01 §5.5` `HTML` Authoring Master Profile to page-based letterhead and memorandum templates created or revised from `2026-11-28`, `5.4.4` applying it to `HTML` slide masters on the `1920 px × 1080 px` canvas, and `5.4.5` permitting native or Cloud-Native Office File companions for slide and workbook templates; extended `E04-C4`; added `D03` and `D04` and updated the `Library-Index.md` reference floor (`v1.2.24`) in Section 3, per `REC-A04-014`. Existing templates keep their pins. | Hary Irfantri |
| `v2.2.0` | `2026-11-27` | Minor | Added `5.2.6` slide type scale (`64 px` title, `40 px` heading, `24 px` body minimum, line heights `1.2` / `1.5`) published as `AST-D01-01` tokens, added `D01` to Section 3, and extended `E04-C2`, per `REC-A04-009` (`F-02`); updated Section 7 notes for `TPL-E04-01` and `TPL-E04-03` after the footer move and `B02 (v1.3.0)` ink sync (`F-03`, `U-01`). | Hary Irfantri |
| `v2.1.1` | `2026-11-26` | Errata | Removed cancelled `Planned` Google Workspace rows (`TPL-E04-04`, `TPL-E04-05`) from `Governs` and Section 7 (`A02 §5.3.1`), updated `TPL-E04-02` (`Planned`) to `HTML/CSS` to `sRGB` `PDF` concise pitch deck scope, and updated the `Library-Index.md` reference floor (`v1.2.9`) in Section 3 per `A01 §5.5.7`. | Hary Irfantri |
| `v2.1.0` | `2026-11-26` | Minor | Added Section `5.5` (`5.5.1`–`5.5.4`) and Check `E04-C5` governing manually authored operational spreadsheets and workbooks; defined Operational Workbook in Section 4 and expanded Sections 1 and 2 (`D05` boundary); registered `TPL-E04-04` (`Google Docs`, `Planned`) and `TPL-E04-05` (`Google Sheets`, `Planned`) in `Governs` and Section 7; aligned `TPL-E04-02` (`Planned`) with Cloud-Native Office File naming (`A02 §5.4.6`) and concise pitch deck scope; and updated the `Library-Index.md` reference floor (`v1.2.8`). | Hary Irfantri |
| `v2.0.1` | `2026-11-26` | Errata | Promoted `TPL-E04-01` (`03_Templates/TPL-E04-01_Official-Letterhead-Print.pdf`) and `TPL-E04-03` (`03_Templates/TPL-E04-03_Official-Letterhead-Digital.pdf`), both pinned to `E04 (v2.0)`, from `Planned` to `Approved` in Section 7 and updated the `Library-Index.md` reference floor (`v1.2.7`) in Section 3 per `A01 §5.5.7`. | Hary Irfantri |
| `v2.0.0` | `2026-11-26` | Major | Decoupled Clause `5.2.3`, Check `E04-C2`, and Section 7 (`TPL-E04-02` notes) from retired hardcoded `Montserrat` and `Inter` typeface names to reference the `B03 §5.1.1` Display and Text Typefaces in alignment with `B03 (v2.0.0)`; updated `Library-Index.md` reference floor (`v1.2.1`); and re-pinned `TPL-E04-01`–`03` (`Planned`) to `E04 (v2.0)`. | Hary Irfantri |
| `v1.1.0` | `2026-11-26` | Minor | Added `5.1.6` aligning digital letterheads and memoranda with `E01 §5.4`, added `E01` to Section 3 and `E04-C1`, refined `TPL-E04-01` Title Slug (`-Print`) per `A02 §5.3.3`, registered `TPL-E04-03` (`Planned`), updated `Governs` header, and re-pinned `TPL-E04-01`–`03` to `E04 (v1.1)`. | Hary Irfantri |
| `v1.0.1` | `2026-11-25` | Errata | Populated `Governs` header (`TPL-E04-01`, `TPL-E04-02`) to match active Section 7 artifacts per `A01 (v1.2.0) §5.2.8` and `REC-A04-005` (`F-07`). | Hary Irfantri |
| `v1.0.0` | `2026-11-23` | Major | Initial approved baseline of `E04` (Correspondence & Presentations), locking A4 letterhead and memorandum rules, `16:9` slide deck master typography and attribution rules, six-line corporate email signature structure with `Direct:`/`Office:` phone fields and `B01` logo rules, `C01` boilerplate fidelity, and `TPL-E04-01`/`TPL-E04-02` registration. | Hary Irfantri |
| `v0.1.0` | `2026-11-23` | Pre-Release | Initial draft establishing A4 letterhead and memorandum rules, `16:9` slide deck master typography and attribution rules, plain-text/`HTML` corporate email signature structure, `C01` boilerplate fidelity, and `TPL-E04` template registration. | Hary Irfantri |
