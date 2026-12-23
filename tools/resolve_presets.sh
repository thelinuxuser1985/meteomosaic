#!/bin/sh
# Gets the city numbers for the preset list, one request every 2 seconds.
cd "$(dirname "$0")/.."
: > tools/preset_ids.tsv
while IFS="$(printf '\t')" read -r name url; do
  r=$(python3 -I plasmoid/contents/code/run.py --check "$url" --lang ru)
  printf '%s\t%s\n' "$name" "$r" >> tools/preset_ids.tsv
  sleep 2
done < tools/preset_urls.tsv
