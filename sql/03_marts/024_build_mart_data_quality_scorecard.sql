CREATE OR REPLACE VIEW manufacturing.vw_mart_data_quality_scorecard AS
SELECT
    check_id,
    pipeline_run_id,
    layer,
    check_name,
    severity,
    status,
    expected_value,
    actual_value,
    failed_row_count,
    details,
    checked_at_utc,
    is_blocking_failure,
    is_advisory_warning
FROM manufacturing.mart_data_quality_scorecard
ORDER BY
    CASE severity
        WHEN 'BLOCKING' THEN 1
        WHEN 'ADVISORY' THEN 2
        ELSE 3
    END,
    layer,
    check_name;
