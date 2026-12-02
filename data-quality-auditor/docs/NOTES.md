# Data Quality Auditor

A small original pandas project for learning: audit CSV or XLSX, explain findings,
and produce a standalone HTML or JSON report. Input files are never cleaned or changed.

## Setup and run

Python 3.10+ required. From this folder:

```bash
python3 -m venv .venv
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -e '.[dev]'
dq-audit data/mandi_demo.csv --date-column arrival_date --numeric-column modal_price -o examples/mandi_audit.html
pytest -q
```

Use `-o report.json` for machine-readable results. For Excel use `input.xlsx --sheet Sheet1`.
Repeat `--date-column` and `--numeric-column` for multiple columns. Explicit columns must
exist. Use `--date-format '%Y-%m-%d'` for ISO dates. Date checking is opt-in to avoid
misinterpreting identifiers. The supplied demo expects day/month/year.

## What it checks

- Blank/null and disguised missing cells: N/A, NA, null, none, NaN, ?, - (case-insensitive).
- Exact duplicate records: counts extra copies, not the first occurrence.
- Numeric/text mixtures; explicitly numeric columns catch even entirely invalid values.
- Invalid dates or dates inconsistent with the selected format.
- IQR outliers and constant columns as informational signals only.
- Currency prefixes and comma thousands groups for numeric inspection.

The demo is **synthetic**, not downloaded government data. It deliberately contains
missing prices, invalid/mismatched dates, text in prices, duplicates and an extreme
price. To audit your real mandi dataset, replace the input path and column arguments.
Do not describe this demo as a real government-data audit on your resume.

## Explainable health score

`100 × (1 - distinct bad cells / all cells) × (1 - extra duplicate rows / all rows)`

Missing, invalid dates, and invalid/mixed numeric cells are bad cells. Each cell counts
once. Outliers and constants never reduce the score. Empty data receives N/A. This is
an original heuristic, not a validated industry standard; large clean tables can dilute
localized issues. Compare findings, not just scores. Duplicate matching uses original
values, not normalized values. Date rules use Python strptime (not strict character-width
validation). Numeric inference can flag legitimate alphanumeric categories; declare
numeric columns when interpreting findings. IQR uses the whole column, so audit each
commodity/market group separately for meaningful mandi price comparisons. Fewer than
four numeric values skip IQR. Zero IQR uses the same formula without a special fallback.

## Modularity and reading order

1. `io.py`: load a table while preserving missing markers.
2. `checks.py`: small functions producing masks/parsed values.
3. `profiler.py`: combine checks, collect sample record positions, calculate score.
4. `report.py`: escaped HTML or JSON presentation.
5. `cli.py`: argument parsing and wiring only.
6. `tests/test_auditor.py`: expected behavior and edge cases.

Trace one '?' value: the loader retains it, missing_mask identifies it, profiler adds
one bad cell, and report renders the finding. No cleaning happens. Numeric conversion
is temporary inspection data, never a write to your original table.

## YAGNI decisions

No web server, REST API, database, ML, plugin framework, abstract base classes or
configuration language. One engine serves Python and CLI. Reports show counts and up to
10 record positions rather than exporting potentially sensitive raw values. Entire
files load into memory; this is intended for small/medium datasets. CSV is UTF-8 and
comma-delimited; legacy .xls is not supported. No automatic date inference, correlation,
class imbalance or domain range rules are claimed. Add these only when needed.

## References and originality

This project is an original implementation, not a merged copy of third-party code.
Conceptual references requested for study:

- https://github.com/Shahedr/data-quality-detective — modular profiling/check/report structure.
- https://github.com/KAVYA-29-ai/DatasetDNA — separate quality defects from statistical signals.
- https://github.com/rcodes-ix/dqengine — numeric score/report concept.
- https://github.com/murs5l/data-detective — reusable engine across interfaces.

Repository contents were not all retrievable during preparation. No claim is made
that this reproduces their algorithms or features; scoring here is defined above.

## GitHub upload

Unzip, review the code and generated example, run the tests, then create an empty GitHub
repository and push this folder. Do not commit private datasets or local environments.
Use an honest project description: “Built a modular pandas CLI for CSV/Excel quality
checks with explainable scoring and HTML/JSON reports.” Add real-data results only
after running your own dataset. Select a license before public reuse if desired.
