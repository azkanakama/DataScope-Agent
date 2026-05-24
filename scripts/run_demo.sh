#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
echo "▶ python3 main.py"
python3 main.py
echo
echo "▶ ls reports/"
ls -la reports/
