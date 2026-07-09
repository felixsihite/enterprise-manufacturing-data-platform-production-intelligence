from __future__ import annotations

import pandas as pd

from src.config import DATA_QUALITY_REPORT_PATH


def test_no_blocking_quality_failures(pipeline_summary: dict) -> None:
    scorecard = pd.read_csv(DATA_QUALITY_REPORT_PATH)
    blocking_failures = scorecard[
        (scorecard["severity"] == "BLOCKING") & (scorecard["status"] == "FAIL")
    ]
    assert blocking_failures.empty


def test_advisory_consistency_audit_is_logged(pipeline_summary: dict) -> None:
    scorecard = pd.read_csv(DATA_QUALITY_REPORT_PATH)
    advisory = scorecard[scorecard["check_id"] == "RAW_FAILURE_MODE_CONSISTENCY"]
    assert len(advisory) == 1
    assert advisory.iloc[0]["status"] == "WARN"
    assert int(advisory.iloc[0]["failed_row_count"]) == 27
