{{ config(materialized='view') }}

SELECT
    production_record_id,
    product_id,
    product_quality_type,
    product_type_name,
    portfolio_segment,
    air_temperature_k,
    process_temperature_k,
    temperature_difference_k,
    rotational_speed_rpm,
    torque_nm,
    mechanical_power_w,
    tool_wear_min,
    machine_failure_flag,
    twf_flag,
    hdf_flag,
    pwf_flag,
    osf_flag,
    rnf_flag,
    failure_mode_count,
    has_failure_mode_flag,
    operating_risk_score,
    operating_risk_band,
    ingestion_batch_id,
    pipeline_run_id
FROM {{ source('manufacturing', 'fact_machine_observation') }}
