# CSV Row Dedupe

Remove duplicate records from a UTF-8, comma-separated CSV. The first row is a
header with unique column names. By default, two records match when every field
is identical. Use a column or a combination of columns to define your own key.
The tool keeps the first record for each key and preserves the original row order.

## Install

With Python 3.10 or newer, run this command from the repository directory,
preferably in a virtual environment.

```sh
python -m pip install .
```

To install directly from GitHub, run
`python -m pip install git+https://github.com/JEEPSSS/csv-row-dedupe.git`.

## Usage

```sh
csv-row-dedupe contacts.csv > unique.csv
csv-row-dedupe contacts.csv --key email > unique-by-email.csv
csv-row-dedupe contacts.csv --key first_name --key last_name > unique-by-name.csv
```

Use `-` or omit the path to read from standard input. For example, given this CSV
and the option `--key email`, the output keeps the first two data rows.

```csv
name,email
Riley,riley@example.com
Jo,jo@example.com
Riley B,riley@example.com
```

Column names and values are compared exactly, including capitalization and
spaces. The program validates the records before writing output and exits with
status 2 for errors such as a missing key column or inconsistent row width.

## Audit CSV delimiters

Run `csv-dialect-audit` before importing a file whose separator is unclear. It
parses the full input with each candidate and reports the header width, number of
width mismatches, and the physical line where the first mismatched record ends.
Parse errors also include a line number. The JSON report contains no cell values.

```sh
csv-dialect-audit export.csv
csv-dialect-audit --candidate ',' --candidate tab export.csv
printf '%s\n' 'id;score' '1;10' '2;20' | csv-dialect-audit
```

The default candidates are comma, semicolon, tab, pipe, colon, and space. The
tool assumes a header row and standard double-quote escaping. A candidate
qualifies when it produces a multi-column header and at least one data record,
with consistent record widths and no parse errors. When multiple candidates
qualify, inspect their header widths and choose the format you expect.

Exit status 0 means one candidate qualified, 1 means several or zero qualified,
and 2 means the input could not be read or the arguments were invalid.

## Reproduce a delimiter failure

Run `python3 examples/delimiter-import/check.py` to see a synthetic import fail
with semicolon, read the audit result, and import successfully with comma.
The [demo and maintainer pilot](examples/delimiter-import/README.md) includes a
semicolon export with decimal commas.

## License

[MIT](LICENSE)
