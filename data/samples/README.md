# Synthetic samples

All files here are **synthetic** test inputs that I made to check that the gates fail when they should.

| File | What is wrong |
|---|---|
| `synthetic_constraint_violation.csv` | negative duration, unknown stage, duplicate run_id, text in duration, unknown version |
| `synthetic_empty.csv` | completely empty file |
| `synthetic_header_only.csv` | header but no records |
| `synthetic_missing_value.csv` | blank `status` |
