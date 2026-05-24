# Sample Data Quality Report — `retail_transactions_april_2026`

## Scorecard

| Section            | Score | Grade | Note |
| ------------------ | ----- | ----- | ---- |
| Completeness       | 99    | A     | 3 nulls across 600 cells. |
| Schema Conformance | 76    | C     | 2 violations (1 enum casing, 1 unexpected null). |
| Anomaly Health     | 49    | F     | 10 anomalies; one CRITICAL. |
| Documentation      | 88    | B     | Data dictionary present; value-encoding documented. |
| **Overall**        | **78** | **C** | Conformance and anomaly health are the dominant levers. |

## Headline

The dataset is operationally usable but should not be approved for
analytics until the segment-casing leak and the row-10013 anomaly are
resolved. The completeness and documentation grades suggest the
upstream pipeline understands what it is emitting; the conformance
grade suggests the validator is being skipped before publish.

## Recommended actions

1. Lower-case `segment` at ingestion.
2. Quarantine rows where `customer_id` is null.
3. Add a per-SKU z-score baseline so single-SKU clusters stop drowning
   the anomaly report.
4. Promote `discount_pct` empty-string handling to a typed null + a
   business default of 0.
