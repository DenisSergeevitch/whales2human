"""soon.py TABLE.csv CLICKS_DIR META.yaml FILES.txt PROCESSES

How soon can we tell who clicks? Question 2 again, but of the later whale only the first usable clicks of the minute are read, at the first hydrophone of the group.
Nobody looks beforehand whether his whole minute can be read. Asked for by @storozhukkk, added after the score, no vote"""
import contextlib
import io
import sys
from collections import defaultdict
from functools import partial
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import voices

spacing, trains, heard = voices.spacing, voices.trains, []
MANY = (5, 10, 20)


def tapped(*a):
    heard[:] = trains(*a)
    return iter(heard)


voices.trains, voices.spacing = tapped, lambda cuts: (cuts, 0.0)          # voices.rows now returns the cuts in place of the voice


def one(job, clicks, meta):
    """For every wanted train of one file: usable clicks, then for the first few of them the voice, its quality and the seconds from the first click of the train"""
    name, wanted = job
    out, rows = [], voices.rows(name, clicks, meta)
    with np.load(Path(clicks) / f"{name[:20]}.npz") as z:
        for r, (_, a, g, _) in zip(rows, heard):
            key = (r[0], r[1], round(r[6], 3))
            if key in wanted:
                cuts, kept = r[-14 + 2 * a], z[f"k{a}"]
                t = z[f"t{a}"][kept[np.isin(kept, g[a])]]
                assert len(t) == len(cuts) and (np.diff(t) > 0).all()
                out.append((key, len(cuts), {n: (*spacing(np.tile(cuts[:n], (8, 1))), t[n - 1] - z[f"t{a}"][g[a]].min()) for n in MANY if len(cuts) >= n}))
    return out


if __name__ == "__main__":
    with contextlib.redirect_stdout(io.StringIO()):
        import score as q
    R, v, wanted, cases = q.R, q.v, defaultdict(set), []
    start = {voices.when(n): n for n in Path(sys.argv[4]).read_text().split()}
    for s, t, i, j in q.two:
        if q.clear[""][i] and q.clear[""][j] and q.turn(i, j) >= 5 and q.gap(v[i], v[j]) >= q.DIFFER:
            for m in (m for k in (60, 120, 180) for m in q.heard.get((s, t + k), []) if q.turn(m, i) <= 2 and q.turn(m, j) >= 3):
                key = R["time"][m], R["site"][m], R["way"][m]
                wanted[start[key[0] // 600 * 600]].add(key)
                cases.append((key, v[i], v[j], q.NIGHT[i], q.clear[""][m]))
    read = {}
    with Pool(int(sys.argv[5])) as p:
        for x in p.imap_unordered(partial(one, clicks=sys.argv[2], meta=sys.argv[3]), wanted.items()):
            read.update({key: (many, first) for key, many, first in x})
    print(f"{len(cases)} cases if the later minute need not be readable, {len({c[0] for c in cases})} later trains; it is readable in {sum(c[4] for c in cases)}")
    for n in MANY:
        x = np.array([(night, abs(ms - a) < abs(ms - b), quality >= q.CLEAR, late, whole) for key, a, b, night, whole in cases if n in read[key][1] for ms, quality, late in [read[key][1][n]]], float)
        tell = lambda k: f"{x[k, 1].sum():.0f} of {k.sum()} ({x[k, 1].mean():.0%}, {q.span(q.interval(x[k], lambda y: y[:, 1].mean()))})"
        every, clear = np.ones(len(x), bool), x[:, 2] == 1
        print(f"first {n} usable clicks: he gives as many in {len(x)} of {len(cases)} ({len(x) / len(cases):.0%}); right in {tell(every)}; the last of them comes {np.median(x[:, 3]):.0f} s after his first click in the middle case, {np.quantile(x[:, 3], .9):.0f} s in nine of ten")
        print(f"    these few clicks are clear by the same limit in {clear.sum()} ({clear.sum() / len(cases):.0%} of all): right in {tell(clear)}; the whole minute was readable: {tell(x[:, 4] == 1)}, not: {tell(x[:, 4] == 0)}")
