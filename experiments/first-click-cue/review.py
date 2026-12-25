"""After review of #1362: did a third tag click before the early leavers left, and the pair exposed to sonar. review.py clall.txt. Counts only."""
import sys
from itertools import combinations
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import first_click_cue as f  # noqa: E402

h, cs = f.h, f.cs
SONAR = 29414       # s on the clock of sw19_241a: 16:43 UTC, first sonar run (S164F, Table 3.4; clock zero fitted to S160W depths)
clicks = cs.read(Path(sys.argv[1]))
rows = []
for d, groups in h.NEAR.items():
    for number, g in enumerate(groups):
        for pair in combinations(g, 2):
            two = [{t: g[t] for t in pair}]
            lists = {t: clicks[t][0] + g[t] for t in pair}
            if number:                                          # the stretch of 078c depends on the group
                keep, cs.SPAN = cs.SPAN, {(q[0], 0, q[2]): v for q, v in cs.SPAN.items() if q[1] == number}
            for case in f.joint(clicks, two, d):
                # the case gives the delay and the depth; find its first click again from those
                hit = [(t0, t1) for x, y in (pair, pair[::-1]) for t1, z in zip(lists[y][f.trains(clicks[y][0])], clicks[y][1][f.trains(clicks[y][0])])
                       for t0 in [t1 - case[2]] if z == case[3] and np.abs(lists[x] - t0).min() < 1e-6]
                rows.append((d, number, pair, case, hit[0]))
            if number:
                cs.SPAN = keep
early = [r for r in rows if r[3][3] / f.FAST > r[3][2]]
print(f"{len(rows)} joint starts, second whale gone before the first click of the pair in {len(early)}")
third, open_, loose = 0, 0, {}
with open(sys.argv[1]) as q:                       # every tag of the click file, by date
    next(q)
    for text in q:
        t = text.split()[2].strip('"')
        loose[t] = loose.get(t, 0) + 1
for d, number, pair, case, (t0, t1) in early:
    latest, heard = t1 - case[3] / f.FAST, False
    for g in h.NEAR[d]:
        link = [t for t in g if t in pair]
        for t in g:
            if link and t not in pair:
                when = clicks[t][0] + g[t] - g[link[0]] + h.NEAR[d][number][link[0]]
                heard |= bool(((when >= t0 - f.SILENT) & (when < latest)).any())
    third += heard
    free = [t for t in loose if t.startswith(d) and not any(t in g for g in h.NEAR[d])]
    open_ += bool(free) and not heard
    if free and not heard:
        print(f"  a tag without a clock lists clicks on that date: {d}, " + ", ".join(f"{t} ({loose[t]})" for t in sorted(free)))
    if heard:
        print(f"  a third tag lists clicks before the latest departure: {d}, pair {pair[0][-1]}/{pair[1][-1]}")
print(f"  a third tag clicked before in {third}, not to be checked in {open_}, no earlier click on any tag of the date in {len(early) - third - open_} of {len(early)}")
sonar = [r for r in rows if r[0] == "sw19_241"]
late = [r for r in sonar if r[4][0] > SONAR]
rest = [r for r in rows if r not in late]
print(f"sw19_241: {len(sonar)} joint starts, {len(late)} after the first sonar run. Without those: {sum(r in early for r in rest)} of {len(rest)} gone before the first click")
