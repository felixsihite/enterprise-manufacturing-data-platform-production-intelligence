from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

import pandas as pd

from src.config import FAILURE_MODE_DIMENSION, FAILURE_MODE_COLUMNS, PRODUCT_TYPE_DIMENSION


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _pct(numerator: float, denominator: float) -> float:
    if denominator == 0:
        return 0.0
    return round((numerator / denominator) * 100, 4)


def _pipeline_value(summary: dict[str, Any], key: str, default: Any) -> Any:
    value = summary.get(key, default)
    return default if value is None else value


def create_gold_marts(
    silver_df: pd.DataFrame,
    validation_df: pd.DataFrame,
    pipeline_run_summary: dict[str, Any],
    batch_summary: pd.DataFrame,
) -> dict[str, pd.DataFrame]:
    total_rows = len(silver_df)
    failure_count = int(silver_df["machine_failure_flag"].sum())
    generated_at_utc = _utc_now()

    mart_production_overview = pd.DataFrame(
        [
            {
                "pipeline_run_id": _pipeline_value(pipeline_run_summary, "pipeline_run_id", "pending"),
                "generated_at_utc": generated_at_utc,
                "total_machine_observations": total_rows,
                "machine_failure_count": failure_count,
                "machine_failure_rate_pct": _pct(failure_count, total_rows),
                "total_failure_mode_flags": int(silver_df["failure_mode_count"].sum()),
                "unique_products": int(silver_df["product_id"].nunique()),
                "product_type_count": int(silver_df["product_quality_type"].nunique()),
                "avg_air_temperature_k": round(float(silver_df["air_temperature_k"].mean()), 3),
                "avg_process_temperature_k": round(float(silver_df["process_temperature_k"].mean()), 3),
                "avg_rotational_speed_rpm": round(float(silver_df["rotational_speed_rpm"].mean()), 3),
                "avg_torque_nm": round(float(silver_df["torque_nm"].mean()), 3),
                "avg_tool_wear_min": round(float(silver_df["tool_wear_min"].mean()), 3),
                "high_operating_risk_count": int((silver_df["operating_risk_band"] == "High Risk").sum()),
                "advisory_record_count": int((silver_df["dq_record_status"] == "valid_with_advisory").sum()),
                "data_quality_score": float(_pipeline_value(pipeline_run_summary, "data_quality_score", 0.0)),
                "pipeline_status": str(_pipeline_value(pipeline_run_summary, "status", "pending")),
            }
        ]
    )

    mart_product_type_performance = (
        silver_df.groupby(["product_quality_type", "product_type_name", "portfolio_segment"], as_index=False)
        .agg(
            observations=("production_record_id", "count"),
            machine_failure_count=("machine_failure_flag", "sum"),
            avg_air_temperature_k=("air_temperature_k", "mean"),
            avg_process_temperature_k=("process_temperature_k", "mean"),
            avg_rotational_speed_rpm=("rotational_speed_rpm", "mean"),
            avg_torque_nm=("torque_nm", "mean"),
            avg_tool_wear_min=("tool_wear_min", "mean"),
            high_operating_risk_count=("operating_risk_band", lambda series: int((series == "High Risk").sum())),
            advisory_record_count=("dq_record_status", lambda series: int((series == "valid_with_advisory").sum())),
        )
        .sort_values("product_quality_type")
    )
    mart_product_type_performance["machine_failure_rate_pct"] = (
        mart_product_type_performance["machine_failure_count"]
        / mart_product_type_performance["observations"]
        * 100
    ).round(4)
    for column in [
        "avg_air_temperature_k",
        "avg_process_temperature_k",
        "avg_rotational_speed_rpm",
        "avg_torque_nm",
        "avg_tool_wear_min",
    ]:
        mart_product_type_performance[column] = mart_product_type_performance[column].round(3)

    failure_mode_rows: list[dict[str, Any]] = []
    for mode_code, metadata in FAILURE_MODE_DIMENSION.items():
        flag_column = metadata["flag_column"]
        mode_df = silver_df[silver_df[flag_column] == 1]
        mode_count = int(len(mode_df))
        failure_mode_rows.append(
            {
                "failure_mode_code": mode_code,
                "failure_mode_name": metadata["failure_mode_name"],
                "business_definition": metadata["business_definition"],
                "flag_column": flag_column,
                "failure_mode_count": mode_count,
                "failure_mode_rate_pct": _pct(mode_count, total_rows),
                "linked_machine_failure_count": int(mode_df["machine_failure_flag"].sum()),
                "avg_tool_wear_min": round(float(mode_df["tool_wear_min"].mean()), 3) if mode_count else 0.0,
                "avg_torque_nm": round(float(mode_df["torque_nm"].mean()), 3) if mode_count else 0.0,
                "avg_rotational_speed_rpm": round(float(mode_df["rotational_speed_rpm"].mean()), 3) if mode_count else 0.0,
            }
        )
    mart_failure_mode_analysis = pd.DataFrame(failure_mode_rows).sort_values(
        "failure_mode_count", ascending=False
    )

    mart_sensor_condition_summary = (
        silver_df.groupby("operating_risk_band", as_index=False)
        .agg(
            observations=("production_record_id", "count"),
            machine_failure_count=("machine_failure_flag", "sum"),
            avg_air_temperature_k=("air_temperature_k", "mean"),
            avg_process_temperature_k=("process_temperature_k", "mean"),
            avg_temperature_difference_k=("temperature_difference_k", "mean"),
            avg_rotational_speed_rpm=("rotational_speed_rpm", "mean"),
            avg_torque_nm=("torque_nm", "mean"),
            avg_tool_wear_min=("tool_wear_min", "mean"),
            twf_count=("twf_flag", "sum"),
            hdf_count=("hdf_flag", "sum"),
            pwf_count=("pwf_flag", "sum"),
            osf_count=("osf_flag", "sum"),
            rnf_count=("rnf_flag", "sum"),
        )
        .sort_values("operating_risk_band")
    )
    mart_sensor_condition_summary["machine_failure_rate_pct"] = (
        mart_sensor_condition_summary["machine_failure_count"]
        / mart_sensor_condition_summary["observations"]
        * 100
    ).round(4)
    numeric_summary_columns = [
        "avg_air_temperature_k",
        "avg_process_temperature_k",
        "avg_temperature_difference_k",
        "avg_rotational_speed_rpm",
        "avg_torque_nm",
        "avg_tool_wear_min",
    ]
    mart_sensor_condition_summary[numeric_summary_columns] = mart_sensor_condition_summary[
        numeric_summary_columns
    ].round(3)

    mart_operating_risk_profile = (
        silver_df.groupby(["product_quality_type", "operating_risk_band"], as_index=False)
        .agg(
            observations=("production_record_id", "count"),
            machine_failure_count=("machine_failure_flag", "sum"),
            failure_mode_flag_count=("failure_mode_count", "sum"),
            avg_operating_risk_score=("operating_risk_score", "mean"),
        )
        .sort_values(["product_quality_type", "operating_risk_band"])
    )
    mart_operating_risk_profile["machine_failure_rate_pct"] = (
        mart_operating_risk_profile["machine_failure_count"]
        / mart_operating_risk_profile["observations"]
        * 100
    ).round(4)
    mart_operating_risk_profile["avg_operating_risk_score"] = mart_operating_risk_profile[
        "avg_operating_risk_score"
    ].round(3)

    failed_checks = (
        int((validation_df["status"] == "FAIL").sum()) if "status" in validation_df.columns else 0
    )
    warning_checks = (
        int((validation_df["status"] == "WARN").sum()) if "status" in validation_df.columns else 0
    )
    mart_pipeline_health = pd.DataFrame(
        [
            {
                "pipeline_run_id": _pipeline_value(pipeline_run_summary, "pipeline_run_id", "pending"),
                "pipeline_status": str(_pipeline_value(pipeline_run_summary, "status", "pending")),
                "started_at_utc": str(_pipeline_value(pipeline_run_summary, "started_at_utc", "pending")),
                "ended_at_utc": str(_pipeline_value(pipeline_run_summary, "ended_at_utc", "pending")),
                "duration_seconds": float(_pipeline_value(pipeline_run_summary, "duration_seconds", 0.0)),
                "total_records_ingested": int(_pipeline_value(pipeline_run_summary, "total_records_ingested", total_rows)),
                "records_processed": int(_pipeline_value(pipeline_run_summary, "records_processed", total_rows)),
                "records_rejected": int(_pipeline_value(pipeline_run_summary, "records_rejected", 0)),
                "data_quality_score": float(_pipeline_value(pipeline_run_summary, "data_quality_score", 0.0)),
                "failed_validation_count": failed_checks,
                "advisory_warning_count": warning_checks,
                "source_to_target_reconciliation": str(
                    _pipeline_value(pipeline_run_summary, "source_to_target_reconciliation", "pending")
                ),
                "latest_successful_batch": str(batch_summary["ingestion_batch_id"].iloc[-1]),
                "data_freshness_status": "current_batch_loaded",
            }
        ]
    )

    mart_data_quality_scorecard = validation_df.copy(deep=True)
    if not mart_data_quality_scorecard.empty:
        mart_data_quality_scorecard["is_blocking_failure"] = (
            (mart_data_quality_scorecard["severity"] == "BLOCKING")
            & (mart_data_quality_scorecard["status"] == "FAIL")
        ).astype(int)
        mart_data_quality_scorecard["is_advisory_warning"] = (
            mart_data_quality_scorecard["status"] == "WARN"
        ).astype(int)

    mart_ingestion_batch_history = batch_summary.copy(deep=True)

    return {
        "mart_production_overview": mart_production_overview,
        "mart_product_type_performance": mart_product_type_performance,
        "mart_failure_mode_analysis": mart_failure_mode_analysis,
        "mart_sensor_condition_summary": mart_sensor_condition_summary,
        "mart_operating_risk_profile": mart_operating_risk_profile,
        "mart_pipeline_health": mart_pipeline_health,
        "mart_data_quality_scorecard": mart_data_quality_scorecard,
        "mart_ingestion_batch_history": mart_ingestion_batch_history,
    }


