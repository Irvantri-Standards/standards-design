# C02 — Terminology & Controlled Vocabulary

| Field | Value |
| :--- | :--- |
| **Code** | `C02` |
| **Version** | `v2.0.0` |
| **Status** | `Approved` |
| **Effective Date** | `2026-12-20` |
| **Next Review** | `2027-04-15` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Supersedes** | `None` |
| **Governs** | `None` |

## 1. Purpose

This standard establishes the canonical library glossary, controlled acronyms and expansion exemptions, approved offering and sub-brand names, fixed lifecycle status vocabularies, and prohibited term rules for **Irvantri Standards** (`Irvantri Standards Pte. Ltd.`). It ensures consistent terminology across all normative standards, digital interfaces, publications, and corporate communications.

## 2. Scope & Applicability

### 2.1 In Scope
This standard applies to:
* All normative standards (`A01`–`H99`), Master Assets (`AST-`), Executable Templates (`TPL-`), Compiled Publications (`PUB-`), Governance Records (`REC-`), and registers tracked in `Library-Index.md`.
* All digital products, user interfaces, system messages, and generated outputs (`D01`–`D05`).
* All formal documents, proposals, presentations, and external corporate communications (`E01`–`E05`).

### 2.2 Out of Scope
This standard does not govern:
* Editorial voice, tone registers, sentence limits, or United States English (`en-US`) spelling mechanics (governed by `C01`).
* User Interface (`UI`) microcopy patterns for error messages, confirmations, and empty states (governed by `C03`).
* Corporate entity hierarchy, brand architecture tiers, or legal attribution rules (governed by `A03`, which this standard mirrors by reference).
* Client-specific domain glossaries mandated by external project contracts.

## 3. Normative References

The following documents are referenced in this standard. For undated references, the latest approved edition applies.
* `Library-Index.md` — Standards Design Library Index (`v2.0.0` or later).
* `A01` — Document Control & Lifecycle.
* `A02` — Taxonomy, Coding & File Naming.
* `A03` — Entity & Brand Architecture.
* `A04` — Compliance, Reviews & Exceptions.
* `C01` — Voice, Tone & Plain Language.
* `C04` — Data, Dates & Citation Formatting.

## 4. Terms & Definitions

This section consolidates shared terms used across Standards Design. Specialized terms unique to an individual standard are defined in Section 4 of that standard (`A01`, `A02`, `A03`, `A04`, and `C01`).
* **Acronym:** An abbreviation formed from the initial letters of a multi-word phrase and pronounced either as a word or letter-by-letter (an initialism).
* **Author:** In a development-workflow standard, the agent session or human that implements one issue on one branch and opens its pull request. This differs from the document-control sense of drafting a controlled item, which `A01` assigns to the Owner.
* **Automation:** In a development-workflow standard, the continuous-integration system, deploy platform, or scheduled job that runs Required Checks, builds previews, deploys the main branch, and opens regression issues. Automation does not merge or roll back.
* **Change Reviewer:** In a development-workflow standard, the party that checks a pull request against its issue's scope and acceptance criteria: a human or an agent session that did not write the pull request, or the Repository Owner where the standard so requires. A Change Reviewer that pushes to the branch it reviews becomes an Author for that change. See the Informative Note after this list.
* **Controlled Vocabulary:** An approved, finite set of canonical terms, status labels, and identifiers mandated for consistent use across registers, interfaces, and documents.
* **Deployed-App Profile:** The class of in-scope repositories whose `main` branch deploys automatically to a production environment. Clauses that apply only to these repositories open with "Where the repository deploys to production, …"; a repository outside the profile marks those clauses `N/A` in its conformance record.
* **Deprecated Term:** A retired offering name, legacy code prefix, or superseded phrase that is prohibited from active use.
* **Functional Descriptor:** An approved noun or noun phrase appended to the Master Brand (`Irvantri Standards [Descriptor]`) to identify a `Tier 2` Named Offering under `A03`.
* **Glossary:** The authoritative alphabetized register of approved terms and definitions maintained in this standard.
* **Repository Owner:** In a development-workflow standard, the human who orders the backlog, merges, changes repository settings and rulesets, and rolls back production.
* **Required Check:** An automated check that the repository ruleset requires to pass before a pull request can merge.
* **Risk Class:** The label an issue carries to set the review depth for its change: `R0` (trivial: documentation, copy, comments, test-only changes), `R1` (normal: ordinary code changes), or `R2` (high: dependencies, CI workflows, authentication, storage schema or migrations, file import or parsing, security headers, deploy configuration, `AGENTS.md` rules, CODEOWNERS, anything hard to undo, and any path the repository profile records as an R2 path). A Change Reviewer may raise the class but not lower it.
* **Status Vocabulary:** The fixed set of lifecycle state strings permitted for a given class of controlled item or logged record.

