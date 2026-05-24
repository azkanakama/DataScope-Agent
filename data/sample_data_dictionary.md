# Data Dictionary — `retail_transactions_april_2026`

| Column         | Type    | Description |
| -------------- | ------- | ----------- |
| `order_id`     | integer | Monotonic order number, primary key. |
| `customer_id`  | string  | `C-NNNN`. Anonymous customer reference. |
| `order_date`   | date    | Date the order was placed (`YYYY-MM-DD`). |
| `channel`      | enum    | Sales channel: `web`, `store`, `partner`. |
| `sku`          | string  | `SKU-XX-NN`. Internal SKU code. |
| `category`     | enum    | `apparel`, `electronics`, `home`, `books`. |
| `quantity`     | integer | Units ordered. Expected 1-50 per order. |
| `unit_price`   | number  | Per-unit price in USD. |
| `discount_pct` | number  | 0-100. 0 means no discount. |
| `total`        | number  | Computed: `quantity * unit_price * (1 - discount_pct/100)`. Allow 0.01 rounding tolerance. |
| `country`      | enum    | ISO-3166-1 alpha-2 from the SEA five (`ID`, `SG`, `MY`, `VN`, `TH`). |
| `segment`      | enum    | `retail` or `wholesale`. |

## Business notes

- Wholesale orders default to a 15% discount and only ship through the
  partner channel.
- Electronics orders > 5 units are unusual and should be inspected;
  orders ≥ 10 are very likely data entry errors or test rows.
- The `total` column is derived. Hand-edited totals are a common
  upstream issue.

## Common upstream issues

- Customer-id entered as the email address (rare).
- `segment` arriving as Title-cased instead of lower-cased.
- `discount_pct` arriving as the empty string when no discount is
  applied (should be `0`).
- Duplicated rows from re-emitted Kafka events.
