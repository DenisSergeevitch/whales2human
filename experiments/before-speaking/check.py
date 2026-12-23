"""Second calculation, no shared code. Usage: check.py S19A.csv S06_DIR

Medians of the windows, moments every 3 s, dates as units, sign flips.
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

calls, own_all = defaultdict(list), defaultdict(list)
for r in csv.DictReader(open(sys.argv[1], newline="")):
    if r["Tag"] == "sw133b":
        continue
    vector = [float(r[f"ICI{i}"] or 0) for i in range(1, 41)]
    calls[r["Tag"]].append((float(r["TsTo"]), r["Focal"][:1], vector))
    if r["Focal"][:1] == "1":
        own_all[r["Tag"][:-1]].append((r["Tag"], vector))
out = defaultdict(lambda: defaultdict(list))
for tag, c in calls.items():
    path = glob.glob(os.path.join(sys.argv[2], f"sw??_{tag[2:]}prh*.mat"))
    if not path:
        continue
    m = scipy.io.loadmat(path[0], variable_names=["p", "Aw", "fs"])
    fs, depth, acc = float(m["fs"][0][0]), m["p"][:, 0], m["Aw"].tolist()
    own = [t for t, f, _ in c if f == "1"]
    others = [t for t, f, _ in c if f == "0"]
    block, saved = {}, {}

    def mean(s):
        if s not in block:
            rows = acc[round(s * fs):round((s + 1) * fs)]
            block[s] = [st.fmean(x) for x in zip(*rows)]
        return block[s]

    def score(t):
        if t not in saved:
            saved[t] = None
            if t > 32 and (t + 8) * fs < len(depth) and min(depth[round((t - 31) * fs):round((t + 1) * fs)]) >= 2:
                turn, push = [], []
                for s in range(t - 30, t - 1):
                    u, v = mean(s), mean(s + 1)
                    a, b = math.hypot(*u), math.hypot(*v)
                    turn.append(math.acos(max(-1, min(1, sum(x * y for x, y in zip(u, v)) / a / b))))
                    push.append(abs(a - b))
                pair = [(st.median(x[-5:]), st.median(x[:20])) for x in (turn, push)]
                if all(math.isfinite(x) and math.isfinite(y) and x > 0 and y > 0 for x, y in pair):
                    saved[t] = [math.log(x / y) for x, y in pair]
        return saved[t]

    alone = lambda t, after: not any(t - 32 <= x < t + after for x in own)
    busy = lambda t: any(t - 15 <= x < t for x in others)
    for on, f, vector in c:
        a = int(on)
        if f == "1" and any(n != tag and max(map(abs, (x - y for x, y in zip(v, vector)))) < .002 for n, v in own_all[tag[:-1]]):
            continue
        if f not in "01" or not f or not alone(a, 0 if f == "1" else 7) or score(a) is None:
            continue
        near = [score(t) for t in range(a - 300, a + 301, 3) if abs(t - a) > 40 and t > 32 and (t + 8) * fs < len(depth)
                and abs(depth[round(t * fs)] - depth[round(a * fs)]) <= 100 and busy(t) == busy(a) and alone(t, 7)]
        near = [x for x in near if x]
        if len(near) >= 5:
            for i in range(2):
                out[f, i][tag[:-1]].append(score(a)[i] - st.fmean(x[i] for x in near))
for (f, i), days in sorted(out.items(), reverse=True):
    v = [st.fmean(x) for x in days.values()]
    flips = [abs(sum(x * s for x, s in zip(v, q))) for q in itertools.product((1, -1), repeat=len(v))]
    print(f"{'own calls' if f == '1' else 'others':10} {('tilt', 'slow push')[i]:10} calls {sum(map(len, days.values())):3} dates {len(v):2}  x{math.exp(st.fmean(v)):.2f}  above one {sum(x > 0 for x in v)}  p {sum(q >= abs(sum(v)) - 1e-12 for q in flips) / len(flips):.4f}")