> **Informative Note:** *Repository Owner* and *Change Reviewer* are development-workflow roles and are not the `A01` *Owner* and *Reviewer*. The `A01` Owner is accountable for drafting and maintaining a controlled item; the `A01` Reviewer verifies conformance under `A04`. One person can hold both an `A01` role and a development-workflow role, but the terms are not interchangeable, so development-workflow standards avoid bare "Owner" and "Reviewer" for the development-workflow roles.

## 5. Requirements

### 5.1 Authoritative Library Glossary & Entity Mirror
**5.1.1** Controlled documents, digital interfaces, and corporate communications SHALL use the canonical terms defined in Section 4 and in the authoritative definitions of `A01`, `A02`, `A03`, `A04`, and `C01`.

**5.1.2** Where a domain-specific term is introduced in a normative standard, the Owner SHALL define that term in Section 4 of that standard rather than redefining an existing `C02` term.

**5.1.3** Corporate and legal entity names SHALL reproduce the exact strings locked in `A03 §5.2.1` without alteration:

| Identity Element | Authoritative Value | Governing Source |
| :--- | :--- | :--- |
| **Master Brand** | `Irvantri Standards` | `A03 §5.2.1` |
| **Legal Entity Name** | `Irvantri Standards Pte. Ltd.` | `A03 §5.2.1` |
| **Parent Entity Brand** | `Irvantri Group` | `A03 §5.2.1` |
| **Parent Legal Entity Name** | `Irvantri Group Pte. Ltd.` | `A03 §5.2.1` |
| **Endorsement Line** | `A member of Irvantri Group` | `A03 §5.2.1`, `§5.3.1` |

### 5.2 Acronyms, Initialisms & Expansion Exemptions
**5.2.1** Authors SHALL expand every acronym or initialism on first occurrence in a standalone document or page as `Full Term (ACRONYM)` per `C01 §5.3.3`, unless exempted in Clause `5.2.2`.

**5.2.2** The following established technical format and protocol initialisms MAY appear without first-occurrence expansion in technical specifications, digital interfaces, and normative standards, provided their uppercase casing matches `A02 §5.4.4`:

| Initialism | Full Term | Permitted Context |
| :--- | :--- | :--- |
| `ASCII` | American Standard Code for Information Interchange | Technical specifications, encoding rules, and standards |
| `CSS` | Cascading Style Sheets | Digital systems specifications and code documentation |
| `CSV` | Comma-Separated Values | Data export specifications, interfaces, and standards |
| `HTML` | HyperText Markup Language | Digital systems specifications and web documentation |
| `JSON` | JavaScript Object Notation | Data interchange specifications and token schemas |
| `PDF` | Portable Document Format | Document layout, export, and print standards |
| `PNG` | Portable Network Graphics | Visual asset and export specifications |
| `SVG` | Scalable Vector Graphics | Visual asset, mark, and iconography specifications |
| `URL` | Uniform Resource Locator | Digital interfaces, documentation, and standards |

**5.2.3** The following governance, quality, accessibility, and color-model acronyms SHALL be expanded on first occurrence per `C01 §5.3.3`:
* Application Programming Interface (`API`)
* Accessible Rich Internet Applications (`ARIA`)
* Cyan-Magenta-Yellow-Key (`CMYK`)
* Hexadecimal (`HEX`)
* Irvantri Standards (`IS`)
* International Organization for Standardization (`ISO`)
* Product Requirement Document (`PRD`)
* Red-Green-Blue (`RGB`)
* Service Level Agreement (`SLA`)
* User Interface (`UI`)
* User Experience (`UX`)
* Web Content Accessibility Guidelines (`WCAG`)

**5.2.4** Authors SHALL NOT invent unofficial abbreviations or shortened internal acronyms for standards, artifacts, or corporate entities.

