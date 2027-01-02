"""A second program for the score, from the text of plan.md, sharing no code with tide.py. Standard library only, about three minutes.
    python3 -I check.py GULF.zip BEHAV.csv"""
import collections
import csv
import io
import math
import statistics
import sys
import zipfile
from datetime import datetime, timezone

TIDE, SUN = 12.4206012, 12.0
stamp = lambda s, f: datetime.strptime(s, f).replace(tzinfo=timezone.utc).timestamp()


def solve(X, y):
    """squared error left by least squares, by orthogonal columns one after the other"""
    left = y[:]
    done = []
    for c in X:
        c = c[:]
        for _ in range(2):
            for q in done:
                k = sum(a * b for a, b in zip(q, c))
                c = [a - k * b for a, b in zip(c, q)]
        n = math.sqrt(sum(a * a for a in c))
        q = [a / n for a in c]
        k = sum(a * b for a, b in zip(q, left))
        left = [a - k * b for a, b in zip(left, q)]
        done.append(q)
    return sum(a * a for a in left)


def pair(t, p):
    return [[math.cos(2 * math.pi * x / p) for x in t], [math.sin(2 * math.pi * x / p) for x in t]]


def strength(dives):
    t, y = [a for a, _ in dives], [b for _, b in dives]
    base = [[1.0] * len(t)] + pair(t, 24.0) + pair(t, SUN)
    whole = solve(base, y)
    apart = 1 / (t[-1] - t[0])
    step = min(apart / 2, 0.002)
    f = []
    x = 1 / 16
    while x < 1 / 9.5:
        if abs(x - 1 / TIDE) > apart and abs(x - 1 / SUN) > apart:
            f.append(x)
        x += step
    usual = statistics.mean(whole - solve(base + pair(t, 1 / q), y) for q in f) / 2
    return (whole - solve(base + pair(t, TIDE), y)) / usual


def tail(x, df):
    return math.exp(-x / 2) * sum((x / 2) ** i / math.factorial(i) for i in range(df // 2))


whales = {}
z = zipfile.ZipFile(sys.argv[1])
name = next(n for n in z.namelist() if n.endswith("-accessory.csv") and "MACOSX" not in n)
rows = collections.defaultdict(list)
days = {}
for r in csv.reader(io.TextIOWrapper(z.open(name))):
    if r[2] == "timestamp" or not r[3]:
        continue
    d, h = r[2][:10], r[2][11:]
    if d not in days:
        days[d] = stamp(d, "%Y-%m-%d")
    rows[r[7]].append((days[d] + 3600 * int(h[:2]) + 60 * int(h[3:5]) + float(h[6:]), -float(r[3])))
for k, v in rows.items():
    v.sort()
    run, found = [], []
    for s in v + [(v[-1][0] + 1e6, 0.0)]:
        if run and (s[1] < 10 or s[0] - run[-1][0] > 60):
            top = max(b for _, b in run)
            low = [(a, b) for a, b in run if b >= 0.7 * top]
            m = statistics.median(b for _, b in low)
            if m > 250:
                found.append((statistics.median(a for a, _ in low) / 3600, m))
            run = []
        if s[1] >= 10:
            run.append(s)
    whales[k] = found
lists = collections.defaultdict(set)
for r in csv.DictReader(open(sys.argv[2])):
    if r["Species"] == "Sperm whale" and r["What"] == "Dive" and r["DepthMin"] and float(r["DepthMin"]) > 250:
        lists[r["Ptt"]].add(((stamp(r["Start"], "%m/%d/%Y %H:%M") + stamp(r["End"], "%m/%d/%Y %H:%M")) / 7200, float(r["DepthMin"])))
whales.update({k: sorted(v) for k, v in lists.items()})
kept = {k: v for k, v in whales.items() if len(v) >= 50 and v[-1][0] - v[0][0] >= 120}
x = {k: strength(v) for k, v in sorted(kept.items())}
for k in x:
    print(f"{k}: {len(kept[k])} dives, strength {x[k]:.2f}")
s = sorted(x.values())
gulf = [x[k] for k in x if k in rows]
print(f"all {len(s)}: strength {sum(s):.2f}, p {tail(sum(s), 2 * len(s)):.4f}; without the strongest, p {tail(sum(s[:-1]), 2 * len(s) - 2):.4f}; Gulf {sum(gulf):.2f}, p {tail(sum(gulf), 2 * len(gulf)):.5f}")
