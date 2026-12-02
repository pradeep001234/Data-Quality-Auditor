# Data Quality Auditor

A pandas-based CLI that audits CSV/Excel files for data quality issues and
produces a standalone HTML or JSON report with an explainable health score.
Input files are **read-only** — nothing is cleaned or modified in place.

## Setup and run

Python 3.10+ required.

```bash
python3 -m venv .venv && source .venv/bin/activate
# Windows: .venv\Scripts\Activate.ps1
python -m pip install -e '.[dev]'

dq-audit data/mandi_demo.csv --date-column arrival_date --numeric-column modal_price -o examples/mandi_audit.html
pytest -q
```

Use `-o report.json` for machine-readable output, or `input.xlsx --sheet Sheet1`
for Excel. See `docs/NOTES.md` for the full CLI reference.

## What it checks

- Blank/null and disguised missing values (`N/A`, `NA`, `null`, `?`, `-`, ...)
- Exact duplicate records
- Numeric/text mixtures in declared numeric columns
- Invalid or format-mismatched dates
- IQR outliers and constant columns (informational only)
- Currency prefixes and comma-grouped numbers

A sample report (`examples/mandi_audit_sample.html`) is generated from the
bundled **synthetic** demo dataset, which deliberately contains missing
prices, invalid dates, mixed-type cells, duplicates, and an extreme price.

## Explainable health score

```
100 × (1 − distinct bad cells / all cells) × (1 − extra duplicate rows / all rows)
```

An original, documented heuristic — not an industry-standard metric. Each bad
cell counts once; outliers and constant columns never reduce the score. Full
scoring caveats (IQR scope, duplicate matching rules, strptime behavior) are
in `docs/NOTES.md`.

## Architecture

| File | Responsibility |
|---|---|
| `io.py` | Load a table while preserving missing-value markers |
| `checks.py` | Small functions producing masks/parsed values |
| `profiler.py` | Combine checks, sample record positions, compute score |
| `report.py` | Escaped HTML / JSON presentation |
| `cli.py` | Argument parsing and wiring |
| `tests/test_auditor.py` | Expected behavior and edge cases |

## Scope (by design)

No web server, REST API, database, ML, or plugin framework — one engine
serves both the Python API and CLI. Entire files load into memory (intended
for small/medium datasets); legacy `.xls` is not supported; no automatic date
inference or domain-range rules. See `docs/NOTES.md` for the full rationale.

## Originality

An original implementation. A handful of other open-source quality-check
tools were consulted conceptually during design (listed in `docs/NOTES.md`);
no code or algorithms were copied from them.

## License

MIT — see `LICENSE`.
