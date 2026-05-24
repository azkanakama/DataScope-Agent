# Sample Dataset Profile — `retail_transactions_april_2026`

> Profiler pass: 50 rows · 12 columns · April 2026 sample.
> Inferred types are honest about the source: `discount_pct` is
> integer-only because the empty-string coding masks the float type.

## Column profile

| Column         | Type     | Non-null | Nulls | Stats |
| -------------- | -------- | -------- | ----- | ----- |
| order_id       | integer  | 50/50    | 0     | min=10001 max=10050 mean=10025.50 |
| customer_id    | string   | 48/50    | 2     | unique=8 (high re-purchase rate) |
| order_date     | date     | 50/50    | 0     | unique=25 |
| channel        | string   | 50/50    | 0     | unique=3 |
| sku            | string   | 50/50    | 0     | unique=8 |
| category       | string   | 50/50    | 0     | unique=4 |
| quantity       | integer  | 50/50    | 0     | min=1 max=12 mean=1.66 |
| unit_price     | number   | 50/50    | 0     | min=18.00 max=599.00 mean=140.57 |
| discount_pct   | integer  | 49/50    | 1     | min=0 max=15 mean=2.55 |
| total          | number   | 50/50    | 0     | min=18.00 max=2388.00 mean=196.45 |
| country        | string   | 50/50    | 0     | unique=5 |
| segment        | string   | 50/50    | 0     | unique=3 — should be 2 |

## Decile boundaries

| Column      | p25    | p50    | p75    | IQR    |
| ----------- | ------ | ------ | ------ | ------ |
| quantity    | 1.00   | 1.00   | 2.00   | 1.00   |
| unit_price  | 29.50  | 49.00  | 199.00 | 169.50 |
| discount_pct| 0.00   | 0.00   | 0.00   | 0.00   |
| total       | 49.00  | 59.00  | 199.00 | 150.00 |

## Notes for downstream agents

- `discount_pct` p50 = p75 = 0 → discount usage is rare; the mean is
  pulled by a small wholesale tail.
- `quantity` IQR = 1 → most orders are single-unit; outliers above
  z=2.5 deserve direct inspection.
- `segment` cardinality is 3 instead of the expected 2 → casing leak.
