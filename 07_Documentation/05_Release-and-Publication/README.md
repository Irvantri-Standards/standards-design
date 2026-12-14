<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../../02_Assets/AST-B01-04_Parent-Lockup-White.svg" />
    <source media="(prefers-color-scheme: light)" srcset="../../02_Assets/AST-B01-03_Parent-Lockup.svg" />
    <img src="../../02_Assets/AST-B01-03_Parent-Lockup.svg" alt="Irvantri Standards — A member of Irvantri Group" width="320" />
  </picture>
</p>

[Standards Design](../../README.md) / [Documentation](../README.md) / Release and Publication

# Release and Publication

Controlled releases follow `A01 §5.5`–`§5.9` and `A04 §5.1.5`–`§5.1.7` using the tooling in [08_Tools](../../08_Tools/README.md).

1. Preview and apply version increments with `08_Tools/bump.py`, refresh affected `PUB-` manifests, and run `make build` / `make check`.
2. Scaffold and register the `REC-A04` Pre-Release Gate with `08_Tools/new_rec.py --register` (see [Release preparation](../../08_Tools/release-prep/README.md)).
3. Open a pull request, verify [CI evidence](../../08_Tools/ci-evidence/README.md), and run `--cite-ci` on the passing `library-checks` run URL.
4. After an authorized squash-merge to `main`, verify the automatic [Google Drive publication](../../08_Tools/drive-publication/README.md) receipt (`drive-mirror.yml`) and confirm zero drift.
