"""Data gate: checks pipeline run records before a build is allowed to pass.

Exit codes: 0 = pass, 1 = rule violation, 2 = input missing or empty.
Bad values are reported, never auto-corrected.
"""

import argparse
import csv
import json
import re
import sys
from pathlib import Path

FIELDS = ["run_id", "stage", "status", "duration_seconds", "version"]
STAGES = {"received", "processing", "shipped", "complete"}
STATUSES = {"pending", "open", "closed"}
VERSIONS = {f"Version {n}" for n in range(1, 6)}
RUN_ID = re.compile(r"RUN-\d{4}")
NUMBER = re.compile(r"[0-9]+")


class InputError(Exception):
    """Raised when there is nothing usable to validate."""


def load(path):
    path = Path(path)
    if not path.is_file():
        raise InputError(f"input file not found: {path}")
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            raise InputError(f"input file is empty: {path}")
        if reader.fieldnames != FIELDS:
            raise InputError(f"header must be {FIELDS}, got {reader.fieldnames}")
        rows = list(reader)
    if not rows:
        raise InputError(f"input has a header but no records: {path}")
    return rows


def _rule_errors(row, seen):
    """Return (field, rule) pairs for every rule this record breaks."""
    if not RUN_ID.fullmatch(row["run_id"] or ""):
        yield "run_id", "must look like RUN-0001"
    elif row["run_id"] in seen:
        yield "run_id", "is a duplicate"
    if row["stage"] not in STAGES:
        yield "stage", f"must be one of {sorted(STAGES)}"
    if row["status"] not in STATUSES:
        yield "status", f"must be one of {sorted(STATUSES)}"
    if not NUMBER.fullmatch(row["duration_seconds"] or ""):
        yield "duration_seconds", "must be a whole number, 0 or more"
    if row["version"] not in VERSIONS:
        yield "version", "must be Version 1 to Version 5"


def check(rows):
    errors = []
    seen = set()
    for line, row in enumerate(rows, start=2):
        if None in row:
            errors.append(f"line {line}: too many columns")
        missing = [f for f in FIELDS if not (row[f] or "").strip()]
        errors.extend(f"line {line}: missing value for {f}" for f in missing)

        errors.extend(
            f"line {line}: {field}={row[field]!r} {rule}"
            for field, rule in _rule_errors(row, seen)
            if field not in missing
        )
        seen.add(row["run_id"])
    return errors


def summarise(rows):
    durations = [int(r["duration_seconds"]) for r in rows]
    stages = [r["stage"] for r in rows]
    return {
        "records": len(rows),
        "duration_seconds": {
            "min": min(durations),
            "max": max(durations),
            "average": round(sum(durations) / len(durations), 2),
        },
        "records_per_stage": {s: stages.count(s) for s in sorted(set(stages))},
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description="Validate pipeline run data.")
    parser.add_argument("input", help="CSV file to check")
    parser.add_argument("--report", help="write a JSON summary here")
    args = parser.parse_args(argv)

    try:
        rows = load(args.input)
    except InputError as error:
        print(f"FAIL (input): {error}")
        return 2

    errors = check(rows)
    if errors:
        print(f"FAIL: {len(errors)} problem(s) found")
        print("\n".join(f"  - {e}" for e in errors))
        return 1

    summary = summarise(rows)
    if args.report:
        report = Path(args.report)
        report.parent.mkdir(parents=True, exist_ok=True)
        report.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {summary['records']} records satisfy all rules")
    return 0


if __name__ == "__main__":
    sys.exit(main())
