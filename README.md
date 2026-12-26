# 🚀 Delivery Pipeline CI: Lint, Test and Data Gates

**Swynex DevOps Internship · Task 02: Build CI tests**
*Simulated practice project. All data is fictional.*

👩‍💻 **Prepared by: Saniya Pathan** ([@SaniyaPathan345](https://github.com/SaniyaPathan345))

![Python](https://img.shields.io/badge/Python-3.13-2563eb?logo=python&logoColor=white)
![GitHub Actions](https://img.shields.io/badge/CI-GitHub_Actions-0f1b33?logo=githubactions&logoColor=white)
![Ruff](https://img.shields.io/badge/Lint-Ruff-7c3aed)
![pytest](https://img.shields.io/badge/Tests-pytest-0891b2)

📄 **[Read the project report (PDF)](docs/Task-02-Build-CI-Tests-Report.pdf)**

---

## 🎯 What I built

A CI pipeline with three gates. Each gate runs only if the one before it passes.

![CI pipeline: push, lint gate, test gate, data gate, artifact; any failed gate stops the pipeline](docs/pipeline.png)

## 🔄 Original to output workflow

| Step | Input | Action | Output |
|---|---|---|---|
| 1 | `data/original/practice-data.csv` | Kept unchanged | Baseline: 24 records, 5 fields |
| 2 | Source code | Ruff lint | Style and error check |
| 3 | Code + samples | pytest | 15 tests |
| 4 | Practice data | `src/validate.py` | `output/summary.json` |

I did not have a Task 1 output to start from, so I used the supplied CSV as my baseline.

## 📋 Data rules

| Field | Rule |
|---|---|
| `run_id` | `RUN-` + 4 digits, unique |
| `stage` | `received`, `processing`, `shipped`, `complete` |
| `status` | `pending`, `open`, `closed` |
| `duration_seconds` | whole number, 0 or more (unit: seconds) |
| `version` | `Version 1` to `Version 5` |

The allowed values are **my assumption**, based on the values in the practice data.
Missing values are reported, never filled in.

**Exit codes:** `0` pass · `1` rule violation · `2` input missing or empty

## ▶️ Run it yourself

```bash
pip install -r requirements.txt
ruff check .                                            # lint gate
python -m pytest -v                                     # test gate
python src/validate.py data/original/practice-data.csv  # data gate
python run_evidence.py                                  # rebuild evidence
```

## ✅ Validation evidence (local run)

"PASS" means the observed result matched the expected one. A rejected bad input is a PASS.

| ID | Case | Expected | Observed | Result | Log |
|---|---|---|---|---|---|
| T01 | Normal input | exit 0 | exit 0 | ✅ PASS | [log](evidence/T01.log) |
| T02 | Empty input | exit 2 | exit 2 | ✅ PASS | [log](evidence/T02.log) |
| T03 | Constraint violation | exit 1 | exit 1 | ✅ PASS | [log](evidence/T03.log) |
| T04 | Missing value | exit 1 | exit 1 | ✅ PASS | [log](evidence/T04.log) |
| T05 | Lint gate blocks unused import | exit 1 | exit 1 | ✅ PASS | [log](evidence/T05.log) |
| T06 | Test gate blocks failing test | exit 1 | exit 1 | ✅ PASS | [log](evidence/T06.log) |
| T07 | Lint on project code | exit 0 | exit 0 | ✅ PASS | [log](evidence/T07.log) |
| T08 | Full test suite | exit 0 | exit 0 | ✅ PASS | [log](evidence/T08.log) |

**Data summary:** 24 records · duration min 6 s, max 94 s, average 58.25 s
(complete 5, processing 7, received 3, shipped 9)

## 🟢 GitHub Actions run

Run **CI #3** (commit `b9858c6`) completed successfully on GitHub: all three
gates passed.

![GitHub Actions run with lint, test and data gates passed](evidence/github-actions.jpg)

## 🔧 A fix made along the way

The first lint run failed with 4 findings (loop variables used inside a nested
function, and `zip()` without `strict=`). I moved the rules into a separate
function, added `strict=True`, and ran the checks again.

## 📁 Project structure

```
.github/workflows/ci.yml   CI config (main deliverable)
src/validate.py            data gate
tests/                     automated tests
data/original/             supplied files, unchanged
data/samples/              synthetic bad inputs
evidence/                  logs and results
docs/                      PDF report and diagram
run_evidence.py            re-runs every case
```

## ⚠️ Limitations

- The case table and logs above come from local runs, not from GitHub Actions.
- The gates check format and allowed values, not business logic. For example,
  `stage=complete` with `status=open` is accepted.
- Tool versions are pinned; GitHub Actions are pinned to major versions only.
- No deployment step, since this task covers testing only.
- No credentials or personal data are used.
