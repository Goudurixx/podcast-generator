#!/bin/bash
set -euo pipefail

git config --global user.name "${INPUT_NAME:-$GITHUB_ACTOR}"
git config --global user.email "${INPUT_EMAIL:-$GITHUB_ACTOR@localhost}"
git config --global --add safe.directory "${GITHUB_WORKSPACE:-/github/workspace}"

python3 /usr/local/bin/feed.py

git add podcast.xml
if git diff --cached --quiet; then
  echo "podcast.xml is already up to date."
  exit 0
fi

if [[ "${GITHUB_REF:-}" != refs/heads/* ]]; then
  echo "Not running on a branch (${GITHUB_REF:-no ref}), so the feed is not pushed."
  exit 0
fi

git commit -m "🤖 : Update Feed"
git push origin "HEAD:${GITHUB_REF}"
