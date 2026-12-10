setup: python3 -m venv .venv && source .venv/bin/activate && pip install requests
run:   URL=<server chat url> RIG=<name> EFFORT=low python3 scripts/ask.py
send:  runs/log.jsonl
compare: python3 scripts/compare.py runs/log.jsonl <other-log> low
