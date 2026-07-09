from __future__ import annotations

import numpy as np
import pandas as pd

from src.config import COLUMN_RENAME_MAP, FAILURE_MODE_COLUMNS, PRODUCT_TYPE_DIMENSION


def _sequence_group(record_id: int) -> str:
    group_number = ((record_id - 1) // 1000) + 1
    start = ((group_number - 1) * 1000) + 1
    end = group_number * 1000
    return f"SEQ_{group_number:02d}_{start:05d}_{end:05d}"


def transform_to_silver(bronze_df: pd.DataFrame) -> pd.DataFrame:
    silver_df = bronze_df.rename(columns=COLUMN_RENAME_MAP).copy(deep=True)

    integer_columns = [
        "production_record_id",
        "rotational_speed_rpm",
        "tool_wear_min",
        "machine_failure_flag",
        "twf_flag",
        "hdf_flag",
        "pwf_flag",
        "osf_flag",
        "rnf_flag",
        "source_row_number",
    ]
    for column in integer_columns:
        silver_df[column] = silver_df[column].astype(int)

    numeric_columns = ["air_temperature_k", "process_temperature_k", "torque_nm"]
    for column in numeric_columns:
        silver_df[column] = silver_df[column].astype(float)

    silver_df["product_type_name"] = silver_df["product_quality_type"].map(
        {key: value["product_type_name"] for key, value in PRODUCT_TYPE_DIMENSION.items()}
    )
    silver_df["portfolio_segment"] = silver_df["product_quality_type"].map(
        {key: value["portfolio_segment"] for key, value in PRODUCT_TYPE_DIMENSION.items()}
    )

    silver_df["temperature_difference_k"] = (
        silver_df["process_temperature_k"] - silver_df["air_temperature_k"]
    ).round(3)
    silver_df["mechanical_power_w"] = (
        silver_df["torque_nm"] * silver_df["rotational_speed_rpm"] * (2 * np.pi / 60)
    ).round(3)
    silver_df["failure_mode_count"] = silver_df[FAILURE_MODE_COLUMNS].sum(axis=1).astype(int)
    silver_df["has_failure_mode_flag"] = (silver_df["failure_mode_count"] > 0).astype(int)

    silver_df["failure_consistency_status"] = np.select(
        [
            (silver_df["machine_failure_flag"] == 1) & (silver_df["failure_mode_count"] == 0),
            (silver_df["machine_failure_flag"] == 0) & (silver_df["failure_mode_count"] > 0),
        ],
        ["machine_failure_without_mode", "failure_mode_without_machine_failure"],
        default="aligned",
    )

    silver_df["thermal_stress_band"] = pd.cut(
        silver_df["temperature_difference_k"],
        bins=[-np.inf, 8.6, 10.5, np.inf],
        labels=["Low Delta Thermal Risk", "Nominal Thermal Band", "High Process Heat Band"],
        right=False,
    ).astype(str)
    silver_df["torque_band"] = pd.cut(
        silver_df["torque_nm"],
        bins=[-np.inf, 30, 50, np.inf],
        labels=["Low Torque", "Nominal Torque", "Elevated Torque"],
        right=False,
    ).astype(str)
    silver_df["speed_band"] = pd.cut(
        silver_df["rotational_speed_rpm"],
        bins=[-np.inf, 1380, 1800, np.inf],
        labels=["Low Speed", "Nominal Speed", "High Speed"],
        right=False,
    ).astype(str)
    silver_df["tool_wear_band"] = pd.cut(
        silver_df["tool_wear_min"],
        bins=[-np.inf, 80, 160, 200, np.inf],
        labels=["Fresh Tool", "Mid-life Tool", "Aged Tool", "Critical Wear"],
        right=False,
    ).astype(str)

    risk_score = (
        (silver_df["tool_wear_min"] >= 200).astype(int) * 2
        + (silver_df["rotational_speed_rpm"] < 1380).astype(int)
        + (silver_df["torque_nm"] >= 50).astype(int)
        + (silver_df["temperature_difference_k"] < 8.6).astype(int)
        + ((silver_df["mechanical_power_w"] < 3500) | (silver_df["mechanical_power_w"] > 9000)).astype(int)
        + (silver_df["failure_mode_count"] > 0).astype(int) * 2
    )
    silver_df["operating_risk_score"] = risk_score.astype(int)
    silver_df["operating_risk_band"] = pd.cut(
        silver_df["operating_risk_score"],
        bins=[-np.inf, 1, 3, 5, np.inf],
        labels=["Low Risk", "Moderate Risk", "Elevated Risk", "High Risk"],
        right=True,
    ).astype(str)

    silver_df["product_type_failure_rate"] = (
        silver_df.groupby("product_quality_type")["machine_failure_flag"].transform("mean").round(6)
    )
    silver_df["production_sequence_group"] = silver_df["production_record_id"].apply(_sequence_group)
    silver_df["dq_record_status"] = np.where(
        silver_df["failure_consistency_status"] == "aligned",
        "valid",
        "valid_with_advisory",
    )

    ordered_columns = [
        "production_record_id",
        "product_id",
        "product_quality_type",
        "product_type_name",
        "portfolio_segment",
        "air_temperature_k",
        "process_temperature_k",
        "temperature_difference_k",
        "rotational_speed_rpm",
        "torque_nm",
        "mechanical_power_w",
        "tool_wear_min",
        "machine_failure_flag",
        "twf_flag",
        "hdf_flag",
        "pwf_flag",
        "osf_flag",
        "rnf_flag",
        "failure_mode_count",
        "has_failure_mode_flag",
        "failure_consistency_status",
        "thermal_stress_band",
        "torque_band",
        "speed_band",
        "tool_wear_band",
        "operating_risk_score",
        "operating_risk_band",
        "product_type_failure_rate",
        "production_sequence_group",
        "ingestion_batch_id",
        "pipeline_run_id",
        "source_row_number",
        "source_file_name",
        "source_file_sha256",
        "ingestion_timestamp_utc",
        "dq_record_status",
    ]
    return silver_df[ordered_columns].sort_values("production_record_id").reset_index(drop=True)
