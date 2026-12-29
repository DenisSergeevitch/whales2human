#!/usr/bin/env python3
"""The same five counts once more, in plain Python, without numpy and without a line of count_steps.py: python3 recount_steps.py FOLDER counted.csv

Only the numbers that the verdicts hang on: shares, rank correlations and the chance of the fourth and fifth step. The limits stand in plan.md.
"""
import csv, gzip, math, random, sys
from collections import defaultdict
from pathlib import Path
from statistics import median

here = Path(__file__).resolve().parent; folder = Path(sys.argv[1])


def rows(name):
    with gzip.open(folder / f"{name}.csv.gz", "rt") as f: return list(csv.DictReader(f))


def recorders():
    r = {}
    for f in (here.parent / "rocky-islands" / "recorders.csv", here / "recorders.csv"):
        for x in csv.DictReader(open(f)): r[x["deployment"]] = x
    return r


def ranks(v):
    """1 for the least, the mean of the ranks where values are equal."""
    s = sorted(v); first = {}; last = {}
    for i, x in enumerate(s, 1): first.setdefault(x, i); last[x] = i
    return [(first[x] + last[x]) / 2 for x in v]


def within(v, g):
    """Ranks less the mean rank of the group."""
    r = ranks(v); s = defaultdict(list)
    for x, k in zip(r, g): s[k].append(x)
    m = {k: sum(q) / len(q) for k, q in s.items()}; return [x - m[k] for x, k in zip(r, g)]


def cosine(a, b): return sum(x * y for x, y in zip(a, b)) / math.sqrt(sum(x * x for x in a) * sum(y * y for y in b))


def chance(a, b, g, runs, seed=1):
    """How often a shuffle of b within the groups goes with a as well as b does."""
    r = random.Random(seed); own = sum(x * y for x, y in zip(a, b)); at = defaultdict(list)
    for i, k in enumerate(g): at[k].append(i)
    hits = 0
    for _ in range(runs):
        t = 0.
        for i in at.values():
            q = [b[k] for k in i]; r.shuffle(q); t += sum(a[k] * y for k, y in zip(i, q))
        hits += t >= own - 1e-9
    return (hits + 1) / (runs + 1)


def pct(a, b): return f"{a} of {b} = {100 * a / b:.1f}" if b else "none"


read = [r for r in rows("recordings") if not r["error"]]; place = {r["recording"]: r["place"] for r in read}; dep = {r["recording"]: r["deployment"] for r in read}; rec = recorders()
count = defaultdict(int)
for r in rows("lines"): count[r["recording"], int(r["piece"]) % 2, r["sense"]] += 1
whole = lambda k, s: count[k, 0, s] + count[k, 1, s]
clean = {k for k in place if whole(k, "1") >= 5 and whole(k, "-1") <= .2 * whole(k, "1")}
true = false = 0
for k in place:
    for h in (0, 1):
        if count[k, 1 - h, "1"] >= 2 and count[k, 1 - h, "-1"] <= .2 * count[k, 1 - h, "1"]: true += count[k, h, "1"]; false += count[k, h, "-1"]
print("1 find: false lines for each line,", pct(false, true), f"; {len(clean)} of {len(place)} recordings clean")

c = [r for r in rows("cleaned") if r["recording"] in clean]; print("2 take out: lines gone", "; ".join(f"{k} {pct(sum(r[k] == '1' for r in c), len(c))}" for k in ("new", "old", "three", "beside")))
l = [r for r in rows("laid") if r["recording"] in clean and r["before"] == "1" and r["in_echo"] == "1"]; print("  clicks laid into the echoes, still listed", pct(sum(r["after"] == "1" for r in l), len(l)))
calls = rows("calls"); h = [r for r in calls if r["new_gone"] != ""]; print("  calls, echo gone", "; ".join(f"{k} {pct(sum(r[k + '_gone'] == '1' for r in h), len(h))}" for k in ("new", "old", "three", "beside")))
o = [r for r in calls if r["echo"] == "0" and r["new_same"] != ""]; print("  calls listed the same", pct(sum(r["new_same"] == "1" for r in o), len(o))); s = rows("laid_calls"); print("  calls of strangers still listed", pct(sum(r["after"] == "1" for r in s), len(s)))

whale = defaultdict(list)
for r in rows("minutes"):
    if r["recording"] in clean: whale[r["recording"], r["whale"]].append(r)
