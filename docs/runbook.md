# Runbook

This runbook is the operational guide for running the Enterprise Manufacturing Data Platform locally with the project technology stack: Python, SQL, Pandas, NumPy, Bash/Shell, Streamlit, Git, and Jupyter Notebook.

## 1. Environment

Required Python version:

```text
3.13.1
```

The version contract is stored in `pyproject.toml` under `requires-python`. A separate `.python-version` file is intentionally not used because this project keeps runtime metadata in one central Python project configuration.

Install dependencies:

```powershell
pip install -r requirements.txt
```

Check runtime:

```powershell
python --version
python -c "import pandas, numpy, duckdb, streamlit, plotly; print('runtime ok')"
```

## 2. Run the Data Platform Pipeline

Direct Python command:

```powershell
python -m src.pipeline
```

PowerShell runner:

```powershell
.\scripts\run_pipeline.ps1
.\scripts\run_pipeline.ps1 -RunTests -SqlSmokeCheck
```

Bash/Shell runner for Git Bash, WSL, macOS, or Linux:

```bash
bash scripts/run_pipeline.sh
RUN_TESTS=1 SQL_SMOKE_CHECK=1 bash scripts/run_pipeline.sh
```

PowerShell calling Bash, when Git Bash or WSL `bash` is available in PATH:

```powershell
$env:RUN_TESTS = "1"
$env:SQL_SMOKE_CHECK = "1"
bash scripts/run_pipeline.sh
Remove-Item Env:\RUN_TESTS -ErrorAction SilentlyContinue
Remove-Item Env:\SQL_SMOKE_CHECK -ErrorAction SilentlyContinue
```

Use the PowerShell runner on native Windows terminals. Bash-style inline environment assignment is intended for Git Bash, WSL, macOS, or Linux shells. If `bash` is not recognized in PowerShell, use the `.ps1` helper or install Git Bash/WSL first.

Expected successful summary:

```text
status=success
records_processed=10000
data_quality_score=100.00%
source_to_target_reconciliation=pass
```

## 3. Run SQL Warehouse Smoke Checks

The DuckDB warehouse is generated at:

```text
outputs/warehouse/manufacturing_intelligence.duckdb
```

Run the SQL smoke-check wrapper:

```powershell
python scripts/run_sql_smoke_check.py
```

SQL asset:

```text
sql/04_validation/090_run_warehouse_smoke_checks.sql
```

Expected status for each SQL validation:

```text
PASS
```

## 4. Run Automated Tests

```powershell
pytest
```

The tests validate pipeline execution, data quality contracts, transformation logic, warehouse integrity, SQL asset availability, dashboard evidence, and notebook validity.

## 5. Run Streamlit Dashboard

Direct command:

```powershell
streamlit run streamlit_app/app.py --server.port 8501
```

If port `8501` is already active, open the existing dashboard, stop the running Streamlit process, or choose another port such as `8502`.

PowerShell runner:

```powershell
.\scripts\run_dashboard.ps1 -Port 8501
```

Bash/Shell runner for Git Bash, WSL, macOS, or Linux:

```bash
STREAMLIT_PORT=8501 bash scripts/run_dashboard.sh
```

PowerShell calling Bash, when Git Bash or WSL `bash` is available in PATH:

```powershell
$env:STREAMLIT_PORT = "8501"
bash scripts/run_dashboard.sh
Remove-Item Env:\STREAMLIT_PORT -ErrorAction SilentlyContinue
```

On PowerShell, use the `.ps1` runner. If the selected port already has a running Streamlit endpoint, the dashboard helper prints the active URL and exits successfully.

Default local URL:

```text
http://localhost:8501
```

Dashboard pages:

- Pipeline Health Overview
- Data Quality Monitoring
- Manufacturing Production Intelligence
- Failure Mode Intelligence
- Data Warehouse & Lineage

## 6. Jupyter Notebook Review

Open notebooks after running the pipeline:

```powershell
jupyter notebook notebooks
```

Notebook sequence:

| Notebook | Purpose |
|---|---|
| `01_data_profiling.ipynb` | Raw source profiling and limitations. |
| `02_transformation_quality_audit.ipynb` | Silver feature and quality audit. |
| `03_warehouse_mart_review.ipynb` | DuckDB warehouse and mart review. |

## 7. Git Workflow

Recommended local review before publishing:

```bash
git status
git diff --stat
git add README.md docs src sql streamlit_app orchestration scripts tests notebooks outputs/dashboard_screenshots outputs/reports
git commit -m "Build enterprise manufacturing data platform portfolio"
```

Runtime logs and DuckDB database files are generated locally and intentionally not required for a clean Git portfolio review.

## 8. Streamlit Cloud Deployment

Use Streamlit Community Cloud after the repository has been pushed to GitHub:

| Setting | Value |
|---|---|
| Repository | `enterprise-manufacturing-data-platform-production-intelligence` |
| Branch | `main` |
| Main file path | `streamlit_app/app.py` |
| Dependencies | `requirements.txt` |
| Secrets | Not required |

After deployment, copy the `streamlit.app` URL and place it in the `Live dashboard URL` section of `README.md`.

## 9. Primary Outputs

| Output | Location |
|---|---|
| Bronze data | `data/bronze/ai4i2020_bronze.csv` |
| Silver data | `data/silver/ai4i2020_silver.csv` |
| Gold marts | `data/gold/*.csv` |
| DuckDB warehouse | `outputs/warehouse/manufacturing_intelligence.duckdb` |
| Quality report | `outputs/reports/data_quality_report.csv` |
| Pipeline report | `outputs/reports/pipeline_execution_report.md` |
| Dashboard screenshots | `outputs/dashboard_screenshots/*.png` |
| Pipeline logs | `logs/*.log` and `logs/pipeline_runs.csv` |

## 10. Troubleshooting

| Symptom | Action |
|---|---|
| Dashboard says outputs are unavailable | Run `python -m src.pipeline` from the project root. |
| DuckDB file is locked | Close Streamlit, notebooks, or any DuckDB connection, then rerun. |
| SQL smoke check cannot find warehouse | Run the pipeline first. |
| Tests fail after manual data edits | Restore the raw dataset contract or update validation rules intentionally. |
| Missing dependency | Reinstall with `pip install -r requirements.txt`. |
| Streamlit opens on a busy port | Open the active dashboard, or use `.\scripts\run_dashboard.ps1 -Port 8502`. |
| `RUN_TESTS=1` is not recognized in PowerShell | Use `.\scripts\run_pipeline.ps1 -RunTests -SqlSmokeCheck`, or run the Bash command inside Git Bash/WSL/macOS/Linux. |
| `STREAMLIT_PORT=8501` is not recognized in PowerShell | Use `.\scripts\run_dashboard.ps1 -Port 8501`, or run the Bash command inside Git Bash/WSL/macOS/Linux. |

## 11. Enterprise Extension Path

For a real deployment, add real machine timestamps, plant IDs, line IDs, machine IDs, operator IDs, MES/ERP tables, maintenance work orders, CI/CD test execution, cloud object storage, and streaming ingestion only when actual event data exists.
