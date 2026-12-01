#!/bin/bash
# Pushes main one commit at a time so no single push exceeds GitHub's 2 GB limit.
set -e
cd "$(dirname "$0")/.."
git fetch -q origin 2>/dev/null || true
if git rev-parse -q --verify origin/main >/dev/null; then range="origin/main..main"; else range="main"; fi
for c in $(git rev-list --reverse $range); do
  echo "pushing $(git log -1 --format='%h %s' $c)"
  for try in 1 2 3; do
    git -c http.postBuffer=524288000 push -q origin "$c:refs/heads/main" && break
    echo "  retry $try"; sleep 10
  done
done
git branch -q -u origin/main main 2>/dev/null || true
echo "all pushed"
