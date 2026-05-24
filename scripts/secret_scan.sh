#!/usr/bin/env bash
# Secret scan for DataScope Agent.
set -uo pipefail

cd "$(dirname "$0")/.."

PATTERNS=(
  'ghp_[A-Za-z0-9]{36}'
  'github_pat_[A-Za-z0-9_]{80,}'
  'sk-[A-Za-z0-9]{20,}'
  'api[_-]?key[[:space:]]*[:=][[:space:]]*['\''"][A-Za-z0-9_-]{20,}['\''"]'
  'Bearer[[:space:]]+[A-Za-z0-9_.-]{30,}'
  '-----BEGIN[[:space:]]+(RSA|OPENSSH|EC)?[[:space:]]*PRIVATE[[:space:]]+KEY-----'
  '\b(?:[a-z]+ ){11}[a-z]+\b'
  'password[[:space:]]*=[[:space:]]*['\''"][^'\''"\n]{8,}['\''"]'
)

EXCLUDES=(
  --exclude-dir=.git
  --exclude-dir=__pycache__
  --exclude=*.zip
  --exclude=secret_scan.sh
)

found=0
for pat in "${PATTERNS[@]}"; do
  if grep -REn "${EXCLUDES[@]}" "$pat" . >/tmp/secret_scan_hits 2>/dev/null; then
    if [ -s /tmp/secret_scan_hits ]; then
      filtered=$(grep -vE '^[^:]+:[0-9]+:\s*MIMO_API_KEY=$|placeholder|example|README|docs/safety' /tmp/secret_scan_hits || true)
      if [ -n "$filtered" ]; then
        echo "✗ pattern matched: $pat"
        echo "$filtered"
        found=1
      fi
    fi
  fi
done

if [ -f .env ]; then
  echo "✗ .env file is present in the working tree"
  found=1
fi

if [ "$found" -eq 0 ]; then
  echo "Secret scan passed: no real credentials found."
  exit 0
else
  echo "Secret scan FAILED: review the hits above."
  exit 1
fi
