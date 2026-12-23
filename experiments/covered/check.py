"""Second calculation, no shared code. Usage: check.py S19A.csv S06_DIR

The clock is the median of copies nearest in time to each call. Copies and listed calls are
matched by the times of first and last click.
"""
import csv
import glob
import os
import statistics as st
import sys
from collections import Counter, defaultdict

import scipy.io

tag_rows = defaultdict(list)
for r in csv.DictReader(open(sys.argv[1], newline="")):
    if r["Tag"] != "sw133b":
        tag_rows[r["Tag"]].append((float(r["TsTo"]), float(r["Duration"]), int(float(r["nClicks"])), r["Focal"][:1] == "1"))
tally = defaultdict(Counter)
for a, x in sorted(tag_rows.items()):
    path = glob.glob(os.path.join(sys.argv[2], f"sw??_{a[2:]}prh*.mat"))
    for b, y in sorted(tag_rows.items()):
        if a == b or a[:-1] != b[:-1] or not path:
            continue
        lags = [(t - u, u) for t, w, n, _ in x for u, v, k, _ in y if n == k and abs(w - v) < .003]
        votes = Counter(round(q[0]) for q in lags)
        if not votes or votes.most_common(1)[0][1] < 5:
            continue
        best = votes.most_common(1)[0][0]
        lags = [q for q in lags if abs(q[0] - best) < 1.5]
        m = scipy.io.loadmat(path[0], variable_names=["p", "fs"])
        fs, p = float(m["fs"][0][0]), m["p"][:, 0]
        for u, v, k, own in y:
            if not own:
                continue
            clock = st.median(q[0] for q in sorted(lags, key=lambda q: abs(q[1] - u))[:9])
            on, off = u + clock, u + clock + v
            if on < 0 or off * fs + fs >= len(p):
                continue
            z = p[int(on * fs):int(off * fs) + 1]
            if min(z) < 2 or max(z) > 200:
                continue
            if any(mine and n == k and abs(t - on) < .6 and abs(w - v) < .003 for t, w, n, mine in x):
                continue
            hit = any(not mine and abs(t - on) < .6 and abs(t + w - off) < .6 for t, w, n, mine in x)
            over = any(mine and t < off and t + w > on for t, w, n, mine in x)
            tally[a[:-1]]["covered" if over else "not covered", hit] += 1
for name, c in list(tally.items()) + [("all", sum(tally.values(), Counter()))]:
    print(name, ", ".join(f"{k} {c[k, True]}/{c[k, True] + c[k, False]}" for k in ("covered", "not covered")))
