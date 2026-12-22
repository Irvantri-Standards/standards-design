<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="02_Assets/AST-B01-04_Parent-Lockup-White.svg" />
    <source media="(prefers-color-scheme: light)" srcset="02_Assets/AST-B01-03_Parent-Lockup.svg" />
    <img src="02_Assets/AST-B01-03_Parent-Lockup.svg" alt="Irvantri Standards — A member of Irvantri Group" width="320" />
  </picture>
</p>

# Standards Design

Use **Irvantri Standards** to write a document, design an interface or check which rules apply to your work. The [Library Index](Library-Index.md) lists each controlled item, its current version and its review date.

[![Library checks](https://github.com/Irvantri-Standards/standards-design/actions/workflows/library-checks.yml/badge.svg)](https://github.com/Irvantri-Standards/standards-design/actions/workflows/library-checks.yml)

<!-- BEGIN:README-STATUS -->
> **Status:** In Review · **Register:** `v2.8.2` · **Last updated:** 2026-12-22
<!-- END:README-STATUS -->

## Start here

| I want to… | Start with |
| --- | --- |
| Write a document or build a deck | [Pageworks quick start](04_Publications/PUB-04_Standards-Pageworks-Quick-Start.md) · [Standards Pageworks](https://github.com/Irvantri-Standards/standards-pageworks) · [Letterheads](03_Templates/) |
| Design an interface | [Brand and design guide](04_Publications/PUB-01_Brand-and-Design-System-Guide.html) · [Component gallery](02_Assets/AST-D03-02_Component-Gallery.html) |
| Implement a design | [Token JSON](02_Assets/AST-D01-01_Design-Tokens.json) · [Token CSS](02_Assets/AST-D01-02_Design-Tokens.css) · [Component kit](02_Assets/AST-D03-01_Component-Kit.css) |
| Set up an AI assistant | [Design context](04_Publications/PUB-03_AI-Design-System-Context.md) · [Adoption guide](04_Publications/PUB-05_AI-Assisted-Development-Adoption-Guide.md) |
| Learn about Irvantri | [Company overview](04_Publications/PUB-02_Company-Overview.md) |
| Propose a change | [Contributing](#contributing) |

## What's in the library

Choose a series to read its standards. Series F is reserved for systems and engineering.

| Series | Active codes |
| --- | --- |
| [A · Governance and traceability](01_Standards/A_Governance/) | `A01`–`A04` |
| [B · Visual foundations](01_Standards/B_Visual-Foundations/) | `B01`–`B05` |
| [C · Information and verbal standards](01_Standards/C_Information-and-Verbal/) | `C01`–`C04` |
| [D · Digital systems](01_Standards/D_Digital-Systems/) | `D01`–`D05` |
| [E · Documents and print](01_Standards/E_Documents-and-Print/) | `E01`–`E05` |
| [G · Processes and delivery](01_Standards/G_Processes-and-Delivery/) | `G01`–`G03` |
| [H · Quality, security and information integrity](01_Standards/H_Quality-Security-and-Integrity/) | `H01`–`H02` |

<details>
<summary>Library inventory and current counts</summary>

<!-- BEGIN:README-COUNTS -->
| Resource | Count | Purpose |
| --- | ---: | --- |
| Normative standards | 25 | Binding rules across active Series A–H (`A02`–`H02`); `A01` `In Review`, `G01` `In Review`, `H01` `In Review` |
| Master assets | 28 | Canonical marks, favicons/app icons, design tokens (`JSON` + `CSS`), component kit, and gallery |
| Executable templates | 19 active | Official print and digital letterheads (`TPL-E04-01`/`03`) and Series G/H workflow, inspection, and CI templates (`TPL-G01`–`TPL-H01`); interactive documents, covers, and decks authored in **Standards Pageworks** |
| Compiled publications | 5 | Human-facing and AI-facing reference documents (`PUB-01`–`PUB-05`) |
| Governance records | 87 | Reviews, audits, inspections, and measured Pre-Release Gates (`REC-A03-001`, `REC-A04-001`–`089`, `REC-G03-001`) |
<!-- END:README-COUNTS -->

</details>

## How changes are published

**GitHub `main` is the authoritative copy.** Contributors open a pull request for review and run `library-checks` before merging. A change to the Library Index version creates a `register-vX.Y.Z` release tag.

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset=".github/assets/readme/github-drive-governance-flow-dark.svg" />
  <img src=".github/assets/readme/github-drive-governance-flow.svg" width="398" alt="Publishing flow from feature branch through review and CI to main, followed by automatic register release tagging and immutable Git history." />
</picture>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset=".github/assets/readme/repository-structure-dark.svg" />
  <img src=".github/assets/readme/repository-structure.svg" width="398" alt="Repository tree separating the controlled library (Library Index and folders 01–08) from repository and agent scaffolding such as README.md, CONTRIBUTING.md, AGENTS.md, workflows and agent skills." />
</picture>
</p>

**Git history and release tags are the sole historical record.** Merges to protected `main` update the authoritative library directly, and every `Library-Index.md` version change triggers an annotated `register-vX.Y.Z` tag ([A01 §5.7.2, §5.9](01_Standards/A_Governance/A01_Document-Control.md)).

## Repository layout

- **Controlled library** — [Library Index](Library-Index.md), [standards](01_Standards/), [assets](02_Assets/), [templates](03_Templates/), [publications](04_Publications/), [records](05_Records/), [dependencies](06_Dependencies/Dependencies-Manifest.md), [documentation](07_Documentation/README.md) and [tools](08_Tools/README.md).
- **Repository & agent scaffolding** — this README, [contributing guide](CONTRIBUTING.md), [repository rules](AGENTS.md), agent shims/scaffolding, [Makefile](Makefile), package manifests and [workflows](.github/workflows/).

## Contributing

Start with [Contributing to Standards Design](CONTRIBUTING.md) for setup, your first change and the PR checklist, or browse the [Documentation hub](07_Documentation/README.md) for worked examples, risk decisions, standard revisions and release steps.

## Authority & precedence

If two requirements conflict, follow the higher item in this list ([A01 §5.1.4](01_Standards/A_Governance/A01_Document-Control.md)).

1. Statutory, regulatory and contractual obligations
2. Series A governance and traceability (`A01`–`A04`)
3. Active normative standards (`B01`–`H02`)
4. Master assets (`AST-`) and executable templates (`TPL-`)
5. Compiled publications (`PUB-`), which are informative only
6. Project and product specifications

---

**Irvantri Standards** (`Irvantri Standards Pte. Ltd.`) — *A member of Irvantri Group*  
Maintained by the Irvantri Standards Owner and Approver. See [Git history](https://github.com/Irvantri-Standards/standards-design/commits/main/) for changes.
