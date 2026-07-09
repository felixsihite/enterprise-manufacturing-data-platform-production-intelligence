from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd

from src.utils.io import write_csv, write_json


def write_gold_mart_csvs(marts: dict[str, pd.DataFrame], gold_dir: Path) -> None:
    gold_dir.mkdir(parents=True, exist_ok=True)
    for mart_name, frame in marts.items():
        write_csv(frame, gold_dir / f"{mart_name}.csv")


def write_data_quality_reports(
    validation_df: pd.DataFrame,
    csv_path: Path,
    json_path: Path,
) -> None:
    write_csv(validation_df, csv_path)
    write_json({"checks": validation_df.to_dict(orient="records")}, json_path)


def write_pipeline_summary(summary: dict[str, Any], path: Path) -> None:
    write_json(summary, path)


def write_markdown_report(
    summary: dict[str, Any],
    table_counts: pd.DataFrame,
    validation_df: pd.DataFrame,
    report_path: Path,
) -> None:
    report_path.parent.mkdir(parents=True, exist_ok=True)

    failed = validation_df[validation_df["status"] == "FAIL"]
    warnings = validation_df[validation_df["status"] == "WARN"]
    table_count_lines = "\n".join(
        f"| {row.schema_name}.{row.table_name} | {row.row_count:,} |"
        for row in table_counts.itertuples(index=False)
    )
    failed_lines = (
        "\n".join(
            f"| {row.layer} | {row.check_name} | {row.actual_value} |"
            for row in failed.itertuples(index=False)
        )
        if not failed.empty
        else "| - | No blocking failures | - |"
    )
    warning_lines = (
        "\n".join(
            f"| {row.layer} | {row.check_name} | {row.actual_value} |"
            for row in warnings.itertuples(index=False)
        )
        if not warnings.empty
        else "| - | No advisory warnings | - |"
    )

    content = f"""# Pipeline Execution Report

## Run Summary

| Metric | Value |
|---|---:|
| Pipeline run ID | {summary["pipeline_run_id"]} |
| Status | {summary["status"]} |
| Started at UTC | {summary["started_at_utc"]} |
| Ended at UTC | {summary["ended_at_utc"]} |
| Duration seconds | {summary["duration_seconds"]} |
| Records ingested | {summary["total_records_ingested"]:,} |
| Records processed | {summary["records_processed"]:,} |
| Records rejected | {summary["records_rejected"]:,} |
| Data quality score | {summary["data_quality_score"]:.2f}% |
| Blocking failed checks | {summary["failed_validation_count"]} |
| Advisory warnings | {summary["advisory_warning_count"]} |
| Source-to-target reconciliation | {summary["source_to_target_reconciliation"]} |

## Warehouse Table Counts

| Table | Row Count |
|---|---:|
{table_count_lines}

## Blocking Failures

| Layer | Check | Actual |
|---|---|---:|
{failed_lines}

## Advisory Warnings

| Layer | Check | Actual |
|---|---|---:|
{warning_lines}
"""
    report_path.write_text(content, encoding="utf-8")
