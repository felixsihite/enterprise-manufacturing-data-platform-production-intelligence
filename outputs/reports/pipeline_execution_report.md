# Pipeline Execution Report

## Run Summary

| Metric | Value |
|---|---:|
| Pipeline run ID | RUN-20260709T100119Z |
| Status | success |
| Started at UTC | 2026-07-09T10:01:19+00:00 |
| Ended at UTC | 2026-07-09T10:01:20+00:00 |
| Duration seconds | 0.364 |
| Records ingested | 10,000 |
| Records processed | 10,000 |
| Records rejected | 0 |
| Data quality score | 100.00% |
| Blocking failed checks | 0 |
| Advisory warnings | 1 |
| Source-to-target reconciliation | pass |

## Warehouse Table Counts

| Table | Row Count |
|---|---:|
| manufacturing.dim_failure_mode | 5 |
| manufacturing.dim_ingestion_batch | 4 |
| manufacturing.dim_operating_condition_band | 124 |
| manufacturing.dim_product | 10,000 |
| manufacturing.dim_product_type | 3 |
| manufacturing.fact_data_quality_check | 39 |
| manufacturing.fact_machine_failure_event | 357 |
| manufacturing.fact_machine_observation | 10,000 |
| manufacturing.fact_pipeline_run | 1 |
| manufacturing.mart_data_quality_scorecard | 39 |
| manufacturing.mart_failure_mode_analysis | 5 |
| manufacturing.mart_ingestion_batch_history | 4 |
| manufacturing.mart_operating_risk_profile | 12 |
| manufacturing.mart_pipeline_health | 1 |
| manufacturing.mart_product_type_performance | 3 |
| manufacturing.mart_production_overview | 1 |
| manufacturing.mart_sensor_condition_summary | 4 |
| manufacturing.stg_ai4i_manufacturing_raw | 10,000 |

## Blocking Failures

| Layer | Check | Actual |
|---|---|---:|
| - | No blocking failures | - |

## Advisory Warnings

| Layer | Check | Actual |
|---|---|---:|
| raw | Failure-mode consistency audit | 27 advisory exceptions |
