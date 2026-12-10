#!/bin/bash
cd "$(dirname "$0")/.." || exit 1
git pull -q --rebase || true
ID="${1:-$(ls -t logs | head -1)}"
set -- logs/$ID/*.jsonl
[ $# -eq 2 ] || { echo "need exactly 2 logs in logs/$ID"; exit 1; }
.venv/bin/python scripts/compare.py "$1" "$2" "${ID##*-}" | tee "logs/$ID/$ID.compare.txt"
git add "logs/$ID/$ID.compare.txt" && git commit -qm "compare $ID" && git pull -q --rebase && git push -q