### 5.3 Offering Names, Functional Descriptors & Retirement
**5.3.1** Every external-facing Offering name and `Tier 3` Sub-Brand SHALL be registered in the table below prior to public release in accordance with `A03 §5.1.3` and `§5.4.3`.

**5.3.2** `Tier 2` Named Offerings SHALL follow the pattern `Irvantri Standards [Descriptor]` using approved functional descriptors from the table below (`A03 §5.4.1`):

| Approved Functional Descriptors (`Tier 2`) |
| :--- |
| `Advisory` · `Design System` · `Framework` · `Library` · `Platform` · `Portal` · `Studio` · `System` · `Workspace` |

| Registered Name | Architectural Tier | Status | Effective Date | Retirement Date | Scope & Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `Irvantri Standards Design System` | `Tier 2` | `Active` | `2026-11-24` | `—` | Authoritative digital design system, token architecture, component patterns, and compiled brand guide; its short name `Standards Design` also names the library of normative standards, master assets, templates, compiled publications, and governance records |
| `Standards Pageworks` | `Tier 3` | `Active` | `2026-11-29` | `—` | Internal authoring software product for Formal Documents (`E01`, `E05`), Formal Covers (`E01`), and `16:9` Presentations (`E04 §5.2`), authorized by `REC-A03-001` under `A03 §5.1.3`–`§5.1.5` with mandatory `Irvantri Standards` primary attribution |

**5.3.3** Internal project codenames SHALL NOT appear in external deliverables, public `URL` paths, client portals, or Approved standards (`A03 §5.4.2`).

**5.3.4** Upon retiring an Offering name or Sub-Brand, the Owner SHALL update its status to `Deprecated` in Clause `5.3.2` with an `ISO` 8601 retirement date per `C04` (`A03 §5.7.2`).

**5.3.5** A `Deprecated` Offering name or Sub-Brand SHALL NOT be reassigned to an unrelated offering for at least `24` months following its recorded retirement date (`A03 §5.7.2`).

### 5.4 Fixed Controlled Status Vocabularies
**5.4.1** Registers (`Library-Index.md`), metadata headers, and system interfaces SHALL use only the exact Title Case status strings assigned to each controlled item class in the table below:

| Controlled Class | Permitted Status Strings | Authoritative Clause |
| :--- | :--- | :--- |
| **Normative Standards (`A01`–`H99`)** | `Planned`, `Draft`, `In Review`, `Approved`, `Deprecated` | `A01 §5.4.1` |
| **Master Assets (`AST-`)** | `Planned`, `Approved`, `Sync Required`, `Deprecated` | `A01 §5.4.3` |
| **Executable Templates (`TPL-`)** | `Planned`, `Approved`, `Sync Required`, `Deprecated` | `A01 §5.4.3` |
| **Compiled Publications (`PUB-`)** | `Planned`, `Approved`, `Sync Required`, `Deprecated` | `A01 §5.4.5` |
| **Governance Records (`REC-`)** | `Open`, `Approved`, `Rejected`, `Expired`, `Revoked`, `Closed` | `A01 §5.4.6` |
| **Logged Audit Findings (`REC-A04`)** | `Open`, `Waived`, `Closed` | `A04 §5.2.2` |
| **Registered Offerings & Sub-Brands (`C02`)** | `Active`, `Deprecated` | `A03 §5.7.2`, `C02 §5.3.2` |

**5.4.2** Controlled status values SHALL NOT be replaced with informal synonyms—such as Work in Progress (`WIP`), `Final`, `Active Standard`, `Pending`, or `Retired`—in registers or headers.

### 5.5 Prohibited Terms & Deprecated Variants
**5.5.1** Controlled documents, interfaces, and communications SHALL NOT use any prohibited term or variant listed in the following table:

| Prohibited Term / Variant | Required Replacement | Governing Authority |
| :--- | :--- | :--- |
| `MUST`, `WILL`, `REQUIRED` *(in normative clauses)* | `SHALL` or `SHALL NOT` | `A01 §5.3.3` |
| `STD-` or `ARC-` code prefixes | Bare standard code (`A01`) | `A02 §5.2.2` |
| `Part of Irvantri Group`, `An Irvantri Group Company`, `Powered by Irvantri Group` | `A member of Irvantri Group` | `A03 §5.3.2` |
| `blacklist` / `whitelist` | `denylist` / `allowlist` | `C01 §5.6.2` |
| `master` / `slave` *(in technical architectures)* | `primary` / `replica` | `C01 §5.6.2` |
| `WIP`, `Final`, `Pending`, `Retired` *(as controlled statuses)* | Exact status strings in Clause `5.4.1` | `C02 §5.4.1` |

