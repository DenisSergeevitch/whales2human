"""Usage: python3 -s -E experiments/adeon-run-types/check.py DominicaCodas.csv

After the score and not in method.md: a recount of the main number in plain Python, the power with real codas in place of
the runs, and durations. Prints check.txt.
"""

import csv, itertools, random, statistics as st, sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
rows = lambda p, e="utf-8": list(csv.DictReader(open(p, encoding=e)))
random.seed(1)
S = defaultdict(list)
for r in rows(sys.argv[1], "utf-8-sig"):
    n = int(r["nClicks"])
    g = [float(r[f"ICI{i}"]) for i in range(1, min(n, 10))]
    if 6 <= n <= 10 and "NOISE" not in r["CodaType"] and min(g) > 0:
        S[n, r["CodaType"]].append(g)
S = {k: v for k, v in S.items() if len(v) >= 10}
norm = lambda g: [x * len(g) / sum(g) for x in g]
C = {k: [st.fmean(c) for c in zip(*map(norm, v))] for k, v in S.items()}
dist = lambda g: min(st.fmean((a - b) ** 2 for a, b in zip(norm(g), c)) ** 0.5 for k, c in C.items() if k[0] == len(g) + 1)
P = defaultdict(list)
real = defaultdict(list)
for r in rows(HERE / "planted.csv"):
    g = [float(x) for x in r["gaps_s"].split()]
    if not 5 <= len(g) <= 9:
        continue
    if r["kind"] == "real":
        real[r["date"]].append(g)
    elif len(P[r["kind"], len(g)]) < 300:
        P[r["kind"], len(g)].append(dist(g))


def pos(g, k):
    d, z = dist(g), P[k, len(g)]
    return sum((x < d) + 0.5 * (x == d) for x in z) / len(z)


runs = [r for r in rows(HERE / "runs.csv") if r["site"] == "BLE" and r["split"] == "held" and r["way"] == "forward" and int(r["clicks"]) <= 10]
for k in ("free", "smooth"):
    e = defaultdict(list)
    for r in runs:
        e[r["encounter"]].append(pos([float(x) / 1000 for x in r["gaps_ms"].split()], k))
    print("recount BLE held out", k, round(st.fmean(st.fmean(v) for v in e.values()), 3), "over runs", round(st.fmean(x for v in e.values() for x in v), 3))
size = sorted(map(len, e.values()), reverse=True)
print("runs per encounter", size)


def flip(x):
    return sum(sum(s * v for s, v in zip(q, x)) >= sum(x) - 1e-12 for q in itertools.product((-1, 1), repeat=len(x))) / 2 ** len(x)


rp = {k: {d: [pos(g, k) for g in v] for d, v in real.items()} for k in ("free", "smooth")}
print("real codas per date", sorted(map(len, real.values()), reverse=True))
for z in (size, size[1:]):
    hit = defaultdict(int)
    for _ in range(4000):
        days = random.choices(list(real), k=len(z))
        ok = []
        for k in rp:
            ok.append(flip([0.5 - st.fmean(random.choices(rp[k][d], k=n)) for d, n in zip(days, z)]) < 0.05)
        hit["free"] += bool(ok[0])
        hit["smooth"] += bool(ok[1])
        hit["both"] += bool(ok[0] and ok[1])
    print("power if every run were a real Caribbean coda, encounters", z, {k: v / 4000 for k, v in hit.items()})
q = lambda v: "median %.2f, 5-95%% %.2f-%.2f" % (st.median(v), sorted(v)[int(0.05 * len(v))], sorted(v)[int(0.95 * len(v))])
for k, v in sorted(S.items()):
    print(
        k[1],
        len(v),
        "duration",
        q([sum(g) for g in v]),
        "first gap",
        round(st.median(g[0] for g in v), 3),
        "last/first three",
        round(st.median(g[-1] / st.fmean(g[:3]) for g in v), 2),
        "shape",
        [round(x, 2) for x in C[k]],
    )
print("real codas the finder returned: duration", q([sum(g) for v in real.values() for g in v]))
print("BLE held-out runs up to 10 clicks: duration", q([float(r["duration_s"]) for r in runs]))

fit = []
for v in real.values():
    for g in v:
        k = min((k for k in C if k[0] == len(g) + 1), key=lambda k: st.fmean((a - b) ** 2 for a, b in zip(norm(g), C[k])))
        d = sorted(map(sum, S[k]))
        fit.append(d[int(0.05 * len(d))] <= sum(g) <= d[int(0.95 * len(d))])
print("real codas the finder returned: duration inside the range of the nearest type", sum(fit), "of", len(fit))
