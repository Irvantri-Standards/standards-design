<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="02_Assets/AST-B01-04_Parent-Lockup-White.svg" />
    <source media="(prefers-color-scheme: light)" srcset="02_Assets/AST-B01-03_Parent-Lockup.svg" />
    <img src="02_Assets/AST-B01-03_Parent-Lockup.svg" alt="Irvantri Standards — A member of Irvantri Group" width="320" />
  </picture>
</p>

# Standards Design

The standards library and design system of **Irvantri Standards** (`Irvantri Standards Pte. Ltd.`). It holds the binding standards, brand marks, design tokens, templates and governance records used for every Irvantri document and digital product. Everything is authored and checked here on GitHub, and `main` is the authoritative copy.

[![Library checks](https://github.com/Irvantri-Standards/standards-design/actions/workflows/library-checks.yml/badge.svg)](https://github.com/Irvantri-Standards/standards-design/actions/workflows/library-checks.yml)

<!-- BEGIN:README-STATUS -->
> **Status:** Approved · **Register:** `v2.5.34` · **Last updated:** 2026-12-13
<!-- END:README-STATUS -->

## Start here

| I want to… | Go to |
| :--- | :--- |
| **Find a standard, asset or template** | [Library Index](Library-Index.md): every controlled item with its version, status, owner and review date |
| **Write a formal document, cover or `16:9` deck** | [Standards Pageworks](https://github.com/Irvantri-Standards/standards-pageworks) · [Quick-Start Guide (`PUB-04`)](04_Publications/PUB-04_Standards-Pageworks-Quick-Start.md) · [Letterheads](03_Templates/) |
| **Build a web interface or product** | [Brand & Design System Guide (`PUB-01`)](04_Publications/PUB-01_Brand-and-Design-System-Guide.html) · Tokens [`JSON`](02_Assets/AST-D01-01_Design-Tokens.json) / [`CSS`](02_Assets/AST-D01-02_Design-Tokens.css) · [Component Kit](02_Assets/AST-D03-01_Component-Kit.css) and [Gallery](02_Assets/AST-D03-02_Component-Gallery.html) |
| **Set up an AI coding assistant** | [AI Design System Context (`PUB-03`)](04_Publications/PUB-03_AI-Design-System-Context.md) · [AI-Assisted Development Adoption Guide (`PUB-05`)](04_Publications/PUB-05_AI-Assisted-Development-Adoption-Guide.md) |
| **Read about the company** | [Company Overview (`PUB-02`)](04_Publications/PUB-02_Company-Overview.md) |
| **Change something in the library** | [Contributing](#contributing) |

## What's in the library

<!-- BEGIN:README-COUNTS -->
| Resource | Count | Purpose |
| --- | ---: | --- |
| Normative standards | 28 | Binding rules across active Series A–H (`A01`–`H02`) |
| Master assets | 28 | Canonical marks, favicons/app icons, design tokens (`JSON` + `CSS`), component kit, and gallery |
| Executable templates | 19 active | Official print and digital letterheads (`TPL-E04-01`/`03`) and Series G/H workflow, inspection, and CI templates (`TPL-G01`–`TPL-H01`); interactive documents, covers, and decks authored in **Standards Pageworks** |
| Compiled publications | 5 | Human-facing and AI-facing reference documents (`PUB-01`–`PUB-05`) |
| Governance records | 75 | Reviews, audits, inspections, and measured Pre-Release Gates (`REC-A03-001`, `REC-A04-001`–`077`, `REC-G03-001`) |
<!-- END:README-COUNTS -->

The standards are grouped into lettered series. Series **F** is reserved; all others are active and binding.

| Series | Domain | Scope | Active codes |
| :---: | :--- | :--- | :---: |
| [**A**](01_Standards/A_Governance/) | **Governance & Traceability** | Document control, taxonomy & naming, entity architecture, compliance & exceptions | `A01`–`A04` |
| [**B**](01_Standards/B_Visual-Foundations/) | **Visual Foundations** | Marks & lockups, color system, typography, grids & graphic devices, iconography | `B01`–`B05` |
| [**C**](01_Standards/C_Information-and-Verbal/) | **Information & Verbal** | Voice & plain language, terminology, technical & UX writing, data, dates & citations | `C01`–`C04` |
| [**D**](01_Standards/D_Digital-Systems/) | **Digital Systems** | Design tokens, responsive shells, interface components, accessibility, generated exports | `D01`–`D05` |
| [**E**](01_Standards/E_Documents-and-Print/) | **Documents & Print** | Formal layout, versioning & draft marking, print specs, correspondence, body elements | `E01`–`E05` |
| **F** | **Systems & Engineering** | Reserved for future activation | *Reserved* |
| **G** | **Processes & Delivery** | Development workflow, agent-assisted delivery, quality inspections | `G01`–`G03` |
| **H** | **Quality, Security & Information Integrity** | Quality gates, security, information integrity | `H01`–`H02` |

## How changes are published

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset=".github/assets/readme/github-drive-governance-flow-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset=".github/assets/readme/github-drive-governance-flow.svg" />
    <img src=".github/assets/readme/github-drive-governance-flow.svg" alt="Flow in order: feature branch, pull request with Owner review, library-checks CI, squash-merge to main, drive-mirror.yml, Google Drive folder Standards Design. A merge that changes the Library Index version also creates a register-vX.Y.Z release tag. Before a major or minor revision or a removal replaces a file on Drive, the outgoing copy is kept in 99_Archive, which exists only on Drive." width="660" />
  </picture>
</p>

- **GitHub `main` is the record.** Every change goes through a pull request and the `library-checks` workflow before it is merged ([`A01 §5.9`](01_Standards/A_Governance/A01_Document-Control.md)).
- **Google Drive is a one-way mirror.** Each merge publishes automatically to the Drive folder **Standards Design**, updating files in place. Before a major or minor revision (or a removal) replaces a file, the outgoing copy is kept in `99_Archive/` on Drive. Where Drive and `main` differ, `main` wins.

## Repository layout

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset=".github/assets/readme/repository-structure-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset=".github/assets/readme/repository-structure.svg" />
    <img src=".github/assets/readme/repository-structure.svg" alt="Two groups. Published to Google Drive: Library-Index.md, 01_Standards, 02_Assets, 03_Templates, 04_Publications, 05_Records and 06_Dependencies. GitHub only: tools, .github, .agents and .claude, Makefile, AGENTS.md, CLAUDE.md and GEMINI.md, package.json and pyproject.toml." width="720" />
  </picture>
</p>

- **Published to Drive:** the Library Index and folders `01_Standards/` to `06_Dependencies/`. Third-party fonts and profiles in `06_Dependencies/` are listed in the [Dependencies Manifest](06_Dependencies/Dependencies-Manifest.md).
- **GitHub only:** the tooling, CI and contributor rules. These never leave this repository.

## Contributing

Read the [contributor rules in `AGENTS.md`](AGENTS.md) before you start: one issue, one branch, one pull request.
Run `make check` before opening a pull request; [`tools/README.md`](tools/README.md) explains every tool and check.
Report in the [Agent Response form (`TPL-G01-08`)](03_Templates/TPL-G01-08_Agent-Response.md).
Never edit generated files by hand: the token CSS and the status and count blocks above are built from source.

## Authority & precedence

Where two items conflict, the higher one wins ([`A01 §5.1.4`](01_Standards/A_Governance/A01_Document-Control.md)):

1. Statutory, regulatory and contractual obligations
2. Series A governance and traceability (`A01`–`A04`)
3. Active normative standards (`B01`–`H02`)
4. Master assets (`AST-`) and executable templates (`TPL-`)
5. Compiled publications (`PUB-`), which are informative only
6. Project and product specifications

---

**Irvantri Standards** (`Irvantri Standards Pte. Ltd.`) — *A member of Irvantri Group*  
Maintained by the Irvantri Standards Owner and Approver. Changes are recorded in the [Library Index](Library-Index.md) and Git history.
