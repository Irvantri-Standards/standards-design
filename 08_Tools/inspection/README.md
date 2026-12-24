<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../../02_Assets/AST-B01-04_Parent-Lockup-White.svg" />
    <source media="(prefers-color-scheme: light)" srcset="../../02_Assets/AST-B01-03_Parent-Lockup.svg" />
    <img src="../../02_Assets/AST-B01-03_Parent-Lockup.svg" alt="Irvantri Standards — A member of Irvantri Group" width="320" />
  </picture>
</p>

[Standards Design](../../README.md) / [Tools](../README.md) / Inspection ledger tooling

# Inspection ledger tooling

This port uses the `0.2.0-pilot` contract. Its source is the [Pageworks validator and renderer](https://github.com/Irvantri-Standards/standards-pageworks/tree/de14e0b51cda67ff4bb889cd00ea51c6442da142/scripts/inspection) at `de14e0b51cda67ff4bb889cd00ea51c6442da142`. The [pilot schema and contract](https://github.com/Irvantri-Standards/standards-pageworks/tree/de14e0b51cda67ff4bb889cd00ea51c6442da142/docs/audits/framework) describe the inputs. The copy of the schema under `08_Tools/tests/fixtures/inspection/` is a test fixture. Standards Design [#361](https://github.com/Irvantri-Standards/standards-design/issues/361) tracks the release of the optional G03 method.

Use Python 3.12 and install the locked packages with `make setup`. From the repository root, pass the exact pilot schema, the catalog selected by the Ledger, and the Ledger.

```sh
python -m 08_Tools.inspection.validate --mode draft \
  --schema path/to/ledger.schema.json --catalog path/to/catalog.json --ledger path/to/ledger.json
python -m 08_Tools.inspection.render --mode draft \
  --schema path/to/ledger.schema.json --catalog path/to/catalog.json --ledger path/to/ledger.json
```

Use the environment provisioned by `make setup`, such as `.venv/bin/python` on POSIX or `.venv/Scripts/python.exe` on Windows. For `--mode freeze` or `--mode finalized`, also supply an authorized local `--root`, the `--resolver` and `--trust` files, and the independently obtained `--trust-sha256`. Plan and Report references resolve under that root.

To reproduce the Pageworks draft preview, supply the [historical Pageworks catalog](https://github.com/Irvantri-Standards/standards-pageworks/blob/3ea7d16f75232de855d2ae8b23ecfb95093f7fcd/docs/audits/framework/coverage-definitions.json) at `3ea7d16f75232de855d2ae8b23ecfb95093f7fcd`. The successor ledger contract checks that catalog's exact bytes. Runs on the original ledger contract require the historical workflow.

The validator emits JSON diagnostics to stdout. The renderer revalidates its input, emits failure diagnostics to stderr, and writes deterministic Markdown to stdout or atomically to a new path supplied with `--output`. A draft view is a preview with unresolved verification prerequisites. Exit codes are `0` for valid, `2` for invalid or contradictory input, `3` for unavailable verification, and `4` for unavailable tools or configuration.

Resolution is offline. The resolver maps typed references to files and, when provided, Git namespaces to directories of loose objects under the explicit local root. The trust digest must come from the independently approved bootstrap process. The tools check the supplied bytes and receipt bindings. Actual role authority, independent access, evidence retention, and decisions depend on the process that verified them. See the [pilot trust and resolver format](https://github.com/Irvantri-Standards/standards-pageworks/blob/de14e0b51cda67ff4bb889cd00ea51c6442da142/scripts/inspection/README.md#local-material-and-trust).

`make check` runs the ported structural, semantic, canonicalization, and rendering tests and the command-line checks for draft UI and publication examples. The canonicalization test exercises the Node available to the repository check. The local fixtures contain illustrative or synthetic inputs.
