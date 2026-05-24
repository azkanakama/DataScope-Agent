# Generated Data Quality Report — sample_dataset

## Overall: 78/100 (C)

Dataset sample_dataset: overall 78/100 (C). Conformance and anomaly health are the dominant levers.

## Section scores

- **Completeness** — 99/100 (A). 3 nulls across 600 cells.
- **Schema Conformance** — 76/100 (C). 2 violation(s).
- **Anomaly Health** — 49/100 (F). 10 anomaly record(s).
- **Documentation** — 88/100 (B). Data dictionary present; value-encoding semantics documented.

## Top insights
- (0.92) Channel mix is concentrated: 'web' carries 70% of rows.
- (0.84) ID accounts for 48% of orders; SEA distribution is uneven and warrants supply-side review.
- (0.88) Critical anomaly on row 10013: electronics quantity=12 (likely data entry error or test row)
- (0.81) customer_id is missing on 2 rows (4.0%) — pattern: systematic.
