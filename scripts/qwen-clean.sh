#!/bin/bash
cd "$(dirname "$0")/.." || exit 1
RC=~/.${SHELL##*/}rc
RIG="${RIG:-$(hostname -s)}"
ask() { read -r -p "$1 [y/N] " a; [ "$a" = "y" ]; }
valid() { case "$1" in ""|*/*|*..*) echo "bad run id"; exit 1;; esac; }
local_clean() { rm -f runs/log.jsonl; find . -name __pycache__ -not -path "./.venv/*" -exec rm -rf {} + 2>/dev/null; find . -name .DS_Store -delete; echo "temp files removed"; }
stop_server() { pkill llama-server && echo "llama-server stopped" || echo "no llama-server running (LM Studio: stop it in the app)"; }
rm_venv() { ask "delete .venv?" && rm -rf .venv && echo ".venv removed"; }
rm_aliases() { ask "remove qwen-* aliases from $RC?" || return; cp "$RC" "$RC.bak"; grep -v "scripts/qwen-" "$RC.bak" > "$RC"; echo "aliases removed (backup: $RC.bak)"; }
push_removal() { git commit -qm "$1" && git pull -q --rebase && git push -q && echo "pushed"; }
case "$1" in
  --server)  stop_server ;;
  --venv)    rm_venv ;;
  --aliases) rm_aliases ;;
  --mine)    valid "$2"; F="logs/$2/$2.$RIG.jsonl"; [ -f "$F" ] || { echo "no $F"; exit 1; }
             ask "delete $F from the repo?" && git rm -q "$F" && push_removal "remove $RIG log $2" ;;
  --purge)   valid "$2"; [ -d "logs/$2" ] || { echo "no logs/$2"; exit 1; }
             ask "delete ALL of logs/$2 (both logs + compare) from the repo?" && git rm -rq "logs/$2" && push_removal "purge run $2" ;;
  --all)     local_clean; stop_server; rm_venv; rm_aliases ;;
  "")        local_clean ;;
  *)         echo "usage: qwen-clean [--server|--venv|--aliases|--mine ID|--purge ID|--all]" ;;
esac
git status --short
