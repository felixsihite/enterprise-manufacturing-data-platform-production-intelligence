CREATE OR REPLACE VIEW manufacturing.vw_mart_failure_mode_analysis AS
SELECT
    failure_mode_code,
    failure_mode_name,
    business_definition,
    flag_column,
    failure_mode_count,
    failure_mode_rate_pct,
    linked_machine_failure_count,
    avg_tool_wear_min,
    avg_torque_nm,
    avg_rotational_speed_rpm
FROM manufacturing.mart_failure_mode_analysis
ORDER BY failure_mode_count DESC;
