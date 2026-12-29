"""How much of A could one whale heard again give? The estimate of @abarsegov in review of #4020, computed anew. After the score; an estimate, no bound."""
import csv
import gzip

import numpy as np

from score import FAR, NEAR, Trains

T = Trains()
R = list(csv.DictReader(gzip.open("clear-trains.csv.gz", "rt")))
start, end = (np.array([float(r[k]) for r in R]) for k in ("start", "end"))
assert len(R) == len(T.y)
by = {}
for k, r in enumerate(R):
    by.setdefault(r["file"], []).append(k)
turn = np.array([(i, j) for g in by.values() for a, i in enumerate(g) for j in g[a + 1:] if end[i] < start[j] or end[j] < start[i]]).T
d = lambda p: abs(T.sp[p[0]] - T.sp[p[1]])
near, long = T.pairs(NEAR), T.pairs((120, 720))
alike = {k: (d(p) <= 0.04).mean() for k, p in (("0.5 to 3.1 h", near), ("5 to 30 days", long), ("one recording, in turn", tuple(turn)))}
print("sizes within 0.04 ms:", ", ".join(f"{k} {v:.1%}" for k, v in alike.items()))
base = alike["5 to 30 days"]
# one whale reads within 0.04 ms again as often as trains in turn in one recording, or as often as that less chance
for how, again in (("low", alike["one recording, in turn"]), ("high", alike["one recording, in turn"] - base)):
    r = (alike["0.5 to 3.1 h"] - base) / again
    print(f"{how}: share of near pairs that are one whale come back {r:.0%}")
    for least in (0.15, 0.3, 1.0):
        # of the pairs of one recording in turn, this share reads at least so far apart
        apart = (d(tuple(turn)) >= least).mean()
        within = (d(tuple(turn)) < FAR).mean()
        for name, far in (("as trains in turn", apart),):
            q = r * far / (d(near) >= least).mean()
            print(f"  at least {least} ms apart: {q:.0%} could be one whale, giving {0.67 * q:+.2f} of the likeness at +0.67 for a whale with itself")
    print(f"  trains in turn read within {FAR} ms: {within:.0%}")
