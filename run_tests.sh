#!/usr/bin/env bash

set -e
cd "$(dirname "$0")"

COVERAGE=""
if [ -d "venv" ] && [ -x "venv/bin/coverage" ]; then
  COVERAGE="venv/bin/coverage"
elif command -v coverage &>/dev/null; then
  COVERAGE="coverage"
elif python3 -m coverage --version &>/dev/null 2>&1; then
  COVERAGE="python3 -m coverage"
else
  echo "Run tests only (install coverage for report: pip install coverage)"
  python3 -m unittest discover -s tests -p "test_*.py" -v
  exit 0
fi

echo "Running tests with coverage..."
$COVERAGE run -m unittest discover -s tests -p "test_*.py" -v

echo ""
echo "========== COVERAGE REPORT =========="
$COVERAGE report -m

exit 0
