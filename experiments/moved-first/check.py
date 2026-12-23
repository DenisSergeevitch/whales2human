"""Second calculation, no shared code. Usage: check.py S19A.csv S06_DIR

Five-second windows, depth within 50 m, dates as units, sign flips.
"""
import csv
import glob
import itertools
import math
import os
import statistics as st
import sys
from collections import defaultdict

import scipy.io

calls = defaultdict(list)
for r in csv.DictReader(open(sys.argv[1], newline="")):
    if r["Tag"] != "sw133b":
        calls[r["Tag"]].append((float(r["TsTo"]), float(r["TsTo"]) + float(r["Duration"]), r["Focal"]))
scores = defaultdict(lambda: defaultdict(list))
for tag, c in calls.items():
    path = glob.glob(os.path.join(sys.argv[2], f"sw??_{tag[2:]}prh*.mat"))
    if not path:
        continue
    m = scipy.io.loadmat(path[0])
    fs = float(m["fs"][0][0])
    n = int(len(m["p"]) / fs) - 1
    pick = lambda name, s: float(m[name][min(int(round(s * fs)), len(m[name]) - 1)][0])
    depth, pitch, head = ([pick(k, s) for s in range(n)] for k in ("p", "pitch", "head"))
    acc = m["Aw"]
    c.sort()
    ends = sorted(b for _, b, _ in c)
    age, j, last = [None] * n, 0, None
    for s in range(n):
        while j < len(ends) and ends[j] <= s:
            last = ends[j]
            j += 1
        age[s] = None if last is None else s - last

    def moves(s):
        """Turning, effort and depth change in the five seconds that end one second before s."""
        turn = effort = dive = 0
        for a in range(s - 6, s - 1):
            dot = math.sin(pitch[a]) * math.sin(pitch[a + 1]) + math.cos(pitch[a]) * math.cos(pitch[a + 1]) * math.cos(head[a] - head[a + 1])
            turn += math.acos(max(-1, min(1, dot)))
            dive += abs(depth[a + 1] - depth[a])
            for q in range(5):
                u, v = acc[int(round((a + q / 5) * fs))], acc[int(round((a + (q + 1) / 5) * fs))]
                effort += math.dist(u, v)
        return turn, effort, dive

    saved = {}
    for on, _, focal in c:
        s = int(on)
        if focal not in ("0", "0.0") or not 20 < s < n - 20 or age[s] is None or age[s] < 10:
            continue
        around = [q for q in range(max(20, s - 300), min(n, s + 301)) if abs(q - s) > 15 and age[q] is not None and age[q] >= 10
                  and .5 <= age[q] / age[s] <= 2 and abs(depth[q] - depth[s]) <= 50]
        for q in around + [s]:
            if q not in saved:
                saved[q] = moves(q)
        around = [q for q in around if all(map(math.isfinite, saved[q]))]
        if len(around) < 30 or not all(map(math.isfinite, saved[s])):
            continue
        for i in range(3):
            v = saved[s][i]
            scores[i][tag[:-1]].append(sum((saved[q][i] < v) + .5 * (saved[q][i] == v) for q in around) / len(around) - .5)
for i, name in enumerate(("turning", "effort", "depth")):
    day = [st.fmean(v) for v in scores[i].values()]
    flips = [abs(sum(a * b for a, b in zip(day, s))) for s in itertools.product((1, -1), repeat=len(day))]
    p = sum(f >= abs(sum(day)) - 1e-12 for f in flips) / len(flips)
    print(f"{name:8} starts {sum(map(len, scores[i].values()))}  dates {len(day)}  mean of dates {100 * st.fmean(day):+.1f} rank points  above zero {sum(d > 0 for d in day)}  p {p:.4f}")
