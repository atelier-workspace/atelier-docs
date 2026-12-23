#!/usr/bin/env bash
#
# Checks that a release branch of the docs is ready (ADR 0111): it is
# `release/X.Y.0` (a patch doesn't release the docs), and every commit of it
# is back in `proto`, on GitHub. The links are checked by `scripts/check.sh`.
#
# GitHub runs it at each push on a release branch (`.github/workflows/ci.yml`).
#
# Usage, from anywhere in the repository, with `origin/proto` up to date
# (`git fetch`):
#
#   scripts/check-release.sh [branch]        # the current one by default

set -euo pipefail
cd "$(dirname "$0")/.."

branch="${1:-$(git branch --show-current)}"
if ! [[ "${branch}" =~ ^release/[0-9]+\.[0-9]+\.0$ ]]; then
    echo "error: '${branch}' isn't a release branch of the docs (release/X.Y.0)." >&2
    exit 1
fi

left_out="$(git rev-list --count refs/remotes/origin/proto..HEAD)"
if [[ "${left_out}" != 0 ]]; then
    echo "missing: ${left_out} commit(s) in 'origin/proto': merge '${branch}' into 'proto' and push it." >&2
    exit 1
fi
echo "${branch#release/} is ready."
