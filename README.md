# qwen-foreign

compare 2 local llms on identical prompts: speed, tokens, answers.
each person runs the same prompts on their own machine and uploads a log here, and one command writes the comparison.

## requirements

- python 3, git, curl
- a local openai-style server: lm studio (port 1234) or llama.cpp `llama-server` (port 8080)
- write access to this repo (ask the owner for a collaborator invite)

## quick start

    git clone https://github.com/shesmokes/qwen-foreign.git
    cd qwen-foreign && ./scripts/qwen-foreign.sh --install

open a new terminal tab, start your model server, then:

    qwen-foreign

it detects the server, runs every line of `prompts.txt`, and uploads your log.
once both people have run: `qwen-compare`

## commands

| command | does |
|---|---|
| `qwen-foreign` | runs `prompts.txt` against your server, uploads `logs/<run-id>/<run-id>.<rig>.jsonl` |
| `qwen-compare [run-id]` | joins the 2 logs in a run, writes `<run-id>.compare.txt` (default: newest run) |
| `qwen-clean` | removes local temp files |
| `qwen-clean --server` | stops llama-server |
| `qwen-clean --venv` | deletes `.venv` |
| `qwen-clean --aliases` | removes the 3 aliases (backup kept) |
| `qwen-clean --mine <id>` | removes your log for 1 run from the repo |
| `qwen-clean --purge <id>` | removes a whole run folder from the repo |
| `qwen-clean --all` | all local cleanup, asks before each step |

settings (env vars, all optional):

    RIG=name        label for your machine (default: hostname; use different names)
    EFFORT=low      reasoning effort sent with each prompt (default: low)
    URL=...         server chat endpoint (default: auto-detect)
    RUN_ID=...      override the run id

## how it works

- run id = hash of `prompts.txt` + effort, e.g. `a1b2c3d4-low`
- same prompts + same effort = same id on both machines, so no coordination is needed
- each run folder ends up with 3 linked files:

      logs/<run-id>/<run-id>.<rig-a>.jsonl
      logs/<run-id>/<run-id>.<rig-b>.jsonl
      logs/<run-id>/<run-id>.compare.txt

- changing `prompts.txt` creates a new run id, so older runs stay untouched

each log record has: rig, model, run_id, effort, seed, prompt, thinking, answer, tokens, gen_tps, tok_per_sec, seconds.

## server setup

lm studio: load the model, open the developer tab, start the server, then enable separate `reasoning_content` in app settings > developer.

llama.cpp:

    llama-server -hf <repo>:<quant> --port 8080 --ctx-size 32768 --jinja \
      --temp 1.0 --top-p 0.95 --top-k 20 --min-p 0.0

match sampling on both machines: temperature 1.0, top_p 0.95, top_k 20, min_p 0.

## repo layout

    prompts.txt           shared prompts, one per line
    prompts/system.txt    system prompt
    scripts/ask.py        sends 1 prompt, logs the result
    scripts/compare.py    compares 2 logs
    scripts/qwen-foreign.sh | qwen-compare.sh | qwen-clean.sh    the 3 commands
    logs/                 uploaded runs
    runs/                 local scratch (git-ignored)

## notes

- this repo is public: prompts, answers and thinking traces in `logs/` are visible to everyone
- different models and tokenizers make token counts only roughly comparable; speed also reflects hardware
- lm studio may ignore `seed` and `reasoning_effort`, so match its sampling settings in the ui
- windows: use git bash or wsl
