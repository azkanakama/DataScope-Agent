# Application description

**DataScope Agent** is a terminal-first multi-agent dataset intelligence
and data-quality system. It ingests a tabular dataset (CSV, declarative
schema), profiles it, validates it against the schema, classifies
missingness, detects anomalies, summarises distributions, generates
insights, and emits an A-F data-quality scorecard.

The product is built for analysts and data teams who receive datasets
they did not produce — vendor exports, partner dumps, internal
pipelines they want to triage before approving for analytics.

## Output artefacts

- Dataset profile (row × column statistics).
- Schema validation report (typed violations + samples).
- Missing-value findings with classified pattern and suggested action.
- Anomaly report (z-score / business-rule / duplicate detection).
- Distribution summary (top-3 categoricals + quartiles).
- Insight memo with grounding pointers.
- Data-quality scorecard with section grades.

## Operator workflow

```
python3 main.py
```

The terminal output is the operator interface: ASCII tables for the
profile and scorecard, severity tags for violations, and grounded
insights at the end. Reports land under `reports/`.
