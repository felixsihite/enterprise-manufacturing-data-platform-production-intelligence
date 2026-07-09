# Data Dictionary

## Raw Source

| Column | Type | Description |
|---|---|---|
| UDI | Integer | Unique production record identifier. |
| Product ID | String | Unique product identifier. |
| Type | String | Product quality type: L, M, or H. |
| Air temperature [K] | Float | Air temperature in Kelvin. |
| Process temperature [K] | Float | Process temperature in Kelvin. |
| Rotational speed [rpm] | Integer | Rotational speed in revolutions per minute. |
| Torque [Nm] | Float | Torque in Newton meters. |
| Tool wear [min] | Integer | Tool wear duration in minutes. |
| Machine failure | Integer | Target flag for machine failure. |
| TWF | Integer | Tool wear failure indicator. |
| HDF | Integer | Heat dissipation failure indicator. |
| PWF | Integer | Power failure indicator. |
| OSF | Integer | Overstrain failure indicator. |
| RNF | Integer | Random failure indicator. |

## Bronze Metadata

| Column | Description |
|---|---|
| source_row_number | Original row position from the CSV. |
| source_file_name | Source file name. |
| source_file_sha256 | SHA-256 hash for source traceability. |
| ingestion_timestamp_utc | Timestamp when the row entered bronze. |
| pipeline_run_id | Pipeline execution identifier. |
| ingestion_batch_id | Simulated batch ID based on UDI range. |

## Silver Engineered Columns

| Column | Description |
|---|---|
| production_record_id | Standardized UDI identifier. |
| product_quality_type | Standardized product type. |
| product_type_name | Business label for L, M, or H. |
| portfolio_segment | Product portfolio segment label. |
| temperature_difference_k | Process temperature minus air temperature. |
| mechanical_power_w | Estimated mechanical power using torque and rotational speed. |
| failure_mode_count | Sum of TWF, HDF, PWF, OSF, and RNF flags. |
| has_failure_mode_flag | Binary indicator for at least one failure-mode flag. |
| failure_consistency_status | Alignment status between machine failure and failure modes. |
| thermal_stress_band | Engineered temperature delta band. |
| torque_band | Engineered torque band. |
| speed_band | Engineered speed band. |
| tool_wear_band | Engineered tool wear band. |
| operating_risk_score | Rule-based operating risk score. |
| operating_risk_band | Low, moderate, elevated, or high risk category. |
| product_type_failure_rate | Product type failure rate joined back to each row. |
| production_sequence_group | Deterministic UDI sequence bucket. |
| dq_record_status | `valid` or `valid_with_advisory`. |

## Gold Marts

| Mart | Purpose |
|---|---|
| mart_production_overview | One-row executive KPI summary. |
| mart_product_type_performance | Product type volume, failure rate, and sensor averages. |
| mart_failure_mode_analysis | Failure-mode frequency, rate, and linked failure counts. |
| mart_sensor_condition_summary | Risk-band sensor and failure profile. |
| mart_operating_risk_profile | Product type by operating risk mart. |
| mart_pipeline_health | Latest pipeline status and observability KPIs. |
| mart_data_quality_scorecard | Persisted validation check results. |
| mart_ingestion_batch_history | Simulated batch history and reconciliation. |

## Warehouse Tables

| Table | Grain |
|---|---|
| dim_product | One row per product ID. |
| dim_product_type | One row per product type. |
| dim_failure_mode | One row per failure-mode code. |
| dim_operating_condition_band | One row per unique operating condition band combination. |
| dim_ingestion_batch | One row per simulated ingestion batch. |
| fact_machine_observation | One row per production observation. |
| fact_machine_failure_event | One row per failure-target or failure-mode event. |
| fact_data_quality_check | One row per validation check. |
| fact_pipeline_run | One row per pipeline execution. |
