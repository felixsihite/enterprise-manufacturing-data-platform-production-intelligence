"""Data quality validation components.

The validation package provides blocking data contracts and advisory controls.
Blocking failures fail the pipeline, while advisory results remain visible in
the data quality scorecard without rewriting source truth.
"""

from __future__ import annotations

from src.validation.rules import (
    ValidationResult,
    calculate_quality_summary,
    run_gold_validation,
    run_raw_validation,
    run_silver_validation,
    validation_results_to_frame,
)

__all__ = [
    "ValidationResult",
    "calculate_quality_summary",
    "run_gold_validation",
    "run_raw_validation",
    "run_silver_validation",
    "validation_results_to_frame",
]
