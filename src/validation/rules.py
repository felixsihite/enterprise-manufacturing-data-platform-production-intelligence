from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from typing import Mapping

import pandas as pd

from src.config import (
    EXPECTED_RAW_COLUMNS,
    FAILURE_MODE_COLUMNS,
    NUMERIC_RANGE_RULES,
    RAW_FLAG_COLUMNS,
    SILVER_FLAG_COLUMNS,
)


@dataclass(frozen=True)
class ValidationResult:
    check_id: str
    pipeline_run_id: str
    layer: str
    check_name: str
    severity: str
    status: str
    expected_value: str
    actual_value: str
    failed_row_count: int
    details: str
    checked_at_utc: str


def _checked_at() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _build_result(
    *,
    check_id: str,
    pipeline_run_id: str,
    layer: str,
    check_name: str,
    severity: str,
    passed: bool,
    expected_value: str,
    actual_value: str,
    failed_row_count: int = 0,
    details: str = "",
    warning: bool = False,
) -> ValidationResult:
    if warning:
        status = "WARN"
    else:
        status = "PASS" if passed else "FAIL"

    return ValidationResult(
        check_id=check_id,
        pipeline_run_id=pipeline_run_id,
        layer=layer,
        check_name=check_name,
        severity=severity,
        status=status,
        expected_value=expected_value,
        actual_value=actual_value,
        failed_row_count=int(failed_row_count),
        details=details,
        checked_at_utc=_checked_at(),
    )


