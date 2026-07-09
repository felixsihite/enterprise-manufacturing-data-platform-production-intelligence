from __future__ import annotations

import pandas as pd

from src.config import FAILURE_MODE_COLUMNS, SILVER_DATA_PATH


def test_silver_layer_has_required_engineered_fields(pipeline_summary: dict) -> None:
    silver = pd.read_csv(SILVER_DATA_PATH)
    required = {
        "temperature_difference_k",
        "mechanical_power_w",
        "failure_mode_count",
        "has_failure_mode_flag",
        "thermal_stress_band",
        "torque_band",
        "speed_band",
        "tool_wear_band",
        "operating_risk_band",
        "product_type_failure_rate",
        "production_sequence_group",
        "dq_record_status",
    }
    assert required.issubset(silver.columns)
    assert int(silver[list(required)].isna().sum().sum()) == 0


def test_failure_mode_count_matches_flags(pipeline_summary: dict) -> None:
    silver = pd.read_csv(SILVER_DATA_PATH)
    expected = silver[FAILURE_MODE_COLUMNS].sum(axis=1)
    assert (silver["failure_mode_count"] == expected).all()


def test_temperature_difference_is_derived_correctly(pipeline_summary: dict) -> None:
    silver = pd.read_csv(SILVER_DATA_PATH)
    sample = silver.iloc[0]
    expected = round(sample["process_temperature_k"] - sample["air_temperature_k"], 3)
    assert sample["temperature_difference_k"] == expected
