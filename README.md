# DataScope Agent

![status](https://img.shields.io/badge/status-public%20demo-blue)
![mode](https://img.shields.io/badge/mode-terminal--first-success)
![python](https://img.shields.io/badge/python-3.10%2B-3776AB)
![mimo](https://img.shields.io/badge/MiMo-v2.5%20%7C%20v2.5%20pro-orange)

> A MiMo-powered terminal-first multi-agent dataset intelligence and
> data-quality system. Profiles tabular datasets, validates them
> against a schema, classifies missingness, detects anomalies,
> summarises distributions, and emits an A-F data-quality scorecard.

---

## Project overview

DataScope Agent is built for analysts and data teams who receive
datasets they did not produce — vendor exports, partner dumps, internal
pipelines that need a triage pass before they hit analytics. Each
finding is grounded in the column or row that produced it. Each
insight names the upstream finding it points to.

## Core problem

Analysts and data teams often receive messy datasets with missing
values, schema drift, outliers, duplicate rows, inconsistent
categories, and unclear business meaning. Resolving these by hand is
slow and inconsistent across teams.

DataScope Agent turns raw tabular data into clean profiling reports,
typed schema violations, anomaly evidence, and an executive-style
quality scorecard.

## Why MiMo

- **mimo-v2.5** for high-volume profiling work (per-column profile,
  declarative-schema validation, missingness classification).
- **mimo-v2.5-pro** for reasoning-heavy stages (anomaly judgment,
  distribution narrative, insight grounding, scorecard synthesis).
- **1 M context** lets the data-quality reporter condition on every
  prior agent's typed output in one call.

## Multi-agent pipeline

```
dataset profiler
    ├─► schema validator
    ├─► missing-value analyst   ─► insight generator ─► data quality reporter
    ├─► anomaly detector
    └─► distribution analyst
```

| Agent                  | Tier            | Output                                     |
| ---------------------- | --------------- | ------------------------------------------ |
| Dataset Profiler       | mimo-v2.5       | row × column profile + samples             |
| Schema Validator       | mimo-v2.5       | typed `SchemaViolation[]`                  |
| Missing Value Analyst  | mimo-v2.5       | classified missingness + actions           |
| Anomaly Detector       | mimo-v2.5-pro   | z-score / business-rule / duplicate hits   |
| Distribution Analyst   | mimo-v2.5-pro   | categorical top-3 + quartiles              |
| Insight Generator      | mimo-v2.5-pro   | grounded insights with confidence          |
| Data Quality Reporter  | mimo-v2.5-pro   | A-F scorecard + executive headline         |
| Token Tracker          | local           | per-agent / per-model usage                |

## Terminal demo

```
$ python3 main.py

┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ DataScope Agent · dataset intelligence pipeline                ┃
┃ mode: mock      dataset: sample_dataset.csv                    ┃
┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛

→ stage 1   dataset profiler
   rows: 50    columns: 12
+--------------+---------+----------+-------+-----------------------------------+
| column       | type    | non-null | nulls | stats                             |
+--------------+---------+----------+-------+-----------------------------------+
| order_id     | integer | 50/50    | 0     | min=10001 max=10050 mean=10025.50 |
| customer_id  | string  | 48/50    | 2     | unique=8                          |
...

→ stage 7   data quality reporter
+--------------------+-------+-------+
| section            | score | grade |
+--------------------+-------+-------+
| Completeness       | 99    | A     |
| Schema Conformance | 76    | C     |
| Anomaly Health     | 49    | F     |
| Documentation      | 88    | B     |
| OVERALL            | 78    | C     |
+--------------------+-------+-------+
   overall grade: C
```

## Token consumption

- ~39k tokens per run
- 720 runs / day at typical analytics-team cadence
- ~28 M / day · ~840 M / month per team
- 2 B+ / month at analytics-org scale

Full breakdown in [`docs/token_consumption.md`](docs/token_consumption.md).

## Sample reports

- [`reports/sample_dataset_profile.md`](reports/sample_dataset_profile.md)
- [`reports/sample_schema_validation_report.md`](reports/sample_schema_validation_report.md)
- [`reports/sample_anomaly_report.md`](reports/sample_anomaly_report.md)
- [`reports/sample_data_quality_report.md`](reports/sample_data_quality_report.md)
- [`reports/sample_insight_memo.md`](reports/sample_insight_memo.md)

## Safety

- Offline CSV only; no outbound network calls.
- Synthetic dataset; placeholder customer IDs.
- `.env.example` placeholders only; `.env` is gitignored.

Full posture in [`docs/safety.md`](docs/safety.md).

## Quick start

```bash
git clone <repo>
cd DataScope-Agent
python3 main.py
bash scripts/secret_scan.sh
bash scripts/create-proof-zip.sh
```

Python 3.10+ recommended. No external runtime dependencies for the
public demo.

## Proof materials

See [`docs/proof_materials.md`](docs/proof_materials.md).

## Roadmap

[`docs/roadmap.md`](docs/roadmap.md) — pipeline scale, anomaly depth,
quality contract, review surfaces.

## License

[MIT](LICENSE).
