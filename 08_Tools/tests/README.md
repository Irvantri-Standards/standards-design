<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../../02_Assets/AST-B01-04_Parent-Lockup-White.svg" />
    <source media="(prefers-color-scheme: light)" srcset="../../02_Assets/AST-B01-03_Parent-Lockup.svg" />
    <img src="../../02_Assets/AST-B01-03_Parent-Lockup.svg" alt="Irvantri Standards — A member of Irvantri Group" width="320" />
  </picture>
</p>

[Standards Design](../../README.md) / [Tools](../README.md) / Tooling test suite

# Tooling test suite

This directory holds the unit and regression tests for `08_Tools/` (`H01 §5.4`), executed by `make test` and the [library checks workflow](../../.github/workflows/library-checks.yml).

## Run locally

From the repository root after `make setup`, in a POSIX shell. On Windows, use `.venv/Scripts/python.exe` in place of `.venv/bin/python`:

```sh
.venv/bin/python -m unittest discover -s 08_Tools/tests -v
node 08_Tools/tests/test_pdf_finish.mjs
```

- **Python (`unittest`):** Covers library checks (`library_checks.py`), PDF preflight, release and build scripts, CI evidence manifests, platform registry/assessment, and agent/doc path guards (`test_docs_paths.py`, `test_agent_shims.py`).
- **Node.js (`test_pdf_finish.mjs`):** Verifies [Browser PDF finisher](../pdf-finish/README.md) and PDF outline/xref handling against sample fixtures in [fixtures](../fixtures/).