def create_warehouse_tables(
    bronze_df: pd.DataFrame,
    silver_df: pd.DataFrame,
    validation_df: pd.DataFrame,
    pipeline_run_summary: dict[str, Any],
    batch_summary: pd.DataFrame,
) -> dict[str, pd.DataFrame]:
    product_type_lookup = pd.DataFrame(
        [
            {
                "product_quality_type": product_type,
                "product_type_name": metadata["product_type_name"],
                "portfolio_segment": metadata["portfolio_segment"],
            }
            for product_type, metadata in PRODUCT_TYPE_DIMENSION.items()
        ]
    )
    product_type_metrics = (
        silver_df.groupby("product_quality_type", as_index=False)
        .agg(
            observations=("production_record_id", "count"),
            machine_failure_count=("machine_failure_flag", "sum"),
        )
    )
    dim_product_type = product_type_lookup.merge(product_type_metrics, on="product_quality_type", how="left")
    dim_product_type["machine_failure_rate_pct"] = (
        dim_product_type["machine_failure_count"] / dim_product_type["observations"] * 100
    ).round(4)

    dim_product = silver_df[
        [
            "product_id",
            "product_quality_type",
            "product_type_name",
            "portfolio_segment",
            "production_record_id",
            "production_sequence_group",
        ]
    ].copy(deep=True)
    dim_product["product_key"] = range(1, len(dim_product) + 1)
    dim_product = dim_product[
        [
            "product_key",
            "product_id",
            "product_quality_type",
            "product_type_name",
            "portfolio_segment",
            "production_record_id",
            "production_sequence_group",
        ]
    ]

    dim_failure_mode = pd.DataFrame(
        [
            {
                "failure_mode_code": code,
                "failure_mode_name": metadata["failure_mode_name"],
                "flag_column": metadata["flag_column"],
                "business_definition": metadata["business_definition"],
            }
            for code, metadata in FAILURE_MODE_DIMENSION.items()
        ]
    )

    dim_operating_condition_band = (
        silver_df[
            [
                "thermal_stress_band",
                "torque_band",
                "speed_band",
                "tool_wear_band",
                "operating_risk_band",
            ]
        ]
        .drop_duplicates()
        .sort_values(
            [
                "operating_risk_band",
                "thermal_stress_band",
                "torque_band",
                "speed_band",
                "tool_wear_band",
            ]
        )
        .reset_index(drop=True)
    )
    dim_operating_condition_band["operating_condition_band_key"] = (
        dim_operating_condition_band.index + 1
    )
    dim_operating_condition_band = dim_operating_condition_band[
        [
            "operating_condition_band_key",
            "thermal_stress_band",
            "torque_band",
            "speed_band",
            "tool_wear_band",
            "operating_risk_band",
        ]
    ]

    dim_ingestion_batch = batch_summary.copy(deep=True)

    fact_machine_observation = silver_df.copy(deep=True)
    fact_machine_observation["observation_key"] = range(1, len(fact_machine_observation) + 1)

    fact_machine_failure_event = silver_df[
        (silver_df["machine_failure_flag"] == 1) | (silver_df["failure_mode_count"] > 0)
    ][
        [
            "production_record_id",
            "product_id",
            "product_quality_type",
            "machine_failure_flag",
            *FAILURE_MODE_COLUMNS,
            "failure_mode_count",
            "failure_consistency_status",
            "operating_risk_band",
            "tool_wear_min",
            "torque_nm",
            "rotational_speed_rpm",
            "ingestion_batch_id",
            "pipeline_run_id",
        ]
    ].copy(deep=True)
    fact_machine_failure_event["failure_event_key"] = range(1, len(fact_machine_failure_event) + 1)
    fact_machine_failure_event = fact_machine_failure_event[
        ["failure_event_key", *[column for column in fact_machine_failure_event.columns if column != "failure_event_key"]]
    ]

    fact_pipeline_run = pd.DataFrame([pipeline_run_summary])

    return {
        "stg_ai4i_manufacturing_raw": bronze_df,
        "dim_product": dim_product,
        "dim_product_type": dim_product_type,
        "dim_failure_mode": dim_failure_mode,
        "dim_operating_condition_band": dim_operating_condition_band,
        "dim_ingestion_batch": dim_ingestion_batch,
        "fact_machine_observation": fact_machine_observation,
        "fact_machine_failure_event": fact_machine_failure_event,
        "fact_data_quality_check": validation_df,
        "fact_pipeline_run": fact_pipeline_run,
    }
