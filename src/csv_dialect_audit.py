import argparse
import csv
import json
import sys
from contextlib import ExitStack
from dataclasses import asdict, dataclass
from pathlib import Path
from shutil import copyfileobj
from tempfile import SpooledTemporaryFile
from typing import TextIO


DEFAULT_DELIMITERS = (",", ";", "\t", "|", ":", " ")


@dataclass
class DelimiterReport:
    delimiter: str
    header_fields: int | None = None
    records: int = 0
    width_mismatches: int = 0
    first_mismatch_line: int | None = None
    first_mismatch_fields: int | None = None
    parse_error_line: int | None = None
    parse_error: str | None = None

    def qualifies(self) -> bool:
        return (
            self.header_fields is not None
            and self.header_fields > 1
            and self.records > 0
            and self.width_mismatches == 0
            and self.parse_error is None
        )


def audit_delimiter(source: TextIO, delimiter: str) -> DelimiterReport:
    source.seek(0)
    reader = csv.reader(source, delimiter=delimiter, strict=True)
    report = DelimiterReport(delimiter)
    try:
        header = next((row for row in reader if row), None)
        if header is None:
            return report
        report.header_fields = len(header)

        for row in reader:
            if not row:
                continue
            report.records += 1
            if len(row) != report.header_fields:
                report.width_mismatches += 1
                if report.first_mismatch_line is None:
                    report.first_mismatch_line = reader.line_num
                    report.first_mismatch_fields = len(row)
    except csv.Error as error:
        report.parse_error_line = reader.line_num
        report.parse_error = str(error)
    return report


def delimiter_argument(value: str) -> str:
    if value == "tab":
        return "\t"
    if value == "space":
        return " "
    if len(value) != 1 or value in '"\r\n\0':
        raise argparse.ArgumentTypeError("use one character or the names tab and space")
    return value


def main() -> int:
    parser = argparse.ArgumentParser(description="Compare how candidate delimiters parse a CSV file.")
    parser.add_argument("input", nargs="?", default="-", help="UTF-8 CSV path or - for stdin")
    parser.add_argument(
        "--candidate", action="append", type=delimiter_argument, metavar="DELIMITER",
        help="compare this character; repeat to set the list of candidates",
    )
    args = parser.parse_args()
    candidates = dict.fromkeys(args.candidate or DEFAULT_DELIMITERS)

    try:
        with ExitStack() as stack:
            if args.input == "-":
                incoming = stack.enter_context(
                    open(sys.stdin.fileno(), encoding="utf-8-sig", newline="", closefd=False)
                )
                source = stack.enter_context(
                    SpooledTemporaryFile(max_size=1024 * 1024, mode="w+", encoding="utf-8", newline="")
                )
                copyfileobj(incoming, source)
            else:
                source = stack.enter_context(Path(args.input).open(encoding="utf-8-sig", newline=""))
            reports = [audit_delimiter(source, delimiter) for delimiter in candidates]
    except (OSError, ValueError) as error:
        print(f"csv-dialect-audit: {error}", file=sys.stderr)
        return 2

    matches = [report.delimiter for report in reports if report.qualifies()]
    if len(matches) == 1:
        result = "unique"
    elif matches:
        result = "ambiguous"
    else:
        result = "no_match"
    print(json.dumps({
        "result": result,
        "selected_delimiter": matches[0] if result == "unique" else None,
        "matching_delimiters": matches,
        "candidates": [asdict(report) for report in reports],
    }, indent=2))
    return 0 if result == "unique" else 1


if __name__ == "__main__":
    raise SystemExit(main())
