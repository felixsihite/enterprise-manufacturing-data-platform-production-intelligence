{{ config(materialized='view') }}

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
    checked_at_utc
FROM {{ source('manufacturing', 'fact_data_quality_check') }}
