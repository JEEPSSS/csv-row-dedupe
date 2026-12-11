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

## License

[MIT](LICENSE)
