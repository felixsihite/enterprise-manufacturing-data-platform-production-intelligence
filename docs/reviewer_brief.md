# Recruiter and Technical Reviewer Brief

## Portfolio Signal

This project demonstrates an end-to-end Data Engineering workflow for governed manufacturing analytics. It is designed to be reviewed quickly from GitHub while still exposing enough implementation depth for a technical screen.

## What To Review First

| Review Area | Evidence |
|---|---|
| Live product surface | Streamlit dashboard linked from the README |
| Pipeline ownership | `src/pipeline.py`, `src/ingestion`, `src/transformation`, `src/loading` |
| Data quality discipline | `src/validation/rules.py`, `docs/data_quality_rules.md`, quality scorecard output |
| Warehouse modeling | `sql`, `src/loading/warehouse.py`, `docs/data_dictionary.md` |
| Test coverage | `tests`, SQL smoke checks, GitHub Actions CI |
| Operational readiness | `docs/runbook.md`, PowerShell and Bash helpers |
| Analysis evidence | Jupyter notebooks in `notebooks` |

## Engineering Decisions

- DuckDB is used as a portable analytical warehouse so the project can be cloned, tested, and reviewed without external infrastructure.
- A medallion layout separates raw ingestion evidence, standardized silver features, and business-facing gold marts.
- Data quality checks are split into blocking and advisory controls to preserve source truth while still surfacing semantic issues.
- SQL smoke checks validate warehouse reconciliation after the Python pipeline writes curated outputs.
- Streamlit consumes generated marts and can bootstrap outputs in a fresh deployment environment.

## Reviewer Talking Points

- Explain how row reconciliation is preserved from raw CSV to fact table and gold marts.
- Explain why advisory warnings are retained instead of silently correcting source labels.
- Explain how the dashboard is backed by persisted pipeline outputs rather than hard-coded metrics.
- Explain how CI proves that the pipeline, tests, and SQL checks remain executable after changes.

## Current Quality Gate

The local validation gate is:

```powershell
python -m src.pipeline
pytest
python scripts/run_sql_smoke_check.py
```

The same core checks are represented in `.github/workflows/ci.yml` for GitHub Actions.