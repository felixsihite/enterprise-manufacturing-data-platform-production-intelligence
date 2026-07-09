from __future__ import annotations

from src.config import (
    BRONZE_DATA_PATH,
    DATA_QUALITY_REPORT_PATH,
    GOLD_DIR,
    LATEST_RUN_SUMMARY_PATH,
    SILVER_DATA_PATH,
    WAREHOUSE_DB_PATH,
)


def test_pipeline_completes_successfully(pipeline_summary: dict) -> None:
    assert pipeline_summary["status"] == "success"
    assert pipeline_summary["total_records_ingested"] == 10_000
    assert pipeline_summary["records_processed"] == 10_000
    assert pipeline_summary["records_rejected"] == 0
    assert pipeline_summary["data_quality_score"] == 100.0
    assert pipeline_summary["source_to_target_reconciliation"] == "pass"


def test_required_outputs_exist(pipeline_summary: dict) -> None:
    assert BRONZE_DATA_PATH.exists()
    assert SILVER_DATA_PATH.exists()
    assert DATA_QUALITY_REPORT_PATH.exists()
    assert LATEST_RUN_SUMMARY_PATH.exists()
    assert WAREHOUSE_DB_PATH.exists()
    assert (GOLD_DIR / "mart_production_overview.csv").exists()
    assert (GOLD_DIR / "mart_pipeline_health.csv").exists()
    assert (GOLD_DIR / "mart_data_quality_scorecard.csv").exists()
