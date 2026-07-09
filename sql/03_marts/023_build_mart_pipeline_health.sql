CREATE OR REPLACE VIEW manufacturing.vw_mart_pipeline_health AS
SELECT
    pipeline_run_id,
    pipeline_status,
    started_at_utc,
    ended_at_utc,
    duration_seconds,
    total_records_ingested,
    records_processed,
    records_rejected,
    data_quality_score,
    failed_validation_count,
    advisory_warning_count,
    source_to_target_reconciliation,
    latest_successful_batch,
    data_freshness_status
FROM manufacturing.mart_pipeline_health;
