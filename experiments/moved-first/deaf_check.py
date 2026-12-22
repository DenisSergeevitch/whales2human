"""Second calculation of the calls missing at the surface, no shared code.

Usage: python3 -I experiments/moved-first/deaf_check.py S19A.csv S06_DIR
The clock comes from the written time of tagging. On two dates it is wrong by one hour, so the
whole hour (-1, 0, +1) with the most agreeing calls is taken. A call is heard if the other table
has a coda with as many clicks and a duration within 10 ms, at most 12 s away.
"""
import csv
import glob
import os
import random
import sys
from collections import defaultdict

import scipy.io

random.seed(3)
rows, on = defaultdict(list), {}
for r in csv.DictReader(open(sys.argv[1], newline="")):
    if r["Tag"] != "sw133b":
        rows[r["Tag"]].append((float(r["TsTo"]), float(r["Duration"]), int(float(r["nClicks"]))))
        if r["TagOnTime"].count(":") == 2:
            h, m, s = map(int, r["TagOnTime"].split(":"))
            on.setdefault(r["Tag"], 3600 * h + 60 * m + s)
print("tags without a written time", sorted(set(rows) - set(on)))
total, pairs = defaultdict(lambda: [0, 0]), []
for a in sorted(rows):
    path = glob.glob(os.path.join(sys.argv[2], f"sw??_{a[2:]}prh*.mat"))
    for b in sorted(rows):
        if a == b or a[:-1] != b[:-1] or not path or a not in on or b not in on:
            continue
        m = scipy.io.loadmat(path[0], variable_names=["p", "fs"])
        fs, p = float(m["fs"][0][0]), m["p"][:, 0]
        same = lambda t, w, n: any(n == k and abs(w - v) < .01 and abs(t - u) < 12 for u, v, k in rows[a])
        shift = max((on[b] - on[a] + 3600 * h for h in (0, -1, 1)), key=lambda x: sum(same(t + x, w, n) for t, w, n in rows[b]))
        got = []
        for t, long, n in rows[b]:
            t += shift
            if t < 0 or (t + long + 1) * fs >= len(p):
                continue
            d = [p[int((t + q * long / 5) * fs)] for q in range(6)]
            where = "surface" if min(d) < 2 else "below" if max(d) <= 50 else None
            if where:
                got.append((where, same(t, long, n)))
        n = {w: [sum(h for x, h in got if x == w), sum(x == w for x, _ in got)] for w in ("surface", "below")}
        if n["below"][0] == 0:
            continue
        for w in n:
            total[w][0] += n[w][0]
            total[w][1] += n[w][1]
        print(f"{a} hears {b}: clock {shift:+6d} s  surface {n['surface'][0]}/{n['surface'][1]}  below {n['below'][0]}/{n['below'][1]}")
for w, (h, n) in total.items():
    print(f"{w:8} {h}/{n}  {100 * h / n:.1f}%")
