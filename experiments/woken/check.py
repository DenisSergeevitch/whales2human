"""Second calculation, no shared code. Usage: check.py S19A.csv S06_DIR"""
import csv
import glob
import itertools
import math
import os
import statistics as st
import sys
from collections import defaultdict

import scipy.io

calls, day = defaultdict(list), defaultdict(list)
for r in csv.DictReader(open(sys.argv[1], newline="")):
    calls[r["Tag"]].append((float(r["TsTo"]), float(r["TsTo"]) + float(r["Duration"]), r["Focal"][:1]))
for tag, c in calls.items():
    path = glob.glob(os.path.join(sys.argv[2], f"sw??_{tag[2:]}prh*.mat"))
    if tag == "sw133b" or not path:
        continue
    m = scipy.io.loadmat(path[0], variable_names=["p", "Aw", "fs"])
    fs, depth, acc = float(m["fs"][0][0]), m["p"][:, 0], m["Aw"].tolist()
    c.sort()
    own = [a for a, _, f in c if f == "1"]
    saved = {}

    def work(a, b):
        """Mean change of acceleration over 0.2 s between two times, or None at the surface."""
        if (a, b) not in saved:
            i, j, k = round(a * fs), round(b * fs), round(fs / 5)
            ok = i > 0 and j + k < len(acc) and min(depth[i:j]) >= 2
            v = [math.dist(acc[q], acc[q + k]) for q in range(i, j, k)] if ok else [math.nan]
            saved[a, b] = st.fmean(v) if all(map(math.isfinite, v)) else None
        return saved[a, b]

    def change(a, e):
        x, y = work(a - 17, a - 1), work(e + 1, e + 33)
        return math.log(y / x) if x and y else None

    for i, (a, e, f) in enumerate(c):
        past = [b for _, b, _ in c[:i]]
        if f != "0" or not past or a - max(past) < 10 or any(a - 10 < o < e + 34 for o in own):
            continue
        got, still = change(round(a), round(e)), []
        for s in range(round(a) - 300, round(a) + 301, 5):
            before = [b for x, b, _ in c if x <= s]
            if abs(s - a) > 40 and s > 20 and before and .5 <= (s - max(before)) / (a - max(past)) <= 2 and s - max(before) >= 10 and not any(s - 10 < o < s + 34 for o in own):
                if s * fs < len(depth) and abs(depth[round(s * fs)] - depth[round(a * fs)]) <= 100 and (v := change(s, s)) is not None:
                    still.append(v)
        if got is not None and len(still) >= 5:
            day[tag[:-1]].append(got - st.fmean(still))
v = [st.fmean(x) for x in day.values()]
flips = [sum(x * s for x, s in zip(v, q)) for q in itertools.product((1, -1), repeat=len(v))]
print(f"silent listener: starts {sum(map(len, day.values()))}, dates {len(v)}, effort x{math.exp(st.fmean(v)):.2f} by dates, above one on {sum(x > 0 for x in v)}, two-sided p {sum(abs(f) >= abs(sum(v)) - 1e-12 for f in flips) / len(flips):.4f}")
