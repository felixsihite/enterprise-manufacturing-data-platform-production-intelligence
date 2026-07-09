# dbt Adaptation Notes

The active local implementation uses Python and DuckDB because dbt Core is not required for this repository to run. This folder is a professional migration scaffold for teams that want to promote the DuckDB warehouse objects into dbt-managed models.

## Current Contract

- Source schema: `manufacturing`
- Warehouse file: `outputs/warehouse/manufacturing_intelligence.duckdb`
- Source declaration: `dbt/models/sources.yml`
- Staging model examples: `fact_machine_observation.sql`, `fact_data_quality_check.sql`
- Mart example: `mart_product_type_performance.sql`
- Test example: `dbt/tests/assert_no_failed_quality_checks.sql`

## Expected dbt Profile

When dbt Core and a DuckDB adapter are installed, configure a profile named `enterprise_manufacturing_data_platform` that points to the generated DuckDB database.

```yaml
enterprise_manufacturing_data_platform:
  target: dev
  outputs:
    dev:
      type: duckdb
      path: outputs/warehouse/manufacturing_intelligence.duckdb
      schema: analytics
```

## Governance Notes

The Python pipeline remains the source of truth for ingestion, validation, and warehouse loading in this local portfolio implementation. dbt assets are included as a realistic extension path, not as a fake claim that dbt is already orchestrating the current run.
