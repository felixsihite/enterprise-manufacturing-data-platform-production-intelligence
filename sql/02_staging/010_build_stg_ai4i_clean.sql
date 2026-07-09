CREATE OR REPLACE VIEW manufacturing.vw_stg_ai4i_clean AS
SELECT
    production_record_id,
    product_id,
    product_quality_type,
    air_temperature_k,
    process_temperature_k,
    rotational_speed_rpm,
    torque_nm,
    tool_wear_min,
    machine_failure_flag,
    twf_flag,
    hdf_flag,
    pwf_flag,
    osf_flag,
    rnf_flag,
    ingestion_batch_id,
    pipeline_run_id
FROM manufacturing.fact_machine_observation;
