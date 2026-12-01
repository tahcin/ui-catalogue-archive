#!/bin/bash
# Publishes wiki/ (from build_catalogue.py) to the GitHub wiki.
# The wiki must have at least one page first: create it once on github.com.
set -e
cd "$(dirname "$0")/.."
python3 scripts/build_catalogue.py >/dev/null
tmp=$(mktemp -d)
git clone -q https://github.com/Danil0v3s/ui-catalogue.wiki.git "$tmp"
find "$tmp" -maxdepth 1 -name '*.md' -delete
cp wiki/*.md "$tmp"/
cd "$tmp"
git add -A
git commit -qm "Update catalogue" || { echo "wiki already up to date"; exit 0; }
git push -q origin HEAD
echo "published $(ls *.md | wc -l | tr -d ' ') wiki pages"
