#!/usr/bin/env bash
#
# Runs every check that must pass before a commit in atelier-docs:
#
#   1. links   every relative link and anchor of the docs points somewhere,
#              and so do the docs paths and ADR numbers quoted in the code
#              of the sibling repositories (scripts/check-links.py)
#   2. tests   the tests of that check (scripts/test-check-links.py)
#
# Usage, from anywhere in the repository:
#
#   scripts/check.sh

set -euo pipefail
cd "$(dirname "$0")/.."

printf '\n\033[1m==> %s\033[0m\n' "Links"
python3 scripts/check-links.py

printf '\n\033[1m==> %s\033[0m\n' "Script tests"
python3 scripts/test-check-links.py

printf '\n\033[1;32mAll checks passed.\033[0m\n'
