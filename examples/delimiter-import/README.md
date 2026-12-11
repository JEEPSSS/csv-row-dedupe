# CSV delimiter import demo and Snipe-IT pilot

From the repository root, run `python3 examples/delimiter-import/check.py`
with Python 3.10 or newer. The check uses the standard library and the audit
CLI from this checkout. Both CSVs are synthetic.

The demo import requires three named columns. For the comma export, choosing
semicolon leaves one header field and the import rejects it. The audit selects
comma, and the import maps two records and preserves the comma inside
`"Desk, blue"`. The check prints the audit JSON and exits nonzero if any expected
result changes.

## Pilot proposal for Snipe-IT maintainers

[Snipe-IT issue #15542](https://github.com/grokability/snipe-it/issues/15542)
reports that comma-only import can split decimal commas in semicolon exports.
This pilot proposes one importer regression using `assets-semicolon.csv`, with
`assets-comma.csv` as the existing-format control.

- Parse the semicolon fixture with the importer configured for semicolon. At the
  CSV-to-field-mapping boundary, assert three columns, two rows, and raw purchase
  costs of `1.000,99` and `299,00`.
- Run the comma control through the same boundary with comma selected. Assert
  two rows and a single name field containing `Desk, blue`.
- Keep currency normalization and auto-detection outside this test. The Python
  audit can run once locally as a diagnostic. Copying the fixtures into the
  project's native regression suite requires no Python runtime dependency.

In the semicolon fixture, the audit reports a one-field header and two
inconsistent records under comma, with the first mismatch ending on line 2.
Semicolon produces three columns and consistent widths. The local check models
CSV field mapping with Python. Adoption evidence would come from the Snipe-IT
importer test, its merged change, and the corresponding successful CI run.
