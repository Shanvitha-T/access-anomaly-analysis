# Access Anomaly Analysis

![CI](https://github.com/Shanvitha-T/access-anomaly-analysis/actions/workflows/ci.yml/badge.svg)

Finds unusual user-access patterns that simple rules miss, and explains what they mean in plain language for non-technical readers.

> All data is synthetic. No real employee, company, or system data is used.

![Findings by pattern](docs/findings_by_pattern.png)

## What it finds

| Pattern | How it is detected | Severity | Flagged |
|---|---|---|---|
| Privilege creep | Non-IT employee with Admin on 3 or more applications | High | 8 |
| Segregation-of-duties conflict | Non-IT employee with Admin on both Payroll and General Ledger | High | 13 |
| Access outlier | Account count 3 or more standard deviations above the company average | Medium | 6 |

All 24 planted patterns were found. The 3 extra conflicts are genuine: privilege-creep employees who also hold both Admin roles, and a test checks this.

## Findings report

A two-page memo for security leadership, with a summary, the risk of each finding, and recommended actions: [`docs/findings_report.md`](docs/findings_report.md).

![Accounts per employee](docs/accounts_distribution.png)
![Findings by department](docs/findings_by_department.png)

## How it works

| Step | File | What it does |
|---|---|---|
| 1 | `generate_patterns.py` | Adds planted unusual patterns to a copy of the accounts data |
| 2 | `detect.py` | Builds a profile per employee and detects the three patterns |
| 3 | `charts.py` | Draws the charts used in the report |

## Reliability

- Tests check that every planted pattern is found, that creep and outlier detection has no false positives, and that extra conflicts are real.
- Results are repeatable, and tested.
- GitHub Actions runs all tests on every push.

## Run it

```
pip install -r requirements.txt
python generate_patterns.py
python detect.py
python charts.py
python -m pytest
```

Findings are written to `output/findings.csv`, and charts to `docs/`.

## Limits

The thresholds are starting points and need tuning on real data. A flag is a reason to look, not proof of wrongdoing.

## Tools

Python, pandas, matplotlib, pytest, GitHub Actions.

## What I learned

- Finding risk with simple statistics (z-scores) where fixed rules fail.
- Checking my own explanation of unexpected results with a test, instead of assuming.
- Writing findings for a non-technical reader: the risk first, then the action.