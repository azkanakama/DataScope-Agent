# Token consumption model

## Per-run envelope

| Agent                   | Tier            | Tokens / run |
| ----------------------- | --------------- | ------------ |
| dataset_profiler        | mimo-v2.5       | ~6k          |
| schema_validator        | mimo-v2.5       | ~5k          |
| missing_value_analyst   | mimo-v2.5       | ~5k          |
| anomaly_detector        | mimo-v2.5-pro   | ~6k          |
| distribution_analyst    | mimo-v2.5-pro   | ~6k          |
| insight_generator       | mimo-v2.5-pro   | ~6k          |
| data_quality_reporter   | mimo-v2.5-pro   | ~5k          |
| **Total**               |                 | **~39k**     |

## Analytics-team projection

- 720 runs / day at typical analytics-team cadence
  (morning pipeline triage + ad-hoc analyst work).
- ~28 M tokens / day
- ~840 M tokens / month per team
- 2 B+ tokens / month at the analytics-org scale.

## Why MiMo

- 1 M context lets the reporter agent condition on every prior agent's
  typed output without chunking.
- `mimo-v2.5` covers the read-heavy work (profile, schema, missing).
- `mimo-v2.5-pro` handles the reasoning steps (anomaly judgment,
  distribution narrative, insight grounding, scorecard synthesis).
