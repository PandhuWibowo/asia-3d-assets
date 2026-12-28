#!/bin/sh
# Writes the catalog again and commits it to main if something changed. Used by .github/workflows/catalog.yml:
#     sh tools/site/commit_catalog.sh URL-OF-THE-REPOSITORY
# If somebody pushes at the same moment, it starts again from the new state. It resets the working copy then, so do not run it in your own.
set -eu
[ -n "${CI:-}" ] || { echo "This is for GitHub. On your computer run: python3 tools/catalog.py"; exit 1; }
for _ in 1 2 3; do
  python3 tools/catalog.py
  git add CATALOG.md README.md assets/catalog.json
  if git diff --cached --quiet; then echo "Already up to date."; exit 0; fi
  git diff --cached --stat
  git -c user.name="github-actions[bot]" -c user.email="41898282+github-actions[bot]@users.noreply.github.com" commit -q -m "Update the catalog"
  if git push -q "$1" HEAD:refs/heads/main; then exit 0; fi
  echo "main has moved, once more"
  git fetch -q --depth 1 "$1" main
  git reset -q --hard FETCH_HEAD
done
echo "The catalog could not be pushed."; exit 1
