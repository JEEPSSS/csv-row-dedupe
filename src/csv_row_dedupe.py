import argparse
import csv
import sys
from pathlib import Path
from typing import TextIO


def deduplicate(source: TextIO, columns: list[str]) -> list[list[str]]:
    reader = csv.reader(source, strict=True)
    header = next(reader, None)
    if not header or any(not column for column in header):
        raise ValueError("expected a header row with a name for every column")
    if len(set(header)) != len(header):
        raise ValueError("column names must be unique")

    missing = [column for column in columns if column not in header]
    if missing:
        raise ValueError(f"unknown key column: {', '.join(missing)}")
    key_indexes = [header.index(column) for column in columns] if columns else range(len(header))

    rows = [header]
    seen = set()
    for row in reader:
        if not row:
            continue
        if len(row) != len(header):
            raise ValueError(
                f"record ending on line {reader.line_num} has {len(row)} fields, "
                f"expected {len(header)}"
            )
        key = tuple(row[index] for index in key_indexes)
        if key not in seen:
            seen.add(key)
            rows.append(row)
    return rows


def main() -> int:
    parser = argparse.ArgumentParser(description="Keep the first occurrence of each CSV row.")
    parser.add_argument("input", nargs="?", default="-", help="UTF-8 CSV path, or - for stdin")
    parser.add_argument("--key", action="append", default=[], metavar="COLUMN",
                        help="compare this column; repeat to use a composite key")
    args = parser.parse_args()

    try:
        if args.input == "-":
            source = open(sys.stdin.fileno(), encoding="utf-8-sig", newline="", closefd=False)
        else:
            source = Path(args.input).open(encoding="utf-8-sig", newline="")
        with source:
            rows = deduplicate(source, args.key)
        with open(sys.stdout.fileno(), "w", encoding="utf-8", newline="", closefd=False) as output:
            csv.writer(output).writerows(rows)
    except (csv.Error, OSError, ValueError) as error:
        print(f"csv-row-dedupe: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
