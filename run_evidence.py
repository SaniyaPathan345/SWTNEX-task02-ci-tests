"""Run every validation case locally and record what really happened."""

import csv
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EVIDENCE = ROOT / "evidence"
PY = sys.executable
SAMPLES = "data/samples/"


def run(args):
    done = subprocess.run(
        [PY, *args], cwd=ROOT, capture_output=True, text=True, check=False
    )
    return done.returncode, (done.stdout + done.stderr).replace(str(ROOT), ".")


def main():
    EVIDENCE.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        bad_lint = Path(tmp) / "bad_lint.py"
        bad_lint.write_text("import os\n", encoding="utf-8")
        bad_test = Path(tmp) / "test_broken.py"
        bad_test.write_text("def test_broken():\n    assert 1 == 2\n", encoding="utf-8")

        validate = "src/validate.py"
        cases = [
            ("T01", "Normal input", 0,
             [validate, "data/original/practice-data.csv",
              "--report", "output/summary.json"]),
            ("T02", "Missing or empty input", 2,
             [validate, SAMPLES + "synthetic_empty.csv"]),
            ("T03", "Constraint violation", 1,
             [validate, SAMPLES + "synthetic_constraint_violation.csv"]),
            ("T04", "Missing value in a record", 1,
             [validate, SAMPLES + "synthetic_missing_value.csv"]),
            ("T05", "Lint gate blocks an unused import", 1,
             ["-m", "ruff", "check", "--isolated", str(bad_lint)]),
            ("T06", "Test gate blocks a failing test", 1,
             ["-m", "pytest", "-c", "/dev/null", str(bad_test),
              "-p", "no:cacheprovider"]),
            ("T07", "Lint gate on project code", 0, ["-m", "ruff", "check", "."]),
            ("T08", "Full test suite", 0, ["-m", "pytest", "-v"]),
        ]
        results = []
        for test_id, name, expected, args in cases:
            code, output = run(args)
            log = EVIDENCE / f"{test_id}.log"
            shown = " ".join(args).replace(tmp, "<temp>")
            log.write_text(
                f"$ python {shown}\n{output.replace(tmp, '<temp>')}"
                f"exit code: {code}\n",
                encoding="utf-8",
            )
            results.append(
                {
                    "test_id": test_id,
                    "test_case": name,
                    "expected": f"exit code {expected}",
                    "observed": f"exit code {code}",
                    "pass_fail": "PASS" if code == expected else "FAIL",
                    "evidence": f"evidence/{log.name}",
                }
            )

    with (EVIDENCE / "validation-results.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=results[0].keys())
        writer.writeheader()
        writer.writerows(results)
    for r in results:
        print(r["test_id"], r["pass_fail"], r["test_case"], "-", r["observed"])
    return 0 if all(r["pass_fail"] == "PASS" for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
