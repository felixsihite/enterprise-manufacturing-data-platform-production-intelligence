from __future__ import annotations

from pathlib import Path
from typing import Any

import duckdb
import pandas as pd


def _fetch_single_int(connection: Any, query: str) -> int:
    row = connection.execute(query).fetchone()
    if row is None:
        raise RuntimeError(f"Warehouse query returned no rows: {query}")

    value = row[0]
    if value is None:
        raise RuntimeError(f"Warehouse query returned NULL: {query}")

    return int(value)


def load_tables_to_duckdb(
    warehouse_db_path: Path,
    tables: dict[str, pd.DataFrame],
    marts: dict[str, pd.DataFrame],
) -> pd.DataFrame:
    warehouse_db_path.parent.mkdir(parents=True, exist_ok=True)

    table_counts: list[dict[str, int | str]] = []
    with duckdb.connect(str(warehouse_db_path)) as connection:
        connection.execute("CREATE SCHEMA IF NOT EXISTS manufacturing")

        for table_name, frame in {**tables, **marts}.items():
            relation_name = f"manufacturing.{table_name}"
            connection.register("_incoming_frame", frame)
            connection.execute(f"CREATE OR REPLACE TABLE {relation_name} AS SELECT * FROM _incoming_frame")
            connection.unregister("_incoming_frame")
            row_count = _fetch_single_int(connection, f"SELECT COUNT(*) FROM {relation_name}")
            table_counts.append(
                {
                    "schema_name": "manufacturing",
                    "table_name": table_name,
                    "row_count": row_count,
                }
            )

        connection.execute(
            """
            CREATE OR REPLACE VIEW manufacturing.vw_platform_lineage AS
            SELECT 'raw_csv' AS source_layer, 'stg_ai4i_manufacturing_raw' AS target_table
            UNION ALL SELECT 'bronze', 'fact_machine_observation'
            UNION ALL SELECT 'silver', 'mart_production_overview'
            UNION ALL SELECT 'silver', 'mart_product_type_performance'
            UNION ALL SELECT 'silver', 'mart_failure_mode_analysis'
            UNION ALL SELECT 'silver', 'mart_sensor_condition_summary'
            UNION ALL SELECT 'silver', 'mart_operating_risk_profile'
            UNION ALL SELECT 'pipeline_metadata', 'mart_pipeline_health'
            UNION ALL SELECT 'validation_results', 'mart_data_quality_scorecard'
            """
        )

    return pd.DataFrame(table_counts).sort_values(["schema_name", "table_name"]).reset_index(drop=True)


def validate_warehouse_tables(warehouse_db_path: Path) -> pd.DataFrame:
    with duckdb.connect(str(warehouse_db_path), read_only=True) as connection:
        return connection.execute(
            """
            SELECT
                table_schema AS schema_name,
                table_name
            FROM information_schema.tables
            WHERE table_schema = 'manufacturing'
            ORDER BY table_name
            """
        ).fetchdf()