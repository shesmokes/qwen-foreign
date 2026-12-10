import sys, json, re, collections

def load(path):
    return [json.loads(l) for l in open(path) if l.strip()]

def avg(xs):
    xs = [x for x in xs if x is not None]
    return round(sum(xs) / len(xs), 2) if xs else None

def final(a):
    m = re.findall(r"ANSWER:\s*(.+)", a or "")
    s = m[-1] if m else (a or "").strip().split("\n")[-1]
    return re.sub(r"[\s.]", "", s).lower()

effort = sys.argv[3] if len(sys.argv) > 3 else None
names, data = [], []
for f in sys.argv[1:3]:
    rows = [r for r in load(f) if effort is None or r.get("effort") == effort]
    names.append(f'{rows[-1].get("rig")}/{rows[-1].get("model")}')
    g = collections.defaultdict(list)
    for r in rows:
        g[r["prompt"]].append(r)
    data.append(g)

common = [p for p in data[0] if p in data[1]]
print(f"{len(common)} shared prompts, effort={effort}")
for p in common:
    a, b = data[0][p], data[1][p]
    print(repr(p[:50]))
    for n, g in zip(names, (a, b)):
        print(f'  {n}: {avg([r["tokens"] for r in g])} tok, '
              f'{avg([r.get("gen_tps") or r.get("tok_per_sec") for r in g])} t/s, '
              f'{avg([r["seconds"] for r in g])}s')
    same = final(a[-1]["answer"]) == final(b[-1]["answer"])
    print("  answers:", "same" if same else "differ")

print("\nsummary")
for n, g in zip(names, data):
    rs = [r for p in common for r in g[p]]
    print(f'{n}: {avg([r["tokens"] for r in rs])} tok, '
          f'{avg([r.get("gen_tps") for r in rs])} gen t/s, '
          f'{avg([r.get("tok_per_sec") for r in rs])} wall t/s, '
          f'{avg([r["seconds"] for r in rs])}s')
