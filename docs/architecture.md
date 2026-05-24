# Architecture

```
                 ┌────────────────────────────┐
                 │       orchestrator         │
                 └──────────────┬─────────────┘
                                │
                       ┌────────▼─────────┐
                       │ dataset profiler │  → DatasetProfile
                       └────────┬─────────┘
                                │
       ┌──────────────┬─────────┼─────────────┬───────────────┐
       ▼              ▼         ▼             ▼               ▼
  schema       missing-value  anomaly    distribution      (sequential
  validator    analyst        detector   analyst             reads)
       │              │         │             │
       └─────┬────────┴────┬────┴────┬────────┘
             │             │         │
             ▼             ▼         ▼
         ┌──────────────────────────┐
         │   insight generator      │
         └──────────────┬───────────┘
                        │
              ┌─────────▼──────────────┐
              │ data quality reporter  │  → A-F scorecard
              └────────────────────────┘
```

## Document hand-offs

- `DatasetProfile` — row count, per-column statistics + sampled values.
- `SchemaValidationReport` — typed `SchemaViolation[]` ordered by severity.
- `MissingReport` — column nulls, percentage, classified pattern, action.
- `AnomalyReport` — z-score / business-rule / duplicate-row anomalies.
- `DistributionReport` — categorical top-3 + numeric quartiles.
- `InsightMemo` — ranked insights with explicit grounding.
- `QualityScorecard` — A-F per section + overall.

## Concurrency

Stages 2-5 (schema / missing / anomaly / distribution) are independent
of each other and run after stage 1. The reference implementation runs
them sequentially for clarity; v0.2 will fan them out.
