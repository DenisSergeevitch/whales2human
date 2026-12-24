"""Chosen after the score: do codas come before two whales leave together? codas.py S06 s19a.csv   Counts only."""
import csv
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import left_before_click as m  # noqa: E402

tags, codas = m.pressure(Path(sys.argv[1])), defaultdict(list)
with open(sys.argv[2]) as f:
    for r in csv.DictReader(f):
        codas[r["Tag"][2:]].append(float(r["TsTo"]))       # tag names there carry no year: sw061b
assert all(codas[t[5:]] for t in tags if t != "sw15_061c"), "no codas found for a tag"
dives = {t: m.departures(*v) for t, v in tags.items()}
rows, both_up, with_coda = [], 0, 0
for d in m.DATES:
    g = m.cs.SHARED_CLICKS[d][0]
    until = {t: m.cs.SPAN.get((d, 0, t), (0, np.inf))[1] for t in g}
    for x in g:
        for y in g:
            if x == y:
                continue
            heard = np.sort(np.concatenate([np.array([c for c in codas[t[5:]] if c <= until[t]]) + g[t] for t in (x, y)]))
            (px, fx), (py, fy) = tags[x], tags[y]
            if x < y:                                       # minutes with both whales above 10 m
                for k in range(int(max(g[x], g[y])) // 60 + 2, int(min(g[t] + min(len(tags[t][0]) / tags[t][1], until[t]) for t in (x, y))) // 60):
                    if all((p[int((60 * k - g[t]) * fs):int((60 * k + 60 - g[t]) * fs)] < m.SURFACE).all() for t, (p, fs) in ((x, tags[x]), (y, tags[y]))):
                        both_up += 1
                        with_coda += ((heard >= 60 * k) & (heard < 60 * k + 60)).any()
            deep = np.flatnonzero(py > 50) / fy
            for leave in dives[x]:
                at = leave + g[x] - g[y]
                nxt = dives[y][dives[y] >= at]
                if leave > until[x] or not 0 <= at < len(py) / fy or not len(nxt) or nxt[0] > until[y]:
                    continue
                came = deep[deep < nxt[0]]
                if len(came) and came[-1] <= at:
                    rows.append((nxt[0] - at < 60, heard - leave - g[x]))
for name, joint in (("joint", True), ("alone", False)):
    use = [h for j, h in rows if j == joint]
    print(f"  {name}: {len(use)} departures. With a coda on either tag in the last " + ", ".join(
        f"{s} s: {sum(((h >= -s) & (h < 0)).any() for h in use)}" for s in (60, 120, 300, 600)) + f"; in the 60 s after: {sum(((h >= 0) & (h < 60)).any() for h in use)}")
print(f"  minutes with both whales above 10 m: {both_up}, with a coda {with_coda} ({with_coda / both_up:.1%}), so {len(rows) * with_coda / both_up:.1f} of {len(rows)} last minutes expected")
