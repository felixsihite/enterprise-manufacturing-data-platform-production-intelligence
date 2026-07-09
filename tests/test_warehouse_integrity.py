from __future__ import annotations

from typing import Any

import duckdb

from src.config import WAREHOUSE_DB_PATH


def _fetch_single_int(connection: Any, query: str) -> int:
    row = connection.execute(query).fetchone()
    if row is None:
        raise AssertionError(f"Query returned no rows: {query}")

    value = row[0]
    if value is None:
        raise AssertionError(f"Query returned NULL: {query}")

    return int(value)


def test_warehouse_tables_are_loaded(pipeline_summary: dict) -> None:
    with duckdb.connect(str(WAREHOUSE_DB_PATH), read_only=True) as connection:
        tables = connection.execute(
            """
            SELECT table_name
            FROM information_schema.tables
            WHERE table_schema = 'manufacturing'
            """
        ).fetchdf()["table_name"].tolist()

    required = {
        "fact_machine_observation",
        "fact_machine_failure_event",
        "fact_data_quality_check",
        "fact_pipeline_run",
        "mart_production_overview",
        "mart_product_type_performance",
        "mart_failure_mode_analysis",
        "mart_pipeline_health",
    }
    assert required.issubset(set(tables))


def test_mart_overview_reconciles_to_fact_rows(pipeline_summary: dict) -> None:
    with duckdb.connect(str(WAREHOUSE_DB_PATH), read_only=True) as connection:
        fact_count = _fetch_single_int(
            connection,
            "SELECT COUNT(*) FROM manufacturing.fact_machine_observation",
        )
        overview_count = _fetch_single_int(
            connection,
            "SELECT total_machine_observations FROM manufacturing.mart_production_overview",
        )

    assert fact_count == 10_000
    assert overview_count == fact_count