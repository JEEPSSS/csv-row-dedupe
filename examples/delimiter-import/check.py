"""Reproduce a delimiter mistake and verify the audit against synthetic data."""

import csv
import json
from pathlib import Path
import subprocess
import sys


EXAMPLE = Path(__file__).resolve().parent
AUDIT = EXAMPLE.parents[1] / "src" / "csv_dialect_audit.py"
HEADER = ["Asset Tag", "Name", "Purchase Cost"]


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def audit(path, expected):
    result = subprocess.run(
        [sys.executable, str(AUDIT), "--candidate", ",", "--candidate", ";", str(path)],
        check=True,
        capture_output=True,
        text=True,
    )
    report = json.loads(result.stdout)
    require(
        report["result"] == "unique"
        and report["selected_delimiter"] == expected
        and report["matching_delimiters"] == [expected],
        f"Expected only {expected!r} to qualify for {path.name}",
    )
    print(f"Audit for {path.name}:\n{result.stdout.rstrip()}")
    return report


def read_rows(path, delimiter):
    with path.open(encoding="utf-8", newline="") as source:
        return list(csv.reader(source, delimiter=delimiter, strict=True))


def import_assets(path, delimiter):
    header, *rows = read_rows(path, delimiter)
    if header != HEADER:
        raise ValueError(f"expected {len(HEADER)} mapped columns, got {len(header)}")
    return [dict(zip(header, row, strict=True)) for row in rows]


def main():
    comma_fixture = EXAMPLE / "assets-comma.csv"
    try:
        import_assets(comma_fixture, ";")
    except ValueError as error:
        require(str(error) == "expected 3 mapped columns, got 1", str(error))
        print(f"Wrong delimiter rejected: {error}")
    else:
        raise SystemExit("Expected the semicolon import to fail")

    report = audit(comma_fixture, ",")
    comma, semicolon = report["candidates"]
    require(
        comma["header_fields"] == 3 and comma["records"] == 2
        and comma["width_mismatches"] == 0 and semicolon["header_fields"] == 1,
        "Unexpected column counts for the comma fixture",
    )
    require(
        import_assets(comma_fixture, report["selected_delimiter"]) == [
            dict(zip(HEADER, ["DEMO-001", "Desk, blue", "12.50"], strict=True)),
            dict(zip(HEADER, ["DEMO-002", "Monitor", "199.95"], strict=True)),
        ],
        "Comma import changed asset values",
    )
    print("Comma import succeeded: 2 records, 3 fields, quoted comma preserved.")

    semicolon_fixture = EXAMPLE / "assets-semicolon.csv"
    report = audit(semicolon_fixture, ";")
    comma, semicolon = report["candidates"]
    require(
        comma["header_fields"] == 1 and comma["width_mismatches"] == 2
        and comma["first_mismatch_line"] == 2
        and semicolon["header_fields"] == 3 and semicolon["width_mismatches"] == 0,
        "Unexpected width diagnostics for the semicolon fixture",
    )
    costs = [
        row["Purchase Cost"]
        for row in import_assets(semicolon_fixture, report["selected_delimiter"])
    ]
    require(costs == ["1.000,99", "299,00"], "Decimal commas were split or changed")
    print("Snipe-IT pilot fixture: semicolon import preserved both raw cost fields.")


if __name__ == "__main__":
    main()
