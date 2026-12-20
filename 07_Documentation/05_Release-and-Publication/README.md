<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../../02_Assets/AST-B01-04_Parent-Lockup-White.svg" />
    <source media="(prefers-color-scheme: light)" srcset="../../02_Assets/AST-B01-03_Parent-Lockup.svg" />
    <img src="../../02_Assets/AST-B01-03_Parent-Lockup.svg" alt="Irvantri Standards — A member of Irvantri Group" width="320" />
  </picture>
</p>

[Standards Design](../../README.md) / [Documentation](../README.md) / Release and Publication

# Release and Publication

Controlled releases follow [A01 §§5.5–5.9](../../01_Standards/A_Governance/A01_Document-Control.md) and [A04 §§5.1.5–5.1.7](../../01_Standards/A_Governance/A04_Compliance-and-Exceptions.md) using the tooling in [08_Tools](../../08_Tools/README.md). Separate the risk class of an edit from the decision to release a controlled item: a non-normative fix outside controlled releases (for example, a root README link fix) does not itself release a standard or publication.

## 1. Prepare a controlled release

1. Confirm affected items, version impact (`errata` / `minor` / `major`), and approval scope. Preview and apply increments with `08_Tools/bump.py`, refresh dependent pins and `PUB-` manifests, and run `make build`.
2. Run `make check` on the release candidate. Inspect `check-report/check-report.md` and collect manual verification evidence for criteria automated checks cannot evaluate.
3. Scaffold and register the `REC-A04` Pre-Release Gate with `08_Tools/new_rec.py --title "..." --standards ... --report check-report/check-report.json --register` (see [Release preparation](../../08_Tools/release-prep/README.md)). Complete Sections 1, 2, and 4—a generated scaffold alone is insufficient evidence.
4. Re-run `make check`, open the pull request, verify [CI evidence](../../08_Tools/ci-evidence/README.md), run `08_Tools/new_rec.py --cite-ci` with the passing `library-checks` run URL and commit SHA, and confirm final CI checks pass on the latest PR head.

An unresolved check failure requires a recorded finding or applicable waiver (`A04 §5.4`).

## 2. Verify post-merge release tag

Start from the merge commit SHA on `main` after an authorized squash merge:

- **Register tag:** When `Library-Index.md` changes version, `.github/workflows/tag-release.yml` creates the corresponding annotated `register-vX.Y.Z` tag if absent (`A01 §5.7.2`).
- **Historical record:** Git commit history and annotated `register-vX.Y.Z` tags on `main` serve as the sole canonical historical archive (`A01 §5.7.2`, `§5.9.3`; the legacy Google Drive mirror and `99_Archive/` Cold Archive are retired).

## 3. Review file maintainability

See [File maintainability](File-Maintainability.md) for the advisory size check and starting inventory.
