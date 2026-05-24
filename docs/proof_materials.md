# Proof materials

## What to inspect

1. **Terminal output** — `python3 main.py` prints ASCII tables for the
   profile and scorecard, severity tags for violations, and grounded
   insights at the end.
2. **Reports** — `reports/sample_*.md` are canonical examples;
   `reports/generated_quality_report.md` is rewritten on every run.
3. **Sample dataset** — `data/sample_dataset.csv` carries deliberate
   issues (null customer ids, casing leak in segment, anomaly in
   row 10013) so the pipeline has something concrete to flag.
4. **Token model** — `docs/token_consumption.md` documents the
   ~39k-per-run envelope and the team-scale projection.

## How to validate

```
python3 main.py
bash scripts/secret_scan.sh
bash scripts/create-proof-zip.sh
```

The secret scan must report `Secret scan passed: no real credentials
found.` and the zip script must produce
`datascope-agent-proof.zip`.

## Suggested screenshots

- `python3 main.py` — full terminal output (profile table + scorecard)
- `reports/sample_data_quality_report.md` rendered (scorecard)
- `reports/sample_insight_memo.md` rendered (grounded insights)
