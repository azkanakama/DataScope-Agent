# Sample Anomaly Report

> Anomaly detector pass: three families (z-score, business-rule,
> duplicate-row).

## Critical

| Row    | Detector       | Column     | Note |
| ------ | -------------- | ---------- | ---- |
| 10013  | business_rule  | quantity   | electronics quantity=12 (likely data-entry error or test row) |

## High

| Row    | Detector | Column   | Note |
| ------ | -------- | -------- | ---- |
| 10013  | zscore   | quantity | z=+6.03, value=12.0 |

## Medium

| Row     | Detector | Column     | Note |
| ------- | -------- | ---------- | ---- |
| 10005   | zscore   | unit_price | z=+2.50, value=599.00 |
| 10012   | zscore   | unit_price | z=+2.50, value=599.00 |
| 10026   | zscore   | unit_price | z=+2.50, value=599.00 |
| 10029   | zscore   | unit_price | z=+2.50, value=599.00 |
| 10043   | zscore   | unit_price | z=+2.50, value=599.00 |
| 10044   | zscore   | unit_price | z=+2.50, value=599.00 |

The `unit_price=599.00` cluster is the SKU-EL-78 line item; not a true
anomaly. Recommendation: split z-score detection per SKU once
`distribution_analyst` exposes per-SKU stats.

## Recommended next pass

- Quarantine row 10013 for human review.
- Retire the global-z-score on `unit_price` in favour of a per-SKU
  baseline.
- Promote the duplicate-row detector to its own flag column so
  downstream pipelines can opt-in to dedup vs raw.
