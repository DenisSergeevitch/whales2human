"""After review: overlaps counted once, and an interval that draws whole runs of calls.

Usage: python3 -I experiments/covered/runs.py S19A.csv S06_DIR
Runs score.py and reads its table r. A run is a stretch of calls of one date less than a given time apart.
"""
import contextlib
import io
import pathlib
import sys

import numpy as np
import pandas as pd

code = (pathlib.Path(__file__).with_name("score.py")).read_text()
old = "rows.append((a, b, a[:-1], y.Focal.values[k] == 1, kind, strict[k], loose[k]))"
new = "w = np.abs(o1 - on[k]).argmin() if len(o1) else -1\n        rows.append((a, b, a[:-1], y.Focal.values[k] == 1, kind, strict[k], loose[k], on[k], o1[w] - on[k] if w >= 0 else np.nan))"
assert code.count(old) == 1 and code.count('columns="a b day own kind strict loose".split()') == 1
code = code.replace(old, new).replace('columns="a b day own kind strict loose".split()', 'columns="a b day own kind strict loose on lead".split()')
space = {"__name__": "score"}
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(code, "score.py", "exec"), space)
r = space["r"]
# one clock for each date: the first tag of the pair in alphabetical order
first = r.groupby("day").a.min()
clock = {}
for (a, b), g in r.groupby(["a", "b"]):
    clock[a, b] = 0.0
own = r[r.own & r.kind.isin(["covered", "free"])].copy()
cover = own[own.kind == "covered"]
print(f"overlapping calls {len(cover)}; the two calls start apart by at most {cover.lead.abs().max():.2f} s")
for (a, b), g in cover.groupby(["a", "b"]):
    print(f"  {a} hears {b}: {len(g)} calls from {g.on.min():.0f} to {g.on.max():.0f} s, starts apart {sorted(g.lead.abs().round(2).tolist())}")
events = sum(len(g) for (a, b), g in cover.groupby(["a", "b"]) if a < b)
other = sum(len(g) for (a, b), g in cover.groupby(["a", "b"]) if a > b)
print(f"seen from the first tag {events}, from the second {other}: the same overlaps")
rng = np.random.default_rng(4)
for width in (5, 60):
    parts = []
    for (a, b), g in own.sort_values("on").groupby(["a", "b"]):
        run = (g.on.diff() > width).cumsum()
        parts += [(a[:-1], q.kind.values == "covered", q.strict.values.astype(float)) for _, q in g.groupby(run)]
    days = sorted({d for d, *_ in parts})

    def diff(sets):
        out, weight = [], []
        for d in days:
            c = np.concatenate([x for q, x, _ in sets if q == d] or [np.zeros(0, bool)])
            v = np.concatenate([x for q, _, x in sets if q == d] or [np.zeros(0)])
            if c.any() and (~c).any():
                out.append(v[c].mean() - v[~c].mean())
                weight.append(c.sum())
        return np.average(out, weights=weight) if out else np.nan

    draws = []
    for _ in range(4000):
        some = []
        for d in days:
            mine = [q for q in parts if q[0] == d]
            some += [mine[i] for i in rng.integers(len(mine), size=len(mine))]
        draws.append(diff(some))
    lo, hi = np.nanquantile(draws, [.025, .975])
    print(f"runs of calls less than {width} s apart: {len(parts)} runs, {100 * diff(parts):+.0f} points ({100 * lo:+.0f} to {100 * hi:+.0f})")
far = r[~r.own & (r.kind == "covered") & (r.lead.abs() > .5)]
print(f"post hoc, calls of other whales on the second tag that overlap and start more than 0.5 s apart: listed {int(far.loose.sum())} of {len(far)}")
