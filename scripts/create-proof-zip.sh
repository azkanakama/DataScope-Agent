#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

NAME="datascope-agent-proof.zip"
rm -f "$NAME"

zip -r "$NAME" \
  README.md LICENSE requirements.txt \
  main.py config.py orchestrator.py token_tracker.py llm_provider.py \
  agents docs reports data scripts \
  -x "*.zip" "*/__pycache__/*" "*.pyc" \
     ".git/*" ".env" "reports/generated_*.md" \
     "node_modules/*" "dist/*" "build/*" \
  >/dev/null

echo "Proof zip → $NAME ($(du -h "$NAME" | cut -f1))"
