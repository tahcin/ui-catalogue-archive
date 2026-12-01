#!/bin/bash
# Commits media/ in batches of ~900 MB so each push stays under GitHub's 2 GB limit.
set -e
cd "$(dirname "$0")/.."
LIMIT=$((900*1024*1024))
git add media/apps media/creators
git commit -qm "Add app screenshots and creator avatars

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
echo "committed apps+creators"
batch=(); size=0; n=1
flush() {
  [ ${#batch[@]} -eq 0 ] && return
  git add -- "${batch[@]}"
  git commit -qm "Add design media, batch $n (${#batch[@]} designs, $((size/1024/1024)) MB)

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
  echo "batch $n: ${#batch[@]} dirs, $((size/1024/1024)) MB"
  batch=(); size=0; n=$((n+1))
}
for d in media/designs/*/; do
  s=$(find "$d" -type f -exec stat -f '%z' {} + | awk '{t+=$1} END {print t+0}')
  if [ $((size + s)) -gt $LIMIT ]; then flush; fi
  batch+=("$d"); size=$((size + s))
done
flush
echo done
