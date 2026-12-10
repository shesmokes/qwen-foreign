# send a prompt to the local server and log the result; run_evals.py imports ask()
import sys, os, json, time, platform, pathlib, requests

URL = os.environ.get("URL", "http://localhost:8080/v1/chat/completions")
RIG = os.environ.get("RIG", platform.node())      # label per machine
SAMPLING = {"temperature": 1.0, "top_p": 0.95, "top_k": 20, "min_p": 0.0}  # same on both rigs
_model = None

def model_name():                                  # fetched once, then cached
    global _model
    if _model is None:
        try:
            _model = requests.get(URL.replace("/chat/completions", "/models"), timeout=5).json()["data"][0]["id"]
        except Exception:
            _model = "unknown"
    return _model

def ask(prompt, system_file="prompts/system.txt", effort=None, seed=None):
    system = pathlib.Path(system_file).read_text().strip()
    body = {"messages": [{"role": "system", "content": system},
                         {"role": "user", "content": prompt}], **SAMPLING}
    if effort:
        body["reasoning_effort"] = effort
    if seed is not None:
        body["seed"] = seed

    t = time.time()
    r = requests.post(URL, json=body, timeout=1800).json()
    dt = time.time() - t
    msg = r["choices"][0]["message"]
    tokens = r.get("usage", {}).get("completion_tokens")
    tm = r.get("timings", {})                      # llama-server's own speed stats

    rec = {
	"system": system,
	"sampling": SAMPLING,
	"finish_reason": r["choices"][0].get("finish_reason"),
	"prompt_tokens": r.get("usage", {}).get("prompt_tokens"),
	"timings": tm or r.get("stats"),
        "ts": time.time(),
        "rig": RIG,
        "model": model_name(),
        "effort": effort,
        "seed": seed,
        "prompt": prompt,
        "thinking": msg.get("reasoning_content") or msg.get("reasoning", ""),
        "answer": msg.get("content", ""),
        "tokens": tokens,
        "tok_per_sec": round(tokens / dt, 2) if tokens else None,   # wall clock
        "gen_tps": tm.get("predicted_per_second") or r.get("stats", {}).get("tokens_per_second") or r.get("stats", {}).get("tokens_per_second"),                  # generation only
        "prompt_tps": tm.get("prompt_per_second"),
        "seconds": round(dt, 2),
    }

    os.makedirs("runs", exist_ok=True)
    with open("runs/log.jsonl", "a") as f:
        f.write(json.dumps(rec) + "\n")
    return rec

def show(rec):
    print(rec["answer"])
    print(f"\n[{rec['tokens']} tok | {rec['gen_tps']} gen t/s | {rec['tok_per_sec']} wall t/s | {rec['seconds']}s]")

if __name__ == "__main__":
    effort = os.environ.get("EFFORT")
    if len(sys.argv) > 1:                          # one-shot: ask.py "prompt" [effort] [seed]
        effort = sys.argv[2] if len(sys.argv) > 2 else effort
        seed = int(sys.argv[3]) if len(sys.argv) > 3 else None
        show(ask(sys.argv[1], effort=effort, seed=seed))
    else:                                          # type-and-go loop
        while True:
            p = input("prompt> ").strip()
            if p in ("", "q"):
                break
            show(ask(p, effort=effort, seed=42))
