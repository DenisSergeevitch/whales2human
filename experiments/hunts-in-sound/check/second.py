"""My own count from the words of plan.md. Imports nothing of the project: only the tables, S01 and S02.
Written by an AI agent (Claude) that reviewed the plan, before the test. Unchanged since then but for these three lines.
python3 second.py HUNTS.csv CALLS.csv S01.csv S02.csv"""
import csv, sys, math, collections, statistics
import numpy as np

H, C = [list(csv.DictReader(open(f))) for f in sys.argv[1:3]]
rng = np.random.default_rng(777)
EPS = 1e-6

# ---- W01 on the tables of calls, from the words
DATES = {"sw106a": "2014-04-16", "sw106b": "2014-04-16", "sw114a": "2014-04-24", "sw114b": "2014-04-24", "sw119a": "2014-04-29", "sw119b": "2014-04-29", "sw061b": "2015-03-02",
         "sw078a": "2015-03-19", "sw078b": "2015-03-19", "sw078c": "2015-03-19", "sw085a": "2015-03-26", "sw090a": "2015-03-31", "sw090b": "2015-03-31"}

def opening(g):
    if len(g) < 8 or min(g[:8]) < 15 - EPS or max(g[:2]) > 230 + 1e-4: return None
    big = 0 if g[0] >= g[1] else 1
    p = statistics.median(g[big + 1:big + 7]) if g[big] >= 100 - EPS else statistics.median(g[:6])
    return p if 30 - EPS <= p <= 60 + EPS else None

def wide(g): return next((i + 1 for i in range(7, len(g)) if g[i] >= 100 - EPS), None)          # number of the gap, 1 for the first
def word(g):
    k = wide(g); return "no forecast" if k is None else "right" if len(g) - k <= 2 else "wrong"