km, tone, where = [], [], []
for (k, _), m in whale.items():
    u = float(rec[dep[k]]["depth_m"]) - float(rec[dep[k]]["mic_m"]); z = min(430., .8 * u); d = []
    for r in m: way = 1.5 * float(r["ms"]); d.append(max((4 * u * z - way ** 2) / (2 * way), abs(u - z)) / 1000)
    km.append(sum(d) / len(d)); tone.append(sum(float(r["band4"]) - float(r["band2"]) for r in m) / len(m)); where.append(place[k])
near = [i for i, d in enumerate(km) if d <= 2]; steps = [(tone[j] - tone[i]) / (km[j] - km[i]) for i in near for j in near if i < j and where[i] == where[j] and abs(km[j] - km[i]) > 1e-9]
print(f"3 distance: {len(km)} whales, rank {cosine(within(km, where), within(tone, where)):+.3f}; up to 2 km {median(steps):+.2f} dB a km" if steps else "3 distance: no whales")

tails = defaultdict(list)
for r in rows("tails"):
    if r["recording"] in clean and float(r["out"]) >= 8 and .35 < float(r["tail_ms"]) < 25 and float(r["ms"]) >= 80: tails[r["recording"]].append(math.log(float(r["tail_ms"])) - .51 * math.log(float(r["ms"]) / 200))
wind = {r["call"]: float(r["wind"]) for r in csv.DictReader(open(folder / "weather.csv"))}; value = {}
for k, v in tails.items():
    if len(v) >= 5 and k in wind: v.sort(); n = len(v); q = v[n // 5:n - n // 5]; value[k] = sum(q) / len(q)
many = defaultdict(int)
for k in value: many[dep[k]] += 1
keep = [k for k in value if many[dep[k]] > 1]; g = [dep[k] for k in keep]; a, b = within([value[k] for k in keep], g), within([wind[k] for k in keep], g)
print(f"4 waves: {len(keep)} recordings of {len(set(g))} recorders, rank {cosine(a, b):+.3f}, chance {chance(a, b, g, 10000):.4f}")


def solve(M, y):
    """Least squares by the normal equations."""
    n = len(M[0]); A = [[sum(r[i] * r[j] for r in M) for j in range(n)] + [sum(r[i] * v for r, v in zip(M, y))] for i in range(n)]
    for i in range(n):
        p = max(range(i, n), key=lambda k: abs(A[k][i])); A[i], A[p] = A[p], A[i]
        for k in range(n):
            if k != i: f = A[k][i] / A[i][i]; A[k] = [x - f * z for x, z in zip(A[k], A[i])]
    return [A[i][n] / A[i][i] for i in range(n)]


def middles(f):
    """Middle of the recordings, each the middle of its whales, for a hydrophone at a place. The curve that the angle draws through the whales of T-3987 is taken out."""
    look = lambda g: [x for x in csv.DictReader(open(g)) if x["no"] == ""]; known, here_ = look(first), look(f); bent = lambda x: (lambda s: [1., s, s * s])(math.sin(math.radians(float(x["angle"]))))
    fit = [solve([bent(x) for x in known], [float(x[k]) for x in known]) for k in ("all_db", "stretch")]; mid = [sum(bent(x)[i] for x in known) / len(known) for i in range(3)]; r = defaultdict(lambda: defaultdict(list))
    for x in here_: r[x["place"], x["hydrophone"]][x["recording"]].append([float(x[k]) - sum(c * (v - m) for c, v, m in zip(q, bent(x), mid)) for k, q in zip(("all_db", "stretch"), fit)])
    return {u: (len(q), [median([median([v[i] for v in w]) for w in q.values()]) for i in (0, 1)]) for u, q in r.items()}


first = here.parent / "rocky-islands" / "counted.csv"; old, new = middles(first), middles(sys.argv[2]); same = sorted(u for u in old if u in new and old[u][0] >= 3 and new[u][0] >= 3)
for i, name in enumerate(("what comes back", "stretch")):
    if len(same) > 3: g = [0] * len(same); a, b = within([old[u][1][i] for u in same], g), within([new[u][1][i] for u in same], g); print(f"5 ground, {name}: {len(same)} hydrophones, rank {cosine(a, b):+.3f}, chance {chance(a, b, g, 10000, 2 + i):.4f}")
