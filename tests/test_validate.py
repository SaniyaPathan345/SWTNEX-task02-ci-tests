import json
from pathlib import Path

import pytest

from validate import FIELDS, check, load, main

ROOT = Path(__file__).resolve().parents[1]
ORIGINAL = ROOT / "data" / "original"
SAMPLES = ROOT / "data" / "samples"

GOOD = dict(
    zip(FIELDS, ["RUN-0001", "processing", "pending", "41", "Version 1"], strict=True)
)


def test_supplied_data_passes():
    rows = load(ORIGINAL / "practice-data.csv")
    assert len(rows) == 24
    assert check(rows) == []


def test_csv_and_mock_json_match():
    mock = json.loads((ORIGINAL / "mock-input.json").read_text(encoding="utf-8"))
    as_text = [{k: str(v) for k, v in item.items()} for item in mock]
    assert load(ORIGINAL / "practice-data.csv") == as_text


@pytest.mark.parametrize(
    "name",
    ["does_not_exist.csv", "synthetic_empty.csv", "synthetic_header_only.csv"],
)
def test_missing_or_empty_input_exits_2(name):
    assert main([str(SAMPLES / name)]) == 2


def test_missing_value_is_reported():
    assert main([str(SAMPLES / "synthetic_missing_value.csv")]) == 1


def test_constraint_violations_exit_1():
    assert main([str(SAMPLES / "synthetic_constraint_violation.csv")]) == 1


@pytest.mark.parametrize(
    "field, value",
    [
        ("run_id", "1"),
        ("stage", "cancelled"),
        ("status", "done"),
        ("duration_seconds", "-1"),
        ("duration_seconds", "4.5"),
        ("version", "Version 9"),
    ],
)
def test_each_rule_rejects_bad_value(field, value):
    errors = check([{**GOOD, field: value}])
    assert len(errors) == 1
    assert field in errors[0]


def test_duplicate_run_id_rejected():
    assert "duplicate" in check([GOOD, GOOD])[0]


def test_report_is_written(tmp_path):
    report = tmp_path / "summary.json"
    assert main([str(ORIGINAL / "practice-data.csv"), "--report", str(report)]) == 0
    assert json.loads(report.read_text())["records"] == 24
