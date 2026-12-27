"""Second count of the main numbers from the text of the plan. Shares no code with one_name.py, joint_switch.py or agreement_scale.py.
Same author (the agent), so it checks arithmetic and not design.   python3 -I check.py S01 S19A"""
import csv, math, sys
from bisect import bisect_left
import numpy as np

S01 = list(csv.DictReader(open(sys.argv[1], encoding="utf-8-sig")))
S19 = list(csv.DictReader(open(sys.argv[2], encoding="utf-8-sig")))
ends, marks = {}, {}
for r in S19:
    tag, k, t = r["Tag"].lower(), int(float(r["Bout"])), float(r["TsTo"])
    marks.setdefault(tag, []).append((t, int(float(r["nClicks"])), k))
    lo, hi = ends.setdefault(tag, {}).get(k, (t, t))
    ends[tag][k] = (min(lo, t), max(hi, t))

calls = []
for r in S01:
    n = int(r["nClicks"])
    if n < 3:
        continue
    g = [float(r[f"ICI{k + 1}"]) for k in range(n - 1)]
    if min(g) <= 0:
        continue
    rec, t = r["REC"], float(r["TsTo"])
    if any(c["rec"][:5] == rec[:5] and len(c["g"]) == n - 1 and (c["rec"][5] != rec[5] or (c["rec"] == rec and abs(c["t"] - t) < .5))
           and all(abs(a - b) < .002 for a, b in zip(c["g"], g)) for c in calls):
        continue
    if n > 10:
        kind = "11"
    elif max(g) / min(g) < 1.5:
        kind = f"{n}even"
    else:
        kind = f"{n}" + "".join("1" if x * x > max(g) * min(g) else "0" for x in g)
    hit = [(m[1] != n, m[2]) for m in marks[rec[:6]] if abs(m[0] - t) < .002]
    talk = min(hit)[1] if hit else min(ends[rec[:6]], key=lambda k: (max(ends[rec[:6]][k][0] - t, t - ends[rec[:6]][k][1], 0), k))
    calls.append(dict(rec=rec, who=r["Whale"], t=t, g=g, kind=kind, talk=talk))


def run(unit, runs=6000):
    voice = {}
    for c in calls:
        voice.setdefault((unit(c), c["who"]), []).append(c)
    V = [(k[0], sorted(v, key=lambda c: c["t"])) for k, v in voice.items() if len(v) >= 4]
    base = np.cumsum([0] + [len(v) - 1 for _, v in V])
    pairs, march = [], []
    for a in range(len(V)):
        for b in range(a + 1, len(V)):
            if V[a][0] != V[b][0]:
                continue
            x, y = [c["t"] for c in V[a][1]], [c["t"] for c in V[b][1]]
            for i in range(len(x) - 1):
                for j in range(len(y) - 1):
                    if min(x[i + 1], y[j + 1]) - max(x[i], y[j]) > .5 * min(x[i + 1] - x[i], y[j + 1] - y[j]):
                        pairs.append((base[a] + i, base[b] + j)); march.append(V[a][1][0]["rec"][:5] == "sw061")
    P, march = np.array(pairs), np.array(march)
    gap = np.concatenate([np.log(np.diff([c["t"] for c in v])) for _, v in V])
    early = np.concatenate([(np.arange(len(v) - 1) < 3) * 1. for _, v in V])
    seen, turn = set(), []
    for k, (e, _) in enumerate(V):
        if e in seen:
            turn.append(k)
        seen.add(e)

    def score(K):
        ch = [np.array([p != q for p, q in zip(k, k[1:])]) * 1. for k in K]
        odds = np.concatenate([np.full(len(c), math.log((c.sum() + .5) / (len(c) - c.sum() + .5))) for c in ch])
        c = np.concatenate(ch)
        X = np.stack([np.ones(len(c)), gap, early, odds], 1)
        w = np.array([0., 0., 0., 1.])
        for _ in range(8):
            p = 1 / (1 + np.exp(-X @ w)); v = np.maximum(p * (1 - p), 1e-9)
            w = np.linalg.lstsq(X * np.sqrt(v)[:, None], (X @ w * v + c - p) / np.sqrt(v), rcond=None)[0]
        p = 1 / (1 + np.exp(-X @ w)); u, v = c - p, p * (1 - p)
        z = u[P[:, 0]] * u[P[:, 1]] / math.sqrt(v[P[:, 0]].mean() * v[P[:, 1]].mean())
        return np.array([z.mean(), z[march].mean(), z[~march].mean()])

    K = [[c["kind"] for c in v] for _, v in V]
    real, rng, null = score(K), np.random.default_rng(77), []
    for _ in range(runs):
        Q = list(K)
        for k in turn:
            s = rng.integers(1, len(K[k])); Q[k] = K[k][s:] + K[k][:s]
        null.append(score(Q))
    p = (1 + (np.array(null) >= real - 1e-12).sum(0)) / (runs + 1)
    print(f"  {len(V)} voices, {base[-1]} steps, {len(P)} pairs, {march.sum()} on 2 March; correlation all {real[0]:+.3f} (p {p[0]:.3f}), 2 March {real[1]:+.3f} (p {p[1]:.3f}), other dates {real[2]:+.3f} (p {p[2]:.3f})")


print(len(calls), "calls")
print("by file name"); run(lambda c: c["rec"])
print("by conversation"); run(lambda c: (c["rec"], c["talk"]))
heard = {}
for r in S19:
    if r["REC"] == "sw061b00" and r["Whale"] != "1":
        heard.setdefault(r["Bout"], set()).add(int(r["Whale"]))
print("sw061b00: conversations with other whales", len(heard), "and numbers 2, 3, ... without a gap in", sum(max(v) == len(v) + 1 and min(v) == 2 for v in heard.values()))
