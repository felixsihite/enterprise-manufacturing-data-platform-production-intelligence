CREATE SCHEMA IF NOT EXISTS manufacturing;

CREATE TABLE IF NOT EXISTS manufacturing.dim_product (
    product_key INTEGER,
    product_id VARCHAR,
    product_quality_type VARCHAR,
    product_type_name VARCHAR,
    portfolio_segment VARCHAR,
    production_record_id INTEGER,
    production_sequence_group VARCHAR
);

CREATE TABLE IF NOT EXISTS manufacturing.dim_product_type (
    product_quality_type VARCHAR,
    product_type_name VARCHAR,
    portfolio_segment VARCHAR,
    observations INTEGER,
    machine_failure_count INTEGER,
    machine_failure_rate_pct DOUBLE
);

CREATE TABLE IF NOT EXISTS manufacturing.dim_failure_mode (
    failure_mode_code VARCHAR,
    failure_mode_name VARCHAR,
    flag_column VARCHAR,
    business_definition VARCHAR
);

CREATE TABLE IF NOT EXISTS manufacturing.dim_operating_condition_band (
    operating_condition_band_key INTEGER,
    thermal_stress_band VARCHAR,
    torque_band VARCHAR,
    speed_band VARCHAR,
    tool_wear_band VARCHAR,
    operating_risk_band VARCHAR
);

CREATE TABLE IF NOT EXISTS manufacturing.dim_ingestion_batch (
    ingestion_batch_id VARCHAR,
    udi_min INTEGER,
    udi_max INTEGER,
    source_rows INTEGER,
    bronze_rows INTEGER,
    source_file_name VARCHAR,
    source_file_sha256 VARCHAR,
    ingestion_timestamp_utc VARCHAR,
    pipeline_run_id VARCHAR,
    batch_status VARCHAR,
    reconciliation_status VARCHAR
);

CREATE TABLE IF NOT EXISTS manufacturing.fact_machine_observation (
    observation_key INTEGER,
    production_record_id INTEGER,
    product_id VARCHAR,
    product_quality_type VARCHAR,
    air_temperature_k DOUBLE,
    process_temperature_k DOUBLE,
    temperature_difference_k DOUBLE,
    rotational_speed_rpm INTEGER,
    torque_nm DOUBLE,
    mechanical_power_w DOUBLE,
    tool_wear_min INTEGER,
    machine_failure_flag INTEGER,
    failure_mode_count INTEGER,
    operating_risk_score INTEGER,
    operating_risk_band VARCHAR,
    ingestion_batch_id VARCHAR,
    pipeline_run_id VARCHAR
);

CREATE TABLE IF NOT EXISTS manufacturing.fact_machine_failure_event (
    failure_event_key INTEGER,
    production_record_id INTEGER,
    product_id VARCHAR,
    product_quality_type VARCHAR,
    machine_failure_flag INTEGER,
    failure_mode_count INTEGER,
    failure_consistency_status VARCHAR,
    operating_risk_band VARCHAR,
    ingestion_batch_id VARCHAR,
    pipeline_run_id VARCHAR
);

CREATE TABLE IF NOT EXISTS manufacturing.fact_data_quality_check (
    check_id VARCHAR,
    pipeline_run_id VARCHAR,
    layer VARCHAR,
    check_name VARCHAR,
    severity VARCHAR,
    status VARCHAR,
    expected_value VARCHAR,
    actual_value VARCHAR,
    failed_row_count INTEGER,
    details VARCHAR,
    checked_at_utc VARCHAR
);

CREATE TABLE IF NOT EXISTS manufacturing.fact_pipeline_run (
    pipeline_run_id VARCHAR,
    status VARCHAR,
    started_at_utc VARCHAR,
    ended_at_utc VARCHAR,
    duration_seconds DOUBLE,
    total_records_ingested INTEGER,
    records_processed INTEGER,
    records_rejected INTEGER,
    data_quality_score DOUBLE,
    failed_validation_count INTEGER,
    advisory_warning_count INTEGER,
    source_to_target_reconciliation VARCHAR,
    warehouse_database VARCHAR
);
