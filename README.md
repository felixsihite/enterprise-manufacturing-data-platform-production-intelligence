# Enterprise Manufacturing Data Platform & Production Intelligence

Enterprise-grade Data Engineering portfolio project for governed manufacturing analytics, production intelligence, and predictive maintenance readiness.

Live dashboard: [https://enterprise-manufacturing-data-platform-appuction-intelligence.streamlit.app/](https://enterprise-manufacturing-data-platform-appuction-intelligence.streamlit.app/)

Repository: [felixsihite/enterprise-manufacturing-data-platform-production-intelligence](https://github.com/felixsihite/enterprise-manufacturing-data-platform-production-intelligence)

## Executive Summary

This project builds an end-to-end manufacturing data platform that ingests the AI4I 2020 predictive maintenance dataset, validates raw production sensor records, transforms them into bronze, silver, and gold data layers, loads a DuckDB analytical warehouse, and serves a Streamlit monitoring dashboard.

The implementation is intentionally positioned as a serious Data Engineering case study: reproducible batch ingestion, automated data quality controls, SQL warehouse assets, dimensional/fact modeling, pipeline observability, and curated marts for downstream analytics.
## Portfolio Quality Gate

| Gate | Command / Evidence |
|---|---|
| Pipeline execution | `python -m src.pipeline` |
| Automated tests | `pytest` |
| SQL warehouse checks | `python scripts/run_sql_smoke_check.py` |
| CI workflow | `.github/workflows/ci.yml` |
| Reviewer brief | `docs/reviewer_brief.md` |

## Tools & Technologies

| Area | Tools |
|---|---|
| Programming | Python 3.13.1 |
| Data processing | Pandas, NumPy |
| Warehouse | DuckDB, SQL |
| App | Streamlit, Plotly |
| Automation | PowerShell, Bash/Shell scripts, Python runner |
| Quality | Pytest, SQL smoke checks, data quality scorecard |
| Analysis evidence | Jupyter Notebook |
| Version control | Git |

## Business Problem

Manufacturing analytics teams need trusted production data before using sensor data for reporting, predictive maintenance modeling, or operational decision support. Without governed ingestion, validation, transformation, and reconciliation, machine failure metrics and production intelligence outputs are difficult to trust.

## Data Engineering Solution

The platform converts a single-source manufacturing CSV into analytics-ready data assets through a controlled medallion architecture:

- Bronze: raw schema preserved with ingestion metadata, file hash, batch ID, and row reconciliation.
- Silver: standardized names, typed fields, engineered operating condition features, risk bands, and row-level quality status.
- Gold: manufacturing KPI marts, failure-mode intelligence, pipeline health marts, data quality scorecard, and warehouse table inventory.
- Warehouse: DuckDB schema with staging, dimensions, facts, marts, and lineage view.
- Dashboard: Streamlit app with pipeline health, data quality, production intelligence, failure mode, and warehouse lineage pages.

## Dataset

Source: [AI4I 2020 Predictive Maintenance Dataset, UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/601/ai4i+2020+predictive+maintenance+dataset)

Citation: AI4I 2020 Predictive Maintenance Dataset [Dataset]. (2020). UCI Machine Learning Repository. https://doi.org/10.24432/C5HS5C

License: Creative Commons Attribution 4.0 International (CC BY 4.0)

Local file:

```text
data/raw/ai4i2020.csv
```

Validated source profile:

| Metric | Value |
|---|---:|
| Rows | 10,000 |
| Columns | 14 |
| Missing values | 0 |
| Duplicate rows | 0 |
| Unique UDI values | 10,000 |
| Unique Product ID values | 10,000 |
| Machine failure count | 339 |
| Machine failure rate | 3.39% |

## Dataset Limitations

This project uses a synthetic single-source CSV dataset. It does not claim real ERP integration, real MES integration, live IoT ingestion, real factory timestamps, actual downtime reduction, causal proof of failure, or multi-plant production history. Incremental loading is implemented as a clearly labeled batch simulation using UDI ranges.

## Architecture

```mermaid
flowchart LR
    A["Raw CSV"] --> B["Bronze Layer"]
    B --> C["Silver Layer"]
    C --> D["Gold Marts"]
    D --> E["DuckDB Warehouse"]
    E --> F["Streamlit Production Intelligence"]
    C --> G["Data Quality Scorecard"]
    G --> E
```

## Pipeline Workflow

1. Extract raw AI4I CSV.
2. Validate raw schema, row count, nulls, duplicates, uniqueness, ranges, domains, and binary flags.
3. Load bronze layer with source metadata, SHA-256 file hash, simulated batch IDs, and row reconciliation.
4. Transform bronze into silver with typed fields and engineered manufacturing features.
5. Build gold marts for pipeline health, production KPIs, product type performance, failure modes, sensor conditions, risk profile, and data quality.
6. Load DuckDB warehouse tables under the `manufacturing` schema.
7. Write CSV marts, run logs, quality reports, and pipeline execution report.
8. Serve curated outputs in Streamlit.

## Data Quality Framework

The validation framework separates blocking controls from advisory checks.

| Control Type | Purpose |
|---|---|
| Blocking | Fails the pipeline when a core data contract is violated. |
| Advisory | Logs known semantic exceptions without rewriting source truth. |

Latest validated run:

| Metric | Value |
|---|---:|
| Blocking checks | 38 |
| Blocking failures | 0 |
| Advisory warnings | 1 |
| Data quality score | 100.00% |
| Source-to-target reconciliation | pass |

The advisory warning captures failure-mode consistency exceptions present in the source labels. These rows are preserved and surfaced as `valid_with_advisory` instead of being hidden or overwritten.

## Warehouse Design

DuckDB database:

```text
outputs/warehouse/manufacturing_intelligence.duckdb
```

Core tables:

| Layer | Table |
|---|---|
| Staging | `stg_ai4i_manufacturing_raw` |
| Dimensions | `dim_product`, `dim_product_type`, `dim_failure_mode`, `dim_operating_condition_band`, `dim_ingestion_batch` |
| Facts | `fact_machine_observation`, `fact_machine_failure_event`, `fact_data_quality_check`, `fact_pipeline_run` |
| Gold Marts | `mart_production_overview`, `mart_product_type_performance`, `mart_failure_mode_analysis`, `mart_sensor_condition_summary`, `mart_operating_risk_profile`, `mart_pipeline_health`, `mart_data_quality_scorecard` |

## Dashboard

The Streamlit dashboard uses `#D6E4F0` as the primary light background with a readable dark navy mode. Pages:

- Pipeline Health Overview
- Data Quality Monitoring
- Manufacturing Production Intelligence
- Failure Mode Intelligence
- Data Warehouse & Lineage

Screenshots are generated into:

```text
outputs/dashboard_screenshots/
```

Available captures:

- `pipeline_health.png`
- `data_quality_monitoring.png`
- `production_intelligence.png`
- `failure_mode_intelligence.png`
- `warehouse_lineage.png`

![Pipeline Health](outputs/dashboard_screenshots/pipeline_health.png)
![Data Quality Monitoring](outputs/dashboard_screenshots/data_quality_monitoring.png)
![Production Intelligence](outputs/dashboard_screenshots/production_intelligence.png)
![Failure Mode Intelligence](outputs/dashboard_screenshots/failure_mode_intelligence.png)
![Warehouse Lineage](outputs/dashboard_screenshots/warehouse_lineage.png)

## How to Run

Python version:

```text
3.13.1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

Run the pipeline:

```powershell
python -m src.pipeline
```

Run tests:

```powershell
pytest
```

Run the dashboard:

```powershell
streamlit run streamlit_app/app.py --server.port 8501
```

If port `8501` is already active, open `http://localhost:8501`, stop the existing Streamlit process, or use another port such as `8502`.

Optional PowerShell runner:

```powershell
.\scripts\run_pipeline.ps1 -RunTests -SqlSmokeCheck
```

Optional Bash/Shell runner for Git Bash, WSL, macOS, or Linux:

```bash
RUN_TESTS=1 SQL_SMOKE_CHECK=1 bash scripts/run_pipeline.sh
```

PowerShell calling Bash requires Git Bash or WSL `bash` available in PATH. Check with `bash --version`, then use PowerShell environment-variable syntax first:

```powershell
$env:RUN_TESTS = "1"
$env:SQL_SMOKE_CHECK = "1"
bash scripts/run_pipeline.sh
Remove-Item Env:\RUN_TESTS -ErrorAction SilentlyContinue
Remove-Item Env:\SQL_SMOKE_CHECK -ErrorAction SilentlyContinue
```

For native Windows PowerShell, use the `.ps1` runner above. PowerShell does not support Bash-style inline environment assignment such as `RUN_TESTS=1 command`.

Run SQL smoke checks:

```powershell
python scripts/run_sql_smoke_check.py
```

Run notebooks:

```powershell
jupyter notebook notebooks
```

Run dashboard with helper scripts:

```powershell
.\scripts\run_dashboard.ps1 -Port 8501
```

Git Bash, WSL, macOS, or Linux:

```bash
STREAMLIT_PORT=8501 bash scripts/run_dashboard.sh
```

PowerShell calling Bash requires Git Bash or WSL `bash` available in PATH. Check with `bash --version`, then use PowerShell environment-variable syntax first:

```powershell
$env:STREAMLIT_PORT = "8501"
bash scripts/run_dashboard.sh
Remove-Item Env:\STREAMLIT_PORT -ErrorAction SilentlyContinue
```

For Windows PowerShell, use `.\scripts\run_dashboard.ps1 -Port 8501`. If the dashboard is already running, the helper reports the active URL and exits cleanly.

Command matrix:

| Environment | Pipeline helper | Dashboard helper |
|---|---|---|
| Windows PowerShell | `.\scripts\run_pipeline.ps1 -RunTests -SqlSmokeCheck` | `.\scripts\run_dashboard.ps1 -Port 8501` |
| PowerShell calling Bash, with Bash in PATH | `$env:RUN_TESTS="1"; $env:SQL_SMOKE_CHECK="1"; bash scripts/run_pipeline.sh` | `$env:STREAMLIT_PORT="8501"; bash scripts/run_dashboard.sh` |
| Git Bash, WSL, macOS, Linux | `RUN_TESTS=1 SQL_SMOKE_CHECK=1 bash scripts/run_pipeline.sh` | `STREAMLIT_PORT=8501 bash scripts/run_dashboard.sh` |

PowerShell and Bash use different environment variable syntax. Do not run Bash-style inline assignments directly in PowerShell; use `$env:...` when intentionally calling Bash from a PowerShell prompt, and use the `.ps1` helpers when Bash is not installed.

## GitHub Publishing

Recommended GitHub repository setup:

| Field | Recommended Value |
|---|---|
| Repository name | `enterprise-manufacturing-data-platform-production-intelligence` |
| Description | `Enterprise manufacturing data platform with governed pipeline, data quality checks, DuckDB warehouse, SQL smoke tests, and Streamlit production intelligence dashboard.` |
| Visibility | Public |
| Add README | Off |
| Add .gitignore | Off |
| Add license | Off |

The repository already includes `README.md`, `.gitignore`, and `LICENSE`, so keep GitHub's generated files off to avoid an extra initial commit.

Publish from the project root:

```powershell
git init
git add .
git commit -m "Build enterprise manufacturing data platform"
git branch -M main
git remote add origin https://github.com/<owner>/enterprise-manufacturing-data-platform-production-intelligence.git
git push -u origin main
```

## Streamlit Deployment

Streamlit Community Cloud configuration:

| Setting | Value |
|---|---|
| Repository | `enterprise-manufacturing-data-platform-production-intelligence` |
| Branch | `main` |
| Main file path | `streamlit_app/app.py` |
| Dependencies | `requirements.txt` |
| Secrets | Not required |

Live dashboard URL:

```text
https://enterprise-manufacturing-data-platform-appuction-intelligence.streamlit.app/
```

The Streamlit app can bootstrap dashboard outputs from `data/raw/ai4i2020.csv` when generated marts are not present in a fresh cloud environment.

## Folder Structure

```text
data/
  raw/       Source CSV, unchanged
  bronze/    Raw-preserving ingestion output
  silver/    Cleaned and engineered production observations
  gold/      Analytics marts and warehouse table inventory
src/
  ingestion/
  validation/
  transformation/
  loading/
  monitoring/
  utils/
sql/
  01_ddl/
  02_staging/
  03_marts/
  04_validation/
streamlit_app/
  app.py
  pages/
  assets/
docs/
  architecture.md
  data_dictionary.md
  data_quality_rules.md
  reviewer_brief.md
  runbook.md
.github/workflows/
  ci.yml
tests/
outputs/
  reports/
  warehouse/
  dashboard_screenshots/
notebooks/
  01_data_profiling.ipynb
  02_transformation_quality_audit.ipynb
  03_warehouse_mart_review.ipynb
orchestration/
  dags/
  flows/
scripts/
  run_pipeline.ps1
  run_pipeline.sh
  run_dashboard.ps1
  run_dashboard.sh
  run_sql_smoke_check.py
```

## Business Questions Supported

1. How reliable is the manufacturing data pipeline?
2. Did the latest pipeline run pass data quality checks?
3. How many records were ingested, transformed, and loaded?
4. What is the machine failure rate?
5. Which product types show higher failure rates?
6. Which failure modes occur most often?
7. Which operating condition bands are associated with higher failure risk?
8. Are warehouse tables reconciled with the source data?
9. Which gold marts are ready for downstream analytics?
10. How can the platform be extended to real IoT or MES data?

## Portfolio Value

This project demonstrates production-minded Data Engineering skills: medallion architecture, data contracts, validation strategy, warehouse modeling, SQL assets, batch orchestration, pipeline observability, dashboard delivery, testing, and careful communication of dataset limitations.
