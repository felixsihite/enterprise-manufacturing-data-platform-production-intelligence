CREATE OR REPLACE VIEW manufacturing.vw_mart_product_type_performance AS
SELECT
    product_quality_type,
    product_type_name,
    portfolio_segment,
    observations,
    machine_failure_count,
    machine_failure_rate_pct,
    high_operating_risk_count,
    advisory_record_count,
    avg_air_temperature_k,
    avg_process_temperature_k,
    avg_rotational_speed_rpm,
    avg_torque_nm,
    avg_tool_wear_min
FROM manufacturing.mart_product_type_performance
ORDER BY product_quality_type;
