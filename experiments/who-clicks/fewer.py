"""fewer.py TABLE.csv CLICKS_DIR META.yaml FILES.txt PROCESSES

How many clicks does it take? Question 2 again, but the whale that is heard later gives only a few of his clicks, and one hydrophone hears them"""
import contextlib
import io
import sys
from collections import defaultdict
from functools import partial
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import voices

spacing, voices.spacing = voices.spacing, lambda cuts: (cuts, 0.0)       # voices.rows now returns the cuts in place of the voice
MANY, DRAWS = (1, 2, 5, 10, 20, 40), 20


def one(job, clicks, meta):
    """For every wanted train of one file: the voices read from few clicks at the hydrophone that has most of them"""
    name, wanted = job
    rng, out = np.random.default_rng(int(name[:10].replace("-", "")) + int(name[12:20].replace("-", ""))), []
    for r in voices.rows(name, clicks, meta):
        key = (r[0], r[1], round(r[6], 3))
        if key in wanted:
            w = max((c for c in r[-14::2] if isinstance(c, np.ndarray)), key=len, default=[])
            for n in MANY:
                if len(w) >= n:
                    out += [(key, n, spacing(np.tile(w[rng.choice(len(w), n, False)], (8, 1)))[0]) for _ in range(DRAWS)]
    return out


if __name__ == "__main__":
    with contextlib.redirect_stdout(io.StringIO()):
        import score as q
    R, v, wanted, cases = q.R, q.v, defaultdict(set), defaultdict(list)
    for s, t, i, j in q.two:
        if q.clear[""][i] and q.clear[""][j] and q.turn(i, j) >= 5 and q.gap(v[i], v[j]) >= q.DIFFER:
            for m in (m for k in (60, 120, 180) for m in q.heard.get((s, t + k), []) if q.clear[""][m] and q.turn(m, i) <= 2 and q.turn(m, j) >= 3):
                cases[R["time"][m], R["site"][m], R["way"][m]].append((v[i], v[j], q.NIGHT[i]))
    start = {voices.when(n): n for n in Path(sys.argv[4]).read_text().split()}
    for k in cases:
        wanted[start[k[0] // 600 * 600]].add(k)
    right = defaultdict(list)
    with Pool(int(sys.argv[5])) as p:
        for r in p.imap_unordered(partial(one, clicks=sys.argv[2], meta=sys.argv[3]), wanted.items()):
            for key, n, ms in r:
                right[n] += [(night, abs(ms - a) < abs(ms - b)) for a, b, night in cases[key]]
    for n in MANY:
        x = np.array(right[n], float).reshape(-1, 2)
        print(f"{n:3d} clicks: right in {x[:, 1].mean():.0%} ({q.span(q.interval(x, lambda y: y[:, 1].mean()))}), {len(x) // DRAWS} cases on {len(set(x[:, 0]))} nights")
