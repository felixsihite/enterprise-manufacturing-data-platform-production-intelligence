WITH checks AS (
    SELECT
        'fact_machine_observation_row_count' AS check_name,
        CASE WHEN COUNT(*) = 10000 THEN 'PASS' ELSE 'FAIL' END AS status,
        CAST(COUNT(*) AS VARCHAR) AS actual_value,
        'fact_machine_observation must reconcile to the AI4I source row count.' AS check_description
    FROM manufacturing.fact_machine_observation

    UNION ALL

    SELECT
        'mart_production_overview_reconciliation' AS check_name,
        CASE
            WHEN MAX(total_machine_observations) = (
                SELECT COUNT(*) FROM manufacturing.fact_machine_observation
            )
            THEN 'PASS'
            ELSE 'FAIL'
        END AS status,
        CAST(MAX(total_machine_observations) AS VARCHAR) AS actual_value,
        'Gold overview total must match the fact observation row count.' AS check_description
    FROM manufacturing.mart_production_overview

    UNION ALL

    SELECT
        'blocking_quality_checks' AS check_name,
        CASE WHEN SUM(is_blocking_failure) = 0 THEN 'PASS' ELSE 'FAIL' END AS status,
        CAST(SUM(is_blocking_failure) AS VARCHAR) AS actual_value,
        'No blocking data quality checks should fail in the latest validated run.' AS check_description
    FROM manufacturing.mart_data_quality_scorecard

    UNION ALL

    SELECT
        'pipeline_status' AS check_name,
        CASE WHEN MAX(pipeline_status) = 'success' THEN 'PASS' ELSE 'FAIL' END AS status,
        MAX(pipeline_status) AS actual_value,
        'Latest pipeline status should be success.' AS check_description
    FROM manufacturing.mart_pipeline_health

    UNION ALL

    SELECT
        'warehouse_table_inventory' AS check_name,
        CASE WHEN COUNT(*) >= 15 THEN 'PASS' ELSE 'FAIL' END AS status,
        CAST(COUNT(*) AS VARCHAR) AS actual_value,
        'Warehouse should expose staging, dimensions, facts, and gold marts.' AS check_description
    FROM information_schema.tables
    WHERE table_schema = 'manufacturing'
)
SELECT
    check_name,
    status,
    actual_value,
    check_description
FROM checks
ORDER BY check_name;
