"""Calculate a reference report for the handbook CSVs, or check a candidate against it."""

import argparse
import csv
from decimal import Decimal, DecimalException, ROUND_HALF_UP
import json
from pathlib import Path


def reference(path):
    invalid = []
    seen = set()
    total = Decimal(0)
    count = 0
    with path.open(encoding="utf-8", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        if next(reader, None) != ["id", "score"]:
            raise ValueError("expected exactly the header id,score")
        for row in reader:
            if len(row) != 2 or not row[0].strip() or row[0] in seen:
                raise ValueError(f"line {reader.line_num}: expected a unique ID and one score")
            name, raw = row
            seen.add(name)
            try:
                value = Decimal(raw)
            except DecimalException:
                raise ValueError(f"line {reader.line_num}: expected a decimal score")
            if not value.is_finite():
                raise ValueError(f"line {reader.line_num}: expected a finite score")
            if 0 <= value <= 1:
                total += value
                count += 1
            else:
                invalid.append(name)
    mean = (total / count).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP) if count else None
    return {"file": path.name, "invalid_ids": invalid, "valid_count": count,
            "mean": str(mean) if mean is not None else None}


def unique_fields(pairs):
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError("duplicate JSON field")
    return fields


def verify(expected, actual):
    if not isinstance(actual, dict) or actual.keys() != expected.keys():
        raise ValueError("expected exactly file, invalid_ids, valid_count and mean")
    for field, value in expected.items():
        if type(actual[field]) is not type(value) or actual[field] != value:
            raise ValueError(f"{field}: expected {value!r}, got {actual[field]!r}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("report", type=Path, nargs="?")
    args = parser.parse_args()
    try:
        expected = reference(args.csv)
        if args.report is None:
            print(json.dumps(expected, indent=2))
            return
        report = json.loads(args.report.read_text(encoding="utf-8"), object_pairs_hook=unique_fields)
        verify(expected, report)
    except (OSError, ValueError, csv.Error, DecimalException) as error:
        raise SystemExit(f"FAIL: {error}")
    print(f"PASS: all four fields match {args.csv.name}")


if __name__ == "__main__":
    main()