def run_raw_validation(raw_df: pd.DataFrame, pipeline_run_id: str) -> list[ValidationResult]:
    results: list[ValidationResult] = []

    results.append(
        _build_result(
            check_id="RAW_ROW_COUNT",
            pipeline_run_id=pipeline_run_id,
            layer="raw",
            check_name="Raw row count validation",
            severity="BLOCKING",
            passed=len(raw_df) == 10_000,
            expected_value="10000",
            actual_value=str(len(raw_df)),
            failed_row_count=0 if len(raw_df) == 10_000 else abs(len(raw_df) - 10_000),
        )
    )

    results.append(
        _build_result(
            check_id="RAW_COLUMN_COUNT",
            pipeline_run_id=pipeline_run_id,
            layer="raw",
            check_name="Raw column count validation",
            severity="BLOCKING",
            passed=len(raw_df.columns) == len(EXPECTED_RAW_COLUMNS),
            expected_value=str(len(EXPECTED_RAW_COLUMNS)),
            actual_value=str(len(raw_df.columns)),
        )
    )

    schema_matches = list(raw_df.columns) == EXPECTED_RAW_COLUMNS
    results.append(
        _build_result(
            check_id="RAW_SCHEMA",
            pipeline_run_id=pipeline_run_id,
            layer="raw",
            check_name="Raw schema validation",
            severity="BLOCKING",
            passed=schema_matches,
            expected_value=", ".join(EXPECTED_RAW_COLUMNS),
            actual_value=", ".join(raw_df.columns),
            failed_row_count=0 if schema_matches else len(raw_df),
        )
    )

    missing_count = int(raw_df.isna().sum().sum())
    results.append(
        _build_result(
            check_id="RAW_MISSING_VALUES",
            pipeline_run_id=pipeline_run_id,
            layer="raw",
            check_name="Missing value audit",
            severity="BLOCKING",
            passed=missing_count == 0,
            expected_value="0 missing values",
            actual_value=str(missing_count),
            failed_row_count=missing_count,
        )
    )

    duplicate_count = int(raw_df.duplicated().sum())
    results.append(
        _build_result(
            check_id="RAW_DUPLICATE_ROWS",
            pipeline_run_id=pipeline_run_id,
            layer="raw",
            check_name="Duplicate row audit",
            severity="BLOCKING",
            passed=duplicate_count == 0,
            expected_value="0 duplicate rows",
            actual_value=str(duplicate_count),
            failed_row_count=duplicate_count,
        )
    )

    for column, check_id in [("UDI", "RAW_UDI_UNIQUE"), ("Product ID", "RAW_PRODUCT_ID_UNIQUE")]:
        nulls = int(raw_df[column].isna().sum())
        duplicates = int(raw_df[column].duplicated().sum())
        results.append(
            _build_result(
                check_id=check_id,
                pipeline_run_id=pipeline_run_id,
                layer="raw",
                check_name=f"{column} uniqueness and non-null check",
                severity="BLOCKING",
                passed=nulls == 0 and duplicates == 0,
                expected_value="non-null and unique",
                actual_value=f"nulls={nulls}; duplicate_keys={duplicates}",
                failed_row_count=nulls + duplicates,
            )
        )

    invalid_type_count = int((~raw_df["Type"].isin(["L", "M", "H"])).sum())
    results.append(
        _build_result(
            check_id="RAW_TYPE_DOMAIN",
            pipeline_run_id=pipeline_run_id,
            layer="raw",
            check_name="Product type category validation",
            severity="BLOCKING",
            passed=invalid_type_count == 0,
            expected_value="L, M, H",
            actual_value=", ".join(sorted(raw_df["Type"].unique())),
            failed_row_count=invalid_type_count,
        )
    )

    for column, (minimum, maximum) in NUMERIC_RANGE_RULES.items():
        invalid_count = int((~raw_df[column].between(minimum, maximum)).sum())
        results.append(
            _build_result(
                check_id=f"RAW_RANGE_{column.upper().replace(' ', '_').replace('[', '').replace(']', '')}",
                pipeline_run_id=pipeline_run_id,
                layer="raw",
                check_name=f"{column} numeric range validation",
                severity="BLOCKING",
                passed=invalid_count == 0,
                expected_value=f"{minimum} to {maximum}",
                actual_value=f"{raw_df[column].min()} to {raw_df[column].max()}",
                failed_row_count=invalid_count,
            )
        )

    for column in RAW_FLAG_COLUMNS:
        invalid_count = int((~raw_df[column].isin([0, 1])).sum())
        results.append(
            _build_result(
                check_id=f"RAW_BINARY_{column.upper().replace(' ', '_')}",
                pipeline_run_id=pipeline_run_id,
                layer="raw",
                check_name=f"{column} binary flag validation",
                severity="BLOCKING",
                passed=invalid_count == 0,
                expected_value="0 or 1",
                actual_value=", ".join(str(value) for value in sorted(raw_df[column].unique())),
                failed_row_count=invalid_count,
            )
        )

    failure_rate = raw_df["Machine failure"].mean()
    results.append(
        _build_result(
            check_id="RAW_FAILURE_DISTRIBUTION",
            pipeline_run_id=pipeline_run_id,
            layer="raw",
            check_name="Machine failure distribution check",
            severity="BLOCKING",
            passed=0.02 <= failure_rate <= 0.05,
            expected_value="2% to 5%",
            actual_value=f"{failure_rate:.4%}",
            failed_row_count=0,
            details="Expected range reflects the published AI4I low-failure distribution.",
        )
    )

    raw_failure_modes = [column.removesuffix("_flag").upper() for column in FAILURE_MODE_COLUMNS]
    mode_count = raw_df[raw_failure_modes].sum(axis=1)
    mismatch_count = int(
        (((raw_df["Machine failure"] == 1) & (mode_count == 0))
        | ((raw_df["Machine failure"] == 0) & (mode_count > 0))).sum()
    )
    results.append(
        _build_result(
            check_id="RAW_FAILURE_MODE_CONSISTENCY",
            pipeline_run_id=pipeline_run_id,
            layer="raw",
            check_name="Failure-mode consistency audit",
            severity="ADVISORY",
            passed=mismatch_count == 0,
            warning=mismatch_count > 0,
            expected_value="Machine failure aligned with at least one failure-mode flag",
            actual_value=f"{mismatch_count} advisory exceptions",
            failed_row_count=mismatch_count,
            details=(
                "Logged as advisory because the source dataset contains documented target and "
                "failure-mode indicators that should not be rewritten in raw."
            ),
        )
    )

    return results


