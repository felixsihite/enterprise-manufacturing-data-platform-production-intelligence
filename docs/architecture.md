# Architecture

## Purpose

The platform turns a raw manufacturing sensor CSV into governed data products for production intelligence and predictive maintenance readiness.

## Logical Design

```mermaid
flowchart TD
    raw["data/raw/ai4i2020.csv"] --> bronze["Bronze ingestion layer"]
    bronze --> validation["Data quality controls"]
    validation --> silver["Silver conformed observations"]
    silver --> gold["Gold marts"]
    gold --> warehouse["DuckDB manufacturing schema"]
    warehouse --> streamlit["Streamlit dashboard"]
    validation --> reports["Quality and pipeline reports"]
```

## Layer Responsibilities

| Layer | Responsibility | Output |
|---|---|---|
| Raw | Store original source file unchanged. | `data/raw/ai4i2020.csv` |
| Bronze | Preserve raw schema and add ingestion metadata. | `data/bronze/ai4i2020_bronze.csv` |
| Silver | Standardize fields, validate types, derive features and risk bands. | `data/silver/ai4i2020_silver.csv` |
| Gold | Create business-ready KPI marts and observability assets. | `data/gold/*.csv` |
| Warehouse | Serve dimensional and fact tables in DuckDB. | `outputs/warehouse/manufacturing_intelligence.duckdb` |
| Dashboard | Present operational and data quality intelligence. | `streamlit_app/` |

## Orchestration

The active orchestration is a Python runner in `src/pipeline.py`. It is intentionally explicit and portable because Airflow, Prefect, and dbt Core are not required to run this project locally.

Orchestration assets:

| Asset | Purpose |
|---|---|
| `src/pipeline.py` | Source-of-truth production runner. |
| `orchestration/flows/run_manufacturing_pipeline.py` | CLI-friendly flow wrapper for scheduled runners. |
| `orchestration/dags/manufacturing_data_platform_dag.py` | Optional Airflow DAG artifact when Airflow is installed. |
| `scripts/run_pipeline.ps1` | PowerShell operational runner. |
| `scripts/run_pipeline.sh` | Bash/Shell operational runner. |

Workflow:

1. Extract raw CSV.
2. Validate raw data contracts.
3. Load bronze layer with simulated batch IDs.
4. Transform to silver.
5. Validate silver contracts.
6. Build provisional gold marts.
7. Validate gold marts.
8. Build final marts and warehouse tables.
9. Write reports and logs.

## Incremental Loading Simulation

The dataset is a static single CSV with no real event timestamp. Incremental loading is simulated by UDI ranges using a batch size of 2,500 rows. This creates four deterministic ingestion batches while keeping the project honest about the dataset limitation.

## Warehouse Pattern

The DuckDB schema uses:

- Staging table for raw-preserved records.
- Product, product type, failure mode, operating condition, and ingestion batch dimensions.
- Machine observation, machine failure event, data quality check, and pipeline run facts.
- Gold marts for executive and operational analytics.

SQL assets are grouped and numbered by lifecycle:

| Prefix | Folder | Purpose |
|---|---|---|
| `001` | `sql/01_ddl/` | Warehouse schema contract. |
| `010` | `sql/02_staging/` | Staging and clean source views. |
| `020-024` | `sql/03_marts/` | Gold mart views. |
| `090` | `sql/04_validation/` | Warehouse smoke checks. |

## Design Principles

- Raw data is immutable.
- Transformations are deterministic.
- Data quality results are persisted.
- Advisory anomalies are surfaced, not hidden.
- Business marts reconcile to source row counts.
- Dashboard reads curated outputs only.
