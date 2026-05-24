# MiMo integration

DataScope Agent uses both MiMo tiers; the assignment matches the
reasoning depth of each agent.

## Tier mapping

- **mimo-v2.5**
  - dataset_profiler — column profiling + sampled values
  - schema_validator — declarative-schema enforcement
  - missing_value_analyst — pattern classification

- **mimo-v2.5-pro**
  - anomaly_detector — judgment over multiple detector families
  - distribution_analyst — distribution narrative
  - insight_generator — grounded business insights
  - data_quality_reporter — scorecard synthesis

## 1 M context

The data-quality reporter conditions on every prior agent's output
plus the dataset profile. With 1 M context, this fits in one call,
which means the scorecard reasoning is single-pass and consistent.

## Production posture

- Live mode pushes the per-column distributions and per-row anomaly
  candidates into the prompt rather than the raw CSV — this keeps the
  envelope small even on large datasets.
- For datasets exceeding 1 M rows, the profiler streams in chunks and
  emits a column-summary that the rest of the pipeline reads.