def low(v): return sorted(v)[(len(v) - 1) // 2]
def fill(g):
    g = list(g); again = True
    while again:
        again = False
        for i in range(2, len(g) - 2):
            a, b = low(g[max(0, i - 4):i]), low(g[i + 1:i + 5])
            if g[i] >= 1.6 * max(a, b): n = max(2, round(2 * g[i] / (a + b))); g[i:i + 1] = [g[i] / n] * n; again = True; break
    return g
def sure(g): f = fill(g); return word(g) if opening(f) is not None and word(f) == word(g) else "open"

def dominica(path):
    seen = collections.defaultdict(list); out = []
    for r in csv.DictReader(open(path, encoding="utf-8-sig")):
        tag, n = r["REC"][:6], int(r["nClicks"])
        if tag not in DATES or n < 9: continue
        g = [1000 * float(r[f"ICI{i}"]) for i in range(1, n)]; d = DATES[tag]
        if any(t != tag and max(abs(a - b) for a, b in zip(g, o)) < 2 for t, o in seen[d, n]): continue
        seen[d, n].append((tag, g)); out.append(("dominica " + d, g))
    return out
def pacific(path):
    out = []
    for r in csv.DictReader(open(path, encoding="utf-8-sig")):
        g = [1000 * float(v or 0) for k, v in r.items() if k.startswith("ICI")]
        while g and g[-1] == 0: g.pop()
        out.append(("pacific " + r["date"], g))
    return out
dom, pac = [[(d, g) for d, g in q if opening(g) is not None] for q in (dominica(sys.argv[3]), pacific(sys.argv[4]))]
T = [(d, wide(g), sum(g[:wide(g)]), opening(g), sure(g)) for d, g in dom + pac if sure(g) in ("right", "wrong")]
print(f"calls: {len(dom)} off Dominica on {len({d for d, _ in dom})} days {collections.Counter(d for d, _ in dom).most_common(5)}, {len(pac)} in the Pacific; sure forecasts {len(T)}")

# ---- how much longer an arm has to be: my own small simulation of T-2716's idea for equal units
def factor(n, runs=20000, draws=2000):
    r = np.random.default_rng(5); out = []
    for shape in ("bell", "skewed"):
        if shape == "bell": e = r.normal(size=(runs, n))
        else: a, b = r.normal(size=(2, runs, n)); e = (a * (.4 * a + math.sqrt(.84) * b) - .4) / math.sqrt(1.16)
        k = r.multinomial(n, np.full(n, 1 / n), size=draws) / n; x = np.sort(e @ k.T, 1); lo, hi = x[:, int(.025 * draws)], x[:, int(.975 * draws)]; m = e.mean(1)
        out.append(np.quantile(np.where(m > 0, m / np.maximum(m - lo, 1e-12), -m / np.maximum(hi - m, 1e-12)), .95))
    return max(out)
F = {}
def share(rows, test, unit):
    by = collections.defaultdict(list)
    for r in rows: by[unit(r)].append(bool(test(r)))
    m = np.array([np.mean(v) for v in by.values()]); n = len(m); F.setdefault(n, factor(n))
    d = np.sort(m[rng.integers(n, size=(20000, n))].mean(1)); lo, hi = d[499], d[19500]; c = m.mean()
    return c, c - F[n] * (c - lo), c + F[n] * (hi - c), len(rows), n
def pr(name, x): print(f"   {name}: {100 * x[0]:.0f}% ({max(0, 100 * x[1]):.0f}% to {min(100, 100 * x[2]):.0f}%), {x[3]} rows of {x[4]} (arms x{F[x[4]]:.2f})")

place = lambda r: r["host"].split("@")[0][:-7]          # recorder and day: ..._YYYYMMDD
tag = lambda r: r["tag"]
S = {}
for name, R, unit in (("hunting rows", H, tag), ("calls", C, place)):
    read = [r for r in R if r["counted"] not in ("", "0")]; good = [r for r in read if r["word"] in ("right", "wrong")]; true = [r for r in read if r["truth_sure"] in ("right", "wrong")]; laid = [r for r in R if r["truth_sure"] in ("right", "wrong")]
    print(f"{name}: {len(R)} laid, {len(read)} count, {len(good)} sure as read, {len(true)} of the counting ones sure as laid, {len(laid)} of all laid ones")
    for what, col, tcol, yes in (("W01 right", "word", "truth_sure", "right"), ("four steps", "steady", "truth_steady", "1"), ("three steps", "three", "truth_three", "1")):
        S[name, what, "read"] = share(good, lambda r: r[col] == yes, unit); S[name, what, "laid"] = share(true, lambda r: r[tcol] == yes, unit); S[name, what, "all laid"] = share(laid, lambda r: r[tcol] == yes, unit)
        for k in ("laid", "read", "all laid"): pr(f"{what}, {'as laid, rows that count' if k == 'laid' else 'as read' if k == 'read' else 'as laid, every row laid'}", S[name, what, k])
    if name == "hunting rows": sureH = good

# ---- question 1
f = [(r["tag"], r["row"], int(r["click"]) - 1, float(r["after_ms"]), float(r["pace_ms"]), r["word"] == "right") for r in sureH]
near = []
for t, row, k, a, p, ok in f:
    q = sorted((abs(c[2] - a) + 4 * abs(c[3] - p), j) for j, c in enumerate(T) if c[1] == k and abs(c[2] - a) <= 100 + EPS and abs(c[3] - p) <= 10 + EPS); near.append([j for _, j in q])
keep = [i for i, b in enumerate(near) if b]; ok = np.array([x[5] for x in f], float); call = np.array([c[4] == "right" for c in T], float); day = np.array([c[0] for c in T]); days = sorted(set(day)); tags = sorted({f[i][0] for i in keep}); I = {t: [i for i in keep if f[i][0] == t] for t in tags}
def score(drawn, times):
    a, b, e = [], [], []
    for t in drawn:
        x, y = [], []
        for i in I[t]:
            q = []
            for j in near[i]:
                q += [j] * times.get(day[j], 0)
                if len(q) >= 3: break
            q = q[:3]
            if q: x.append(ok[i]); y.append(call[q].mean())
        a += x; b += y
        if len(x) >= 3: e.append(np.mean(x) - np.mean(y))
    return (np.mean(a) if a else np.nan), (np.mean(b) if b else np.nan), (np.mean(e) if e else np.nan)
a, b, e = score(tags, {d: 1 for d in days}); D = []
for _ in range(6000): x, y, z = score(rng.choice(tags, len(tags)), collections.Counter(rng.choice(days, len(days)).tolist())); D.append((x - y, z))
D = np.array(D); P = np.nanpercentile(D, [2.5, 97.5], axis=0); big = [t for t in tags if len(I[t]) >= 3]
print(f"1. {len(keep)} forecasts from {len({f[i][1] for i in keep})} rows of {len(tags)} tags have a call beside them: right {ok[keep].mean():.0%}, calls {b:.0%}, difference {100 * (a - b):+.0f} ({100 * P[0, 0]:+.0f} to {100 * P[1, 0]:+.0f}); every tag alike, {len(big)} tags with three and more: {100 * e:+.0f} ({100 * P[0, 1]:+.0f} to {100 * P[1, 1]:+.0f}), counts per tag {sorted((len(v) for v in I.values()), reverse=True)}")
for name, d, k, n in (("every forecast alike", a - b, 0, len(tags)), ("every tag alike", e, 1, len(big))):
    F.setdefault(n, factor(n)); print(f"      {name}, arms made longer as in question 2 (x{F[n]:.2f} for {n} tags): {100 * (d - F[n] * (d - P[0, k])):+.0f} to {100 * (d + F[n] * (P[1, k] - d)):+.0f}")
# ---- question 2
for what in ("four steps", "three steps"):
    c, h = S["calls", what, "read"], S["hunting rows", what, "read"]; d = c[0] - h[0]; print(f"2. {what}: {100 * d:+.0f} ({100 * (d - math.hypot(c[0] - c[1], h[2] - h[0])):+.0f} to {100 * (d + math.hypot(min(1, c[2]) - c[0], h[0] - max(0, h[1]))):+.0f})")
