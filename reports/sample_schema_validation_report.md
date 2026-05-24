# Sample Schema Validation Report

> Validator pass: 50 rows × 12 columns against `sample_schema.json`.

## Violations

| Severity | Rule                  | Column      | Detail |
| -------- | --------------------- | ----------- | ------ |
| HIGH     | unexpected_null       | customer_id | 2 null(s) in non-nullable column |
| HIGH     | enum_violation        | segment     | 1 value(s) outside `[retail, wholesale]` (sample: `Wholesale`) |

## Computed-column drift (`total`)

Validator recomputes `quantity * unit_price * (1 - discount_pct/100)`
with a 0.02 USD rounding tolerance and finds **0 drifted rows** — totals
are consistent with their components.

## Primary-key uniqueness

`order_id` carries 50 unique values across 50 rows. No duplicate
primary keys.

## Cross-column rule notes

- The validator does not yet enforce the business rule that wholesale
  rows must travel through the partner channel; the anomaly detector
  surfaces those instead.
