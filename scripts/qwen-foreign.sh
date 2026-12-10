#!/bin/bash
cd "$(dirname "$0")/.." || exit 1
RC=~/.${SHELL##*/}rc
if [ "$1" = "--install" ]; then
  for n in foreign compare clean; do
    grep -q "alias qwen-$n=" "$RC" 2>/dev/null || echo "alias qwen-$n='$PWD/scripts/qwen-$n.sh'" >> "$RC"
  done
  echo "open a new tab, then run: qwen-foreign"; exit
fi
git pull -q --rebase || true
[ -d .venv ] || { python3 -m venv .venv && .venv/bin/pip install -q requests; }
if [ -z "$URL" ]; then
  if curl -sf localhost:1234/v1/models > /dev/null; then URL=http://localhost:1234/api/v0/chat/completions
  elif curl -sf localhost:8080/v1/models > /dev/null; then URL=http://localhost:8080/v1/chat/completions
  else echo "no server on 1234 or 8080"; exit 1; fi
fi
export URL RIG="${RIG:-$(hostname -s)}" EFFORT="${EFFORT:-low}"
RUN_ID="${RUN_ID:-$(shasum < prompts.txt | cut -c1-8)-$EFFORT}"; export RUN_ID
OUT="logs/$RUN_ID/$RUN_ID.$RIG.jsonl"
mkdir -p "logs/$RUN_ID" runs; rm -f runs/log.jsonl
while IFS= read -r p; do .venv/bin/python scripts/ask.py "$p" "$EFFORT" 42; done < prompts.txt
cp runs/log.jsonl "$OUT"
git add "$OUT" && git commit -qm "log $RUN_ID $RIG" && git pull -q --rebase && git push -q
echo "uploaded $OUT"