def run_silver_validation(
    silver_df: pd.DataFrame,
    bronze_df: pd.DataFrame,
    pipeline_run_id: str,
) -> list[ValidationResult]:
    results: list[ValidationResult] = []

    row_count_matches = len(silver_df) == len(bronze_df)
    results.append(
        _build_result(
            check_id="SILVER_ROW_RECONCILIATION",
            pipeline_run_id=pipeline_run_id,
            layer="silver",
            check_name="Bronze to silver row count reconciliation",
            severity="BLOCKING",
            passed=row_count_matches,
            expected_value=str(len(bronze_df)),
            actual_value=str(len(silver_df)),
            failed_row_count=0 if row_count_matches else abs(len(silver_df) - len(bronze_df)),
        )
    )

    required_engineered_columns = [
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
    ]
    missing_columns = [column for column in required_engineered_columns if column not in silver_df.columns]
    results.append(
        _build_result(
            check_id="SILVER_ENGINEERED_COLUMNS",
            pipeline_run_id=pipeline_run_id,
            layer="silver",
            check_name="Required engineered column availability",
            severity="BLOCKING",
            passed=not missing_columns,
            expected_value=", ".join(required_engineered_columns),
            actual_value=", ".join(missing_columns) if missing_columns else "all required columns available",
            failed_row_count=len(silver_df) if missing_columns else 0,
        )
    )

    engineered_nulls = (
        int(silver_df[required_engineered_columns].isna().sum().sum()) if not missing_columns else len(silver_df)
    )
    results.append(
        _build_result(
            check_id="SILVER_ENGINEERED_NULLS",
            pipeline_run_id=pipeline_run_id,
            layer="silver",
            check_name="Engineered field null audit",
            severity="BLOCKING",
            passed=engineered_nulls == 0,
            expected_value="0 null engineered values",
            actual_value=str(engineered_nulls),
            failed_row_count=engineered_nulls,
        )
    )

    duplicate_record_count = int(silver_df["production_record_id"].duplicated().sum())
    results.append(
        _build_result(
            check_id="SILVER_RECORD_ID_UNIQUE",
            pipeline_run_id=pipeline_run_id,
            layer="silver",
            check_name="Silver production record uniqueness",
            severity="BLOCKING",
            passed=duplicate_record_count == 0,
            expected_value="unique production_record_id",
            actual_value=f"{duplicate_record_count} duplicate keys",
            failed_row_count=duplicate_record_count,
        )
    )

    for column in SILVER_FLAG_COLUMNS:
        invalid_count = int((~silver_df[column].isin([0, 1])).sum())
        results.append(
            _build_result(
                check_id=f"SILVER_BINARY_{column.upper()}",
                pipeline_run_id=pipeline_run_id,
                layer="silver",
                check_name=f"{column} binary flag validation",
                severity="BLOCKING",
                passed=invalid_count == 0,
                expected_value="0 or 1",
                actual_value=", ".join(str(value) for value in sorted(silver_df[column].unique())),
                failed_row_count=invalid_count,
            )
        )

    return results


def run_gold_validation(
    gold_marts: Mapping[str, pd.DataFrame],
    silver_df: pd.DataFrame,
    pipeline_run_id: str,
) -> list[ValidationResult]:
    results: list[ValidationResult] = []
    required_marts = [
        "mart_production_overview",
        "mart_product_type_performance",
        "mart_failure_mode_analysis",
        "mart_sensor_condition_summary",
        "mart_operating_risk_profile",
        "mart_pipeline_health",
        "mart_data_quality_scorecard",
    ]

    for mart_name in required_marts:
        row_count = len(gold_marts.get(mart_name, pd.DataFrame()))
        results.append(
            _build_result(
                check_id=f"GOLD_{mart_name.upper()}_AVAILABLE",
                pipeline_run_id=pipeline_run_id,
                layer="gold",
                check_name=f"{mart_name} availability check",
                severity="BLOCKING",
                passed=row_count > 0,
                expected_value="non-empty mart",
                actual_value=f"{row_count} rows",
                failed_row_count=0 if row_count > 0 else 1,
            )
        )

    overview = gold_marts.get("mart_production_overview", pd.DataFrame())
    if not overview.empty and "total_machine_observations" in overview.columns:
        overview_count = int(overview["total_machine_observations"].iloc[0])
    else:
        overview_count = -1

    results.append(
        _build_result(
            check_id="GOLD_SOURCE_TO_OVERVIEW_RECONCILIATION",
            pipeline_run_id=pipeline_run_id,
            layer="gold",
            check_name="Silver to production overview row reconciliation",
            severity="BLOCKING",
            passed=overview_count == len(silver_df),
            expected_value=str(len(silver_df)),
            actual_value=str(overview_count),
            failed_row_count=0 if overview_count == len(silver_df) else 1,
        )
    )

    return results


def validation_results_to_frame(results: list[ValidationResult]) -> pd.DataFrame:
    return pd.DataFrame([asdict(result) for result in results])


def calculate_quality_summary(results: list[ValidationResult]) -> dict[str, float | int | str]:
    frame = validation_results_to_frame(results)
    if frame.empty:
        return {
            "overall_status": "UNKNOWN",
            "blocking_check_count": 0,
            "blocking_pass_count": 0,
            "blocking_failed_count": 0,
            "advisory_warning_count": 0,
            "data_quality_score": 0.0,
        }

    blocking = frame[frame["severity"] == "BLOCKING"]
    blocking_count = len(blocking)
    blocking_failed_count = int((blocking["status"] == "FAIL").sum())
    blocking_pass_count = int((blocking["status"] == "PASS").sum())
    advisory_warning_count = int((frame["status"] == "WARN").sum())
    score = round((blocking_pass_count / blocking_count) * 100, 2) if blocking_count else 0.0

    return {
        "overall_status": "PASS" if blocking_failed_count == 0 else "FAIL",
        "blocking_check_count": int(blocking_count),
        "blocking_pass_count": blocking_pass_count,
        "blocking_failed_count": blocking_failed_count,
        "advisory_warning_count": advisory_warning_count,
        "data_quality_score": score,
    }
