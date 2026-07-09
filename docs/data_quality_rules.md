# Data Quality Rules

## Severity Model

| Severity | Meaning |
|---|---|
| BLOCKING | Core data contract. A failure marks the pipeline as failed. |
| ADVISORY | Important audit finding. It is logged and surfaced, but does not rewrite source data. |

## Raw Layer Rules

| Check | Severity | Expected |
|---|---|---|
| Row count | BLOCKING | 10,000 rows. |
| Column count | BLOCKING | 14 columns. |
| Schema | BLOCKING | Exact AI4I source schema. |
| Missing values | BLOCKING | Zero missing values. |
| Duplicate rows | BLOCKING | Zero duplicate rows. |
| UDI uniqueness | BLOCKING | Unique and non-null. |
| Product ID uniqueness | BLOCKING | Unique and non-null. |
| Type domain | BLOCKING | L, M, H only. |
| Numeric ranges | BLOCKING | Within documented operating ranges. |
| Binary flags | BLOCKING | 0 or 1 only. |
| Failure distribution | BLOCKING | Low failure-rate range expected from AI4I. |
| Failure-mode consistency | ADVISORY | Machine failure and failure-mode indicators should be audited for semantic alignment. |

## Silver Layer Rules

| Check | Severity | Expected |
|---|---|---|
| Row reconciliation | BLOCKING | Bronze row count equals silver row count. |
| Engineered columns | BLOCKING | Required engineered fields exist. |
| Engineered null audit | BLOCKING | No null engineered values. |
| Production record uniqueness | BLOCKING | Unique `production_record_id`. |
| Binary flags | BLOCKING | 0 or 1 only. |

## Gold Layer Rules

| Check | Severity | Expected |
|---|---|---|
| Mart availability | BLOCKING | Required gold marts are non-empty. |
| Overview reconciliation | BLOCKING | `mart_production_overview.total_machine_observations` equals silver row count. |

## Latest Run Result

| Metric | Value |
|---|---:|
| Total checks | 39 |
| Passed checks | 38 |
| Advisory warnings | 1 |
| Blocking failures | 0 |
| Data quality score | 100.00% |

The advisory warning is intentionally retained because the raw dataset contains semantic exceptions between `Machine failure` and the failure-mode flags. The platform keeps raw labels intact and records the exception in the quality scorecard.
