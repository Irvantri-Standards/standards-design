<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../../02_Assets/AST-B01-04_Parent-Lockup-White.svg" />
    <source media="(prefers-color-scheme: light)" srcset="../../02_Assets/AST-B01-03_Parent-Lockup.svg" />
    <img src="../../02_Assets/AST-B01-03_Parent-Lockup.svg" alt="Irvantri Standards — A member of Irvantri Group" width="320" />
  </picture>
</p>

[Standards Design](../../README.md) / [Tools](../README.md) / Release record preparation (patch only)

# Release record preparation (patch only)

Use the [release preparation workflow](../../.github/workflows/release-prep.yml) to generate a proposed gate record when you cannot run the release toolchain locally. The output is a patch for review. The workflow cannot approve a release, commit, push, open a PR, merge or tag.

**Before you start** — identify the reviewed commit and the issue that covers the release. The register is an [R2 path](../../.github/CODEOWNERS). Follow [the release checklist](../../AGENTS.md) for approval and evidence.

## Prepare the proposal

From `main`, an authorized operator supplies the full 40-character SHA, record title, one-line index summary, related standard codes and UTC date. The read-only job loads the [driver](../release_prep.py) from `main` and measures the named commit separately.

A passing report must identify that exact commit. Only then does the driver run `new_rec.py --register` and `bump.py INDEX errata`. A rejected measurement cannot support a record. When successful, the workflow requests 90 days of retention for three files.

| Artifact file | What to check |
| --- | --- |
| `release-manifest.json` | Verify `base_sha`, measurement commit, report and patch digests, `proposed` verdict and `record_complete: false`. |
| `check-report/check-report.json` | Compare the measured findings to the proposed record. |
| `release.patch` | Expect one record and only allowed changes to the index and README. |

## Check and apply the patch

Extract the artifact outside the checkout. From the repository root, set `OUT` to its directory and compare the branch's HEAD with the manifest and the reviewed SHA. Stop if they differ or the working tree is dirty.

```sh
git status --short
git rev-parse HEAD
python3 08_Tools/release_prep.py check-patch --manifest "${OUT:?}/release-manifest.json" --patch "$OUT/release.patch"
git apply --check "$OUT/release.patch"
```

The validator checks the patch digest, proposal metadata, file list and path restrictions. It rejects renames, deletions, mode changes and new symlinks. Review the actual diff before applying it. A matching digest alone cannot establish the origin of a download.

On the matching branch, use `git apply "$OUT/release.patch"`. Finish Sections 1, 2 and 4 and the decision. Check the new record as well as tracked changes. Run `make check`, open the PR and use the CI bot’s citation command after a passing run.

## Check the citation

Set `REC` to the record’s repository-relative path. Run this after committing the citation and after subsequent commits.

```sh
python3 08_Tools/release_prep.py verify-citation --rec "${REC:?}"
```

| Status | Meaning | Action |
| :--- | :--- | :--- |
| `uncited` | No CI citation yet | Cite after checks pass |
| `current` | Record cites `HEAD` | None |
| `citation-only` | Only the record's own citation line changed since the cited commit | Confirm the new head passes CI |
| `stale` | Anything else changed after the cited commit | Run checks on the head and update the citation |
| `unrelated` / `unknown-commit` | Cited commit is not an ancestor of, or not in, this checkout | Re-measure and re-cite |

For artifact expiry and SHA selection, see [CI evidence](../ci-evidence/README.md). After an authorized merge, confirm the [tag workflow](../../.github/workflows/tag-release.yml) created the matching `register-vX.Y.Z` tag.

Implementation history · [Issue #126](https://github.com/Irvantri-Standards/standards-design/issues/126) · [Regression tests](../tests/test_release_prep.py)
