"""Second program, no shared code and no formula. The chance that a hunt ends within ten minutes is read from a table: how often it did in the other seas at the same
minute (steps of 3) and the same share of the greatest depth (three classes). second.py clall.txt"""
import collections
import csv
import os
import random
import sys

here = os.path.dirname(os.path.abspath(__file__))
bad = set(open(os.path.join(here, "exposed.txt")).read().split())
clicks = collections.defaultdict(set)
with open(sys.argv[1]) as f:
    next(f)
    for row in csv.reader(f, delimiter=" "):
        if row[2] not in bad and row[3] != "NA":
            clicks[row[2]].add((float(row[1]), float(row[3])))
SEAS = {"pm10": "Azores", "pm13": "Kaikoura", "sw01": "Gulf", "sw02": "Gulf", "sw03": "Gulf", "sw14": "Dominica", "sw15": "Dominica", "sw17": "Dominica", "sw05": "Norway",
        "sw09": "Norway", "sw10": "Norway", "sw19": "Azores", "sw20": "Azores", "sw21": "Azores", "sw16": "Dominica", "sw18": "Azores"}
ODD = {"sw01_265": "Mediterranean", "sw03_247": "Mediterranean", "sw03_249": "Mediterranean", "sw03_253": "Mediterranean", "sw03_197": "Delaware", "sw03_201": "Delaware", "sw03_202": "Delaware",
       "sw03_206": "Delaware", "sw03_207": "Delaware", "sw16_131": "Norway", "sw19_253": "Norway", "sw19_259": "Norway", "sw18_083": "Dominica", "sw18_140": "Dominica", "sw18_143": "Dominica"}
cases = []                                   # sea, date, minute, depth class, at depth, ended
for tag, c in clicks.items():
    c, date = sorted(c), tag[:8]
    place = "Norway" if tag == "sw16_134a" else ODD.get(date, SEAS[tag[:4]])
    runs, run = [], [c[0]]
    for x in c[1:]:
        if x[0] - run[-1][0] > 480:
            runs.append(run)
            run = []
        run.append(x)
    runs = [r for r in runs + [run] if len(r) > 301]
    for r in runs[1:-1]:
        t0, t1, k, top, seen = r[0][0], r[-1][0], 0, 0., []
        for minute in range(1, int((t1 - t0) / 60) + 1):
            now = t0 + 60 * minute
            while k < len(r) and r[k][0] <= now:
                top, k = max(top, r[k][1]), k + 1
            seen.append(r[k - 1][1])
            if now - r[k - 1][0] > 30:
                continue
            z, back = r[k - 1][1], next(x[1] for x in reversed(r[:k]) if x[0] <= max(t0, now - 120))
            share = z / top if top > 50 else 1
            cases.append((place, tag[:-1] if tag != "sw16_134ad" else "sw16_134d", minute, 0 if share < .5 else 1 if share < .8 else 2,
                          minute >= 10 and share >= .8 and back - z < 50, t1 - now <= 600))


def table(rows):
    n, date = collections.defaultdict(lambda: [0, 0]), collections.Counter(x[1] for x in rows)
    for s, day, m, c, _, y in rows:
        for key in ((min(m, 75) // 3, c), min(m, 75) // 3, None):
            n[key][0] += y / date[day]
            n[key][1] += 1 / date[day]
    return n


def look(n, m, c):
    base = n[None][0] / n[None][1]
    row = n.get(min(m, 75) // 3, [0, 0])
    wide = (row[0] + .5 * base) / (row[1] + .5)
    cell = n.get((min(m, 75) // 3, c), [0, 0])
    return (cell[0] + .2 * wide) / (cell[1] + .2), base


random.seed(4)
for name, rows in (("all moments", cases), ("still at the hunting depth", [x for x in cases if x[4]])):
    e = collections.defaultdict(lambda: [0, 0, 0])
    for sea in sorted({x[0] for x in rows}):
        n = table([x for x in rows if x[0] != sea])
        for s, day, m, c, _, y in rows:
            if s == sea:
                p, q = look(n, m, c)
                v = e[sea, day]
                v[0], v[1], v[2] = v[0] + (p - y) ** 2, v[1] + (q - y) ** 2, v[2] + 1
    E = {k: (a / c, b / c) for k, (a, b, c) in e.items()}
    gain = lambda keys: 1 - sum(E[k][0] for k in keys) / sum(E[k][1] for k in keys)
    by = collections.defaultdict(list)
    for k in E:
        by[k[0]].append(k)
    draw = sorted(gain([random.choice(v) for v in by.values() for _ in v]) for _ in range(2000))
    print(f"{name}: {len(rows)} moments, {len(E)} dates, error taken off {gain(list(E)):+.1%} (95% {draw[50]:+.1%} to {draw[1949]:+.1%}); " + ", ".join(f"{s} {gain(v):+.0%}" for s, v in sorted(by.items())))
