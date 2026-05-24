# Sample Insight Memo

> Memo style: concrete, grounded in the upstream agents. Each insight
> names the finding it points to.

## 1. Channel mix is concentrated (confidence 0.92)

`web` carries 70% of rows in April 2026. The `partner` channel only
fires for the wholesale segment — collapsing the channel × segment
table will give a cleaner picture for revenue planning.

> Grounding: `distribution.channel top-1 = ('web', 35)`

## 2. SEA distribution is uneven (confidence 0.84)

ID is 48% of orders; SG / MY / VN / TH split the remaining 52%
roughly evenly. If the supply chain uses uniform inventory across the
five countries, ID is under-stocked relative to demand share.

> Grounding: `distribution.country top = ID(24), SG(10), TH(6)`

## 3. Critical row in electronics (confidence 0.88)

Order 10013 has `quantity=12` for `SKU-EL-77`. Either a data entry
error or a test row in production. Quarantine until the SKU owner
confirms.

> Grounding: `anomaly_detector.business_rule fired on row 10013`

## 4. Customer-id missingness (confidence 0.81)

Two rows have null `customer_id` (4% of the sample). Both rows are
otherwise valid orders. Suggests a guest-checkout path that bypasses
customer assignment — verify with the upstream service owner.

> Grounding: `missing_value.customer_id.systematic`

## 5. Casing leak in segment (confidence 0.95)

One row has `Wholesale` (title-cased) instead of `wholesale`. This is
a typed-pipeline bug, not a data issue: lower-case at ingestion and
backfill the bad row.

> Grounding: `schema_validator.enum_violation column=segment`
