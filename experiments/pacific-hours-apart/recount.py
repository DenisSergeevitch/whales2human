"""The planned numbers again from the text of plan.md, plain Python, no numpy, nothing shared with score.py.

    python3 -I recount.py pieces.csv
    python3 -I recount.py pieces.csv 0.8      after the score: only paces below 0.8 s, against their own mean"""
import collections
import csv
import datetime as dt
import math
import random
import sys

LIMIT = float(sys.argv[2]) if len(sys.argv) > 2 else 1.2
rows = collections.defaultdict(list)
for r in csv.DictReader(open(sys.argv[1])):
    if r["pace"] and float(r["pace"]) < LIMIT:
        when, site = dt.datetime.fromisoformat(r["utc"]), r["deployment"].split("_")[0]
        if site != "crosssm" and not (site == "hawaii" and when.month in {12, 1, 2, 3, 4}):
            rows[r["deployment"]].append((when.timestamp() if when.tzinfo else (when - dt.datetime(2005, 1, 1)).total_seconds(), math.log(float(r["pace"]))))

pairs = {"near": [], "days": []}                       # (week, deployment, i, j)
value = {}
for d, v in rows.items():
    v.sort()
    usual = math.fsum(p for _, p in v) / len(v)
    for i, (s, p) in enumerate(v):
        value[d, i] = p - usual
        for j in range(i + 1, len(v)):
            hours = (v[j][0] - s) / 3600
            for name, lo, hi in (("near", .9, 3.1), ("days", 24, 72)):
                if lo <= hours <= hi:
                    pairs[name].append(((d, int(s // 604800)), (d, i), (d, j)))
weeks = sorted({(d, int(s // 604800)) for d, v in rows.items() for s, _ in v})


def by_week(P):
    seen = collections.Counter(k for _, a, b in P for k in (a, b))
    top, low = collections.defaultdict(float), collections.defaultdict(float)
    for w, a, b in P:
        g = (seen[a] * seen[b]) ** -.5
        top[w] += g * value[a] * value[b]
        low[w] += g * (value[a] ** 2 + value[b] ** 2) / 2
    return top, low


near, days = by_week(pairs["near"]), by_week(pairs["days"])
q = lambda s, W: sum(s[0].get(w, 0) for w in W) / sum(s[1].get(w, 0) for w in W)
a, b = q(near, weeks), q(near, weeks) - q(days, weeks)
rng, A, B = random.Random(7), [], []
for _ in range(4000):
    W = rng.choices(weeks, k=len(weeks))
    x = q(near, W)
    A.append(x), B.append(x - q(days, W))
A.sort(), B.sort()
print(sum(map(len, rows.values())), "pieces,", len(pairs["near"]), "near pairs in", len({p[0] for p in pairs["near"]}), "weeks,", len(pairs["days"]), "day pairs")
print(f"A {a:+.3f} ({A[100]:+.3f} to {A[3899]:+.3f})")
print(f"B {b:+.3f} ({B[100]:+.3f} to {B[3899]:+.3f})")
