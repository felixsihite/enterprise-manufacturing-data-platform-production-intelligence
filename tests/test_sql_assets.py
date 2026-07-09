from __future__ import annotations

from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_sql_assets_are_numbered_and_present() -> None:
    expected = [
        "sql/01_ddl/001_create_manufacturing_schema.sql",
        "sql/02_staging/010_build_stg_ai4i_clean.sql",
        "sql/03_marts/020_build_mart_production_overview.sql",
        "sql/03_marts/021_build_mart_product_type_performance.sql",
        "sql/03_marts/022_build_mart_failure_mode_analysis.sql",
        "sql/03_marts/023_build_mart_pipeline_health.sql",
        "sql/03_marts/024_build_mart_data_quality_scorecard.sql",
        "sql/04_validation/090_run_warehouse_smoke_checks.sql",
    ]
    for relative_path in expected:
        path = PROJECT_ROOT / relative_path
        assert path.exists(), f"Missing SQL asset: {relative_path}"
        assert path.stat().st_size > 200, f"SQL asset is too thin: {relative_path}"


def test_airflow_dag_artifact_is_documented() -> None:
    dag_path = PROJECT_ROOT / "orchestration" / "dags" / "manufacturing_data_platform_dag.py"
    text = dag_path.read_text(encoding="utf-8")
    assert "enterprise_manufacturing_data_platform" in text
    assert "python -m src.pipeline" in text
    assert "describe_dag_artifact" in text
