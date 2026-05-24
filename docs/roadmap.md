# Roadmap

## v0.2 — pipeline scale

- Parallel execution of stages 2-5.
- Stream the profiler for datasets > 1 M rows.
- Plug in `pyarrow` / `polars` for typed columnar reads when present.

## v0.3 — anomaly depth

- Per-SKU and per-segment z-score baselines (replace the global
  baseline that bunches single-SKU clusters).
- Time-series aware anomaly detection on `order_date`.
- Probabilistic duplicate detection with field-level fingerprinting.

## v0.4 — quality contract

- Quality contract DSL: declarative thresholds (`completeness >= 95`,
  `conformance >= 90`) that gate downstream consumers.
- Scorecard delta mode: compare two runs and flag what regressed.

## v0.5 — review surface

- Optional Notion / Confluence export so the scorecard lands in the
  team's existing data-quality dashboard.
- Slack digest of failures over a configurable threshold.