**5.5.2** Adding new Offering registrations, acronym exemptions, or prohibited terms to this standard SHALL require Approver sign-off through a `MINOR` or `MAJOR` revision per `A01 §5.5`.

## 6. Conformance & Verification

A document, register, interface, offering, or corporate communication conforms to `C02` if and only if all of the following objective checks pass:

| Check ID | Verification Criterion | Method |
| :--- | :--- | :--- |
| `C02-C1` | Controlled texts use canonical glossary terms (`5.1.1`), domain-specific terms are defined locally without redefining `C02` terms (`5.1.2`), and corporate strings match `A03 §5.2.1` (`5.1.3`). | Editorial & glossary audit |
| `C02-C2` | Non-exempt acronyms are expanded on first occurrence (`5.2.1`, `5.2.3`), exempt technical initialisms preserve uppercase casing (`5.2.2`), and zero unofficial abbreviations appear (`5.2.4`). | Text & acronym lint |
| `C02-C3` | All external-facing Offering names and `Tier 3` Sub-Brands are registered prior to release (`5.3.1`), `Tier 2` names use approved descriptors (`5.3.2`), and zero internal codenames appear externally (`5.3.3`). | Registry & release audit |
| `C02-C4` | Retired Offering names carry `Deprecated` status with an `ISO` 8601 retirement date (`5.3.4`) and observe the 24-month non-reuse window (`5.3.5`). | Registry history check |
| `C02-C5` | Registers, headers, and interfaces use exact controlled status strings (`5.4.1`) with zero informal status synonyms (`5.4.2`). | Schema & register audit |
| `C02-C6` | Controlled artifacts contain zero prohibited terms or deprecated variants listed in Clause `5.5.1`, and `C02` registry additions carry Approver sign-off (`5.5.2`). | Keyword & revision audit |

Exceptions to any requirement in this standard require a formal, time-boxed waiver approved and logged in accordance with `A04`.

## 7. Linked Artifacts

None.

## 8. Revision History

| Version | Date | Type | Summary of Changes | Approver |
| :--- | :--- | :--- | :--- | :--- |
| `v2.0.0` | `2026-12-20` | Major | Issue #283: remove retired 99_Archive/ replacement path from Clause 5.5.1 prohibited-prefix table (A01 v5.0.0, A02 v6.0.0). | Hary Irfantri |
| `v1.4.0` | `2026-12-05` | Minor | Added Series G/H shared development terms (Repository Owner, Change Reviewer, Author, Automation, Risk Class, Required Check, Deployed-App Profile) | Hary Irfantri |
| `v1.3.0` | `2026-11-29` | Minor | Registered Standards Pageworks (Tier 3, Active, effective 2026-11-29) in the Offering Register (Clause 5.3.2) per REC-A03-001 and Clause 5.5.2. | Hary Irfantri |
| `v1.2.0` | `2026-11-28` | Minor | Merged the library offering into the `Irvantri Standards Design System` row of the Offering Register (`5.3.2`), recording `Standards Design` as its short name, removed the retired functional descriptor for the former library name, updated Sections 2.1, 3, and 4, and raised the `Library-Index.md` reference floor to `v2.0.0` per `REC-A04-016`. | Hary Irfantri |
| `v1.1.0` | `2026-11-24` | Minor | Registered `Irvantri Standards Design System` (`Tier 2`, `Active`) in the Offering Register (`5.3.2`) per `5.5.2` and removed obsolete pre-approval reference note. | Hary Irfantri |
| `v1.0.0` | `2026-11-22` | Major | Initial approved baseline of `C02` (Terminology & Controlled Vocabulary), establishing the shared library glossary rules, acronym expansion and exemption registry, `Tier 2`/`Tier 3` offering name register, fixed controlled status vocabularies, and prohibited terms table. | Hary Irfantri |
| `v0.1.0` | `2026-11-22` | Pre-Release | Initial draft establishing the shared library glossary rules, acronym expansion and exemption registry, `Tier 2`/`Tier 3` offering name register, fixed controlled status vocabularies, and prohibited terms table. | Hary Irfantri |
