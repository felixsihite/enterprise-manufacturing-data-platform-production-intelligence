{{ config(materialized='table') }}

SELECT
    product_quality_type,
    product_type_name,
    portfolio_segment,
    COUNT(*) AS observations,
    SUM(machine_failure_flag) AS machine_failure_count,
    ROUND(100.0 * SUM(machine_failure_flag) / COUNT(*), 4) AS machine_failure_rate_pct,
    ROUND(AVG(air_temperature_k), 3) AS avg_air_temperature_k,
    ROUND(AVG(process_temperature_k), 3) AS avg_process_temperature_k,
    ROUND(AVG(rotational_speed_rpm), 3) AS avg_rotational_speed_rpm,
    ROUND(AVG(torque_nm), 3) AS avg_torque_nm,
    ROUND(AVG(tool_wear_min), 3) AS avg_tool_wear_min
FROM {{ ref('fact_machine_observation') }}
GROUP BY
    product_quality_type,
    product_type_name,
    portfolio_segment
