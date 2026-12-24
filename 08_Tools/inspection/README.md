<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../../02_Assets/AST-B01-04_Parent-Lockup-White.svg" />
    <source media="(prefers-color-scheme: light)" srcset="../../02_Assets/AST-B01-03_Parent-Lockup.svg" />
    <img src="../../02_Assets/AST-B01-03_Parent-Lockup.svg" alt="Irvantri Standards — A member of Irvantri Group" width="320" />
  </picture>
</p>

[Standards Design](../../README.md) / [Tools](../README.md) / Inspection ledger tooling

# Inspection ledger tooling

## Pinning the method

For [G03 v1.3.0 §5.12](../../01_Standards/G_Processes-and-Delivery/G03_Inspection-Audit-and-Review.md), pin `register-v2.8.14` and its resolved commit. Use the [schema](ledger.schema.json), validator, renderer and locked dependencies from that checkout. Keep runs and the subject catalog in the product repository. The [Pageworks pilot](https://github.com/Irvantri-Standards/standards-pageworks/tree/de14e0b51cda67ff4bb889cd00ea51c6442da142/docs/audits/framework) supplied the original contract. The schema's pilot description and `0.2.0-pilot` format identifier remain for byte compatibility. G03 governs the method.

## Plan starter

Use these prompts in the Plan. No separate registered form is needed.

| Field | What to record |
| --- | --- |
| Run and scope | Run ID, scope revision, subject profile and revision, objective, targeted scope or comprehensive rationale |
| Inventory | Catalog and schema pins, rows included, exclusions and reasons, coverage limits |
| Execution | Methods, environment, fixtures, evidence requirements, storage and retention arrangements |
| Authority | Roles, approval reference and scope change history |

## Plan and Report facts

Include one fenced JSON block in each Markdown artifact
between the matching markers below. Replace the example values in the
[Plan facts example](../tests/fixtures/inspection/example-plan-facts.md)
with the run's actual facts. Keep the Plan's own digest outside its contents.
The Ledger references the approved Plan bytes. Validation does not grant approval.

| Artifact | Opening marker | Schema definition | Closing marker |
| --- | --- | --- | --- |
| Plan | `<!-- inspection-plan-facts:0.2.0-pilot -->` | `v2PlanFacts` | `<!-- /inspection-plan-facts -->` |
| Report | `<!-- inspection-report-facts:0.2.0-pilot -->` | `v2ReportFacts` | `<!-- /inspection-report-facts -->` |

In the Report, put the facts in section 4 of [TPL-G03-01](../../03_Templates/TPL-G03-01_Inspection-Report-Template.md). Match the finalized Ledger’s scope, assurance, gaps and findings. The renderer produces a coverage view. Keep the full ten-section Report.

## Validate and render

Use Python 3.12 and install the locked packages with `make setup`. From the repository root, pass the pinned schema, the catalog selected by the Ledger, and the Ledger.

```sh
python -m 08_Tools.inspection.validate --mode draft \
  --schema 08_Tools/inspection/ledger.schema.json --catalog path/to/catalog.json --ledger path/to/ledger.json
python -m 08_Tools.inspection.render --mode draft \
  --schema 08_Tools/inspection/ledger.schema.json --catalog path/to/catalog.json --ledger path/to/ledger.json
```

Use the environment provisioned by `make setup`, such as `.venv/bin/python` on POSIX or `.venv/Scripts/python.exe` on Windows. For `--mode freeze` or `--mode finalized`, also supply an authorized local `--root`, the `--resolver` and `--trust` files, and the independently obtained `--trust-sha256`. Plan and Report references resolve under that root.

To reproduce the Pageworks draft preview, supply the [historical Pageworks catalog](https://github.com/Irvantri-Standards/standards-pageworks/blob/3ea7d16f75232de855d2ae8b23ecfb95093f7fcd/docs/audits/framework/coverage-definitions.json) at `3ea7d16f75232de855d2ae8b23ecfb95093f7fcd`. The successor ledger contract checks that catalog's exact bytes. Runs on the original ledger contract require the historical workflow.

The validator emits JSON diagnostics to stdout. The renderer revalidates its input, emits failure diagnostics to stderr, and writes deterministic Markdown to stdout or atomically to a new path supplied with `--output`. A draft view is a preview with unresolved verification prerequisites. Exit codes are `0` for valid, `2` for invalid or contradictory input, `3` for unavailable verification, and `4` for unavailable tools or configuration.

Resolution is offline. The resolver maps typed references to files and, when provided, Git namespaces to directories of loose objects under the explicit local root. The trust digest must come from the independently approved bootstrap process. The tools check the supplied bytes and receipt bindings. Actual role authority, independent access, evidence retention, and decisions depend on the process that verified them. See the [pilot trust and resolver format](https://github.com/Irvantri-Standards/standards-pageworks/blob/de14e0b51cda67ff4bb889cd00ea51c6442da142/scripts/inspection/README.md#local-material-and-trust).

`make check` runs the ported structural, semantic, canonicalization, and rendering tests and the command-line checks for draft UI and publication examples. The canonicalization test exercises the Node available to the repository check. The local fixtures contain illustrative or synthetic inputs.

## Preparing a run

For a schema failure, read the diagnostic pointer relative to the ledger, or after
`/definitionRef` relative to the catalog. For example, `/rows/0/definition/method`
identifies the first row's method. Unexpected keys are reported at their containing
object. Inspect the input locally to see the value.

Before freezing the Plan, list each distinct `rows[].definition.method` in
`policy.methods`. Matching is verbatim, including case, punctuation and whitespace.
For example, use `["PDF box measurement"]` for a row with method
`PDF box measurement`. A draft preview can succeed before this list is complete.
Freeze and finalized validation check every row.

### Windows checkouts and packed Git objects

Use a trusted local repository with the required objects already available and
Git 2.45 or newer with `--no-lazy-fetch`. From this repository's root, replace
COMMIT with the full lowercase commit ID and supply repository-relative paths
using forward slashes. Choose a fresh output directory under the authorized root.

```sh
python -m 08_Tools.inspection.prepare_git ../subject COMMIT bundle docs/schema.json docs/catalog.json
```

The helper reads committed bytes through Git's binary batch interface, including
packed objects. It avoids CRLF conversion by bypassing the working tree.
Use `bundle/blob-0` as the schema and `bundle/blob-1` as the catalog in this
example. The numbers follow argument order. Map resolver entries to those files
and the raw commit payload at `bundle/commit`. Set the repository namespace in
`gitObjects` to `bundle/objects` relative to the root. Reuse this directory for
the same commit and selected blobs. It contains the commit, trees for inventory
checks and only the requested regular-file blobs. Keep the bundle private.
If preparation fails, check object availability, size limits and path spelling.
Keep the original digests and verify the exported bytes against their pins.

## Reporting an accepted gap

Apply G03 §5.11.4 to findings. With zero findings or all findings closed,
the recommendation is `Proceed`. An `Insufficient` assurance assessment still
describes the coverage gap. When both occur, cite the Repository Owner's
recorded acceptance of the gap in the Report, identifying the affected rows,
missing evidence and decision reference. For example, “Row UI-07 lacks a device
measurement. The Repository Owner accepted that gap in decision EXAMPLE-1.”
Obtain the decision before issuing such a report. The reviewer verifies the
citation against the decision. A successful validation alone cannot establish
Owner acceptance. Apply blocking and conditional findings as usual.
