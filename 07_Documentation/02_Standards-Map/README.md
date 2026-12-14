<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../../02_Assets/AST-B01-04_Parent-Lockup-White.svg" />
    <source media="(prefers-color-scheme: light)" srcset="../../02_Assets/AST-B01-03_Parent-Lockup.svg" />
    <img src="../../02_Assets/AST-B01-03_Parent-Lockup.svg" alt="Irvantri Standards — A member of Irvantri Group" width="320" />
  </picture>
</p>

[Standards Design](../../README.md) / [Documentation](../README.md) / Standards Map

# Standards Map

The [Library Index](../../Library-Index.md) registers all active normative standards across seven active series (`A`–`E`, `G`–`H`; Series `F` is reserved) plus five compiled publications (`PUB-01`–`PUB-05`). Start by checking an item's code, current version, and status in the Library Index before editing.

## 1. Choose the right source file

| Layer | Role | Examples |
| --- | --- | --- |
| [01_Standards](../../01_Standards/) | Binding normative rules and vocabulary | `A01`–`A04` governance, `B`–`E` visual/verbal/digital/print, `G`–`H` delivery & integrity; use [C02](../../01_Standards/C_Information-and-Verbal/C02_Terminology-and-Vocabulary.md) to settle terms |
| [02_Assets](../../02_Assets/) & [03_Templates](../../03_Templates/) | Executable design files and templates | Marks, master tokens (`AST-D01-01`), component kit (`AST-D03-01`), letterheads, and workflow forms (`TPL-`) |
| [04_Publications](../../04_Publications/) | Informative compiled guides | `PUB-01`–`PUB-05` synthesized from active standards |
| [05_Records](../../05_Records/) | Permanent governance evidence | Decision records, consistency reviews, waivers, and Pre-Release Gates (`REC-`) |
| [06_Dependencies](../../06_Dependencies/Dependencies-Manifest.md) | Third-party binary dependencies | Checksummed fonts, ICC color profiles, and licences |
| [07_Documentation](../README.md) & [08_Tools](../../08_Tools/README.md) | Contributor docs and verification tooling | Chapter guides, `99_Plans/`, linters, builders, checkers, and Drive mirror scripts |
| GitHub-only root files | Platform and agent entrypoints | [README.md](../../README.md), [CONTRIBUTING.md](../../CONTRIBUTING.md), [AGENTS.md](../../AGENTS.md), [Makefile](../../Makefile), and [.github/workflows](../../.github/workflows/) |

## 2. Authority and precedence (`A01 §5.1.4`)

When two sources disagree, follow the higher authority ([A01 Document Control](../../01_Standards/A_Governance/A01_Document-Control.md) §5.1.4):

1. Statutory, regulatory, and contractual obligations
2. Series A governance and traceability ([A01](../../01_Standards/A_Governance/A01_Document-Control.md), [A02](../../01_Standards/A_Governance/A02_Taxonomy-and-Naming.md), [A03](../../01_Standards/A_Governance/A03_Entity-and-Brand-Architecture.md), [A04](../../01_Standards/A_Governance/A04_Compliance-and-Exceptions.md))
3. Active normative standards (`B01`–`H02`)
4. Master assets (`AST-`) and executable templates (`TPL-`)
5. Compiled publications (`PUB-`), which are informative only
6. Project and product specifications

For example, if a guide quotes an outdated color, verify the approved value in [B02 Color System](../../01_Standards/B_Visual-Foundations/B02_Color-System.md) before updating the guide.

## 3. Revise a standard (`A01 §§5.5–5.8`)

Classify the impact on existing compliant work before choosing a version increment:

- **Errata (`PATCH`) — Editorial only:** Fix spelling, links, or formatting without changing normative meaning.
- **Minor (`MINOR`) — Compatible addition:** Expand guidance while keeping all previously compliant outputs valid.
- **Major (`MAJOR`) — Breaking change:** Change or remove a mandatory clause, renumber clauses, or invalidate an existing template.

Preview the version bump, affected registers, and dependent publications before writing any files:

```sh
python3 08_Tools/bump.py C02 errata --note "Correct spelling in a definition" --dry-run
```

Confirm the issue covers every affected file before applying the bump. Keep active filenames stable, match headers, review dates, Revision History rows, and Library Index entries, and for any `MAJOR` revision re-verify every item marked `Sync Required` before marking it synchronized.
