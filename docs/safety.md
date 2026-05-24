# Safety

## Public demo

- No API key required; no network calls.
- Sample CSV is synthetic and contains no real customer or financial
  data. Customer IDs are placeholder strings (`C-NNNN`).
- `.env.example` ships placeholders only; `.env` is gitignored.

## Production

- Live mode requires `PUBLIC_DEMO_MODE=false` and a real `MIMO_API_KEY`.
- The pipeline never exfiltrates raw rows. Only column statistics and
  representative samples enter the prompt.
- File reads are confined to the configured corpus directory.

## What this product does NOT do

- It does not modify the source dataset.
- It does not auto-impute missing values.
- It does not deliver business advice — every insight is paired with
  an explicit grounding to the upstream finding so the analyst can
  validate it.

## Reviewer artefact policy

Reports under `reports/` carry no real values from the source dataset
beyond the synthetic sample IDs. Insights and the scorecard are
generated artefacts; pin them to a specific run by recording the
dataset hash in production.
