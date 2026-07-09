from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from src.config import (
    BATCH_SUMMARY_PATH,
    BRONZE_DATA_PATH,
    GOLD_DIR,
    LATEST_RUN_SUMMARY_PATH,
    LOG_DIR,
    PIPELINE_RUN_LOG_PATH,
    RAW_DATA_PATH,
    SILVER_DATA_PATH,
    WAREHOUSE_DB_PATH,
    DATA_QUALITY_REPORT_JSON_PATH,
    DATA_QUALITY_REPORT_PATH,
    ensure_project_directories,
)
from src.ingestion.bronze import build_bronze_layer, load_raw_csv
from src.loading.warehouse import load_tables_to_duckdb
from src.monitoring.reports import (
    write_data_quality_reports,
    write_gold_mart_csvs,
    write_markdown_report,
    write_pipeline_summary,
)
from src.transformation.gold import create_gold_marts, create_warehouse_tables
from src.transformation.silver import transform_to_silver
from src.utils.io import append_csv_row, write_csv
from src.utils.logging import build_logger
from src.validation.rules import (
    calculate_quality_summary,
    run_gold_validation,
    run_raw_validation,
    run_silver_validation,
    validation_results_to_frame,
)


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _run_id(now: datetime) -> str:
    return f"RUN-{now.strftime('%Y%m%dT%H%M%SZ')}"


def _iso(value: datetime) -> str:
    return value.isoformat(timespec="seconds")


def _base_summary(
    pipeline_run_id: str,
    started_at_utc: datetime,
    status: str,
    raw_count: int = 0,
    processed_count: int = 0,
) -> dict[str, Any]:
    return {
        "pipeline_run_id": pipeline_run_id,
        "status": status,
        "started_at_utc": _iso(started_at_utc),
        "ended_at_utc": "pending",
        "duration_seconds": 0.0,
        "total_records_ingested": raw_count,
        "records_processed": processed_count,
        "records_rejected": 0,
        "data_quality_score": 0.0,
        "failed_validation_count": 0,
        "advisory_warning_count": 0,
        "source_to_target_reconciliation": "pending",
        "warehouse_database": str(WAREHOUSE_DB_PATH),
    }


def run_pipeline(raw_path: Path = RAW_DATA_PATH) -> dict[str, Any]:
    ensure_project_directories()

    started = _utc_now()
    pipeline_run_id = _run_id(started)
    logger = build_logger("manufacturing_pipeline", LOG_DIR / f"{pipeline_run_id}.log")
    logger.info("Starting Enterprise Manufacturing Data Platform pipeline")

    summary = _base_summary(pipeline_run_id, started, "running")

    try:
        logger.info("Extracting raw CSV from %s", raw_path)
        raw_df = load_raw_csv(raw_path)
        raw_validation = run_raw_validation(raw_df, pipeline_run_id)

        logger.info("Building bronze layer with simulated batch ingestion")
        bronze_df, batch_summary = build_bronze_layer(raw_df, raw_path, pipeline_run_id)
        write_csv(bronze_df, BRONZE_DATA_PATH)
        write_csv(batch_summary, BATCH_SUMMARY_PATH)

        logger.info("Transforming bronze to silver")
        silver_df = transform_to_silver(bronze_df)
        write_csv(silver_df, SILVER_DATA_PATH)
        silver_validation = run_silver_validation(silver_df, bronze_df, pipeline_run_id)

        validation_so_far = raw_validation + silver_validation
        validation_so_far_df = validation_results_to_frame(validation_so_far)
        provisional_quality = calculate_quality_summary(validation_so_far)

        summary.update(
            {
                "total_records_ingested": len(raw_df),
                "records_processed": len(silver_df),
                "records_rejected": 0,
                "data_quality_score": provisional_quality["data_quality_score"],
                "failed_validation_count": provisional_quality["blocking_failed_count"],
                "advisory_warning_count": provisional_quality["advisory_warning_count"],
                "source_to_target_reconciliation": (
                    "pass" if len(raw_df) == len(bronze_df) == len(silver_df) else "fail"
                ),
            }
        )

        logger.info("Creating provisional gold marts for gold layer validation")
        provisional_marts = create_gold_marts(
            silver_df=silver_df,
            validation_df=validation_so_far_df,
            pipeline_run_summary=summary,
            batch_summary=batch_summary,
        )
        gold_validation = run_gold_validation(provisional_marts, silver_df, pipeline_run_id)

        all_validation_results = validation_so_far + gold_validation
        validation_df = validation_results_to_frame(all_validation_results)
        final_quality = calculate_quality_summary(all_validation_results)

        ended = _utc_now()
        summary.update(
            {
                "status": "success" if final_quality["overall_status"] == "PASS" else "failed",
                "ended_at_utc": _iso(ended),
                "duration_seconds": round((ended - started).total_seconds(), 3),
                "data_quality_score": final_quality["data_quality_score"],
                "failed_validation_count": final_quality["blocking_failed_count"],
                "advisory_warning_count": final_quality["advisory_warning_count"],
                "source_to_target_reconciliation": (
                    "pass" if len(raw_df) == len(bronze_df) == len(silver_df) else "fail"
                ),
            }
        )

        logger.info("Creating final gold marts and warehouse tables")
        final_marts = create_gold_marts(
            silver_df=silver_df,
            validation_df=validation_df,
            pipeline_run_summary=summary,
            batch_summary=batch_summary,
        )
        warehouse_tables = create_warehouse_tables(
            bronze_df=bronze_df,
            silver_df=silver_df,
            validation_df=validation_df,
            pipeline_run_summary=summary,
            batch_summary=batch_summary,
        )
        table_counts = load_tables_to_duckdb(WAREHOUSE_DB_PATH, warehouse_tables, final_marts)

        logger.info("Writing curated outputs and reports")
        write_gold_mart_csvs(final_marts, GOLD_DIR)
        write_data_quality_reports(
            validation_df,
            DATA_QUALITY_REPORT_PATH,
            DATA_QUALITY_REPORT_JSON_PATH,
        )
        write_pipeline_summary(summary, LATEST_RUN_SUMMARY_PATH)
        append_csv_row(summary, PIPELINE_RUN_LOG_PATH)
        write_csv(table_counts, GOLD_DIR / "warehouse_table_counts.csv")
        write_markdown_report(
            summary=summary,
            table_counts=table_counts,
            validation_df=validation_df,
            report_path=Path(DATA_QUALITY_REPORT_PATH).with_name("pipeline_execution_report.md"),
        )

        logger.info("Pipeline completed with status=%s", summary["status"])
        return summary

    except Exception as exc:
        ended = _utc_now()
        summary.update(
            {
                "status": "failed",
                "ended_at_utc": _iso(ended),
                "duration_seconds": round((ended - started).total_seconds(), 3),
                "failure_reason": str(exc),
            }
        )
        write_pipeline_summary(summary, LATEST_RUN_SUMMARY_PATH)
        append_csv_row(summary, PIPELINE_RUN_LOG_PATH)
        logger.exception("Pipeline failed")
        raise


def main() -> None:
    summary = run_pipeline()
    print(
        "Pipeline {pipeline_run_id} finished with status={status}, "
        "records_processed={records_processed}, data_quality_score={data_quality_score:.2f}%".format(
            **summary
        )
    )


if __name__ == "__main__":
    main()
