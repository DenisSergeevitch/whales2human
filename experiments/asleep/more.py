"""After the scores: are all dives of these pairs in step, or the rest dives only? And when are calls listed?

Usage: python3 -I experiments/asleep/more.py S06_DIR S19A.csv
"""
import importlib.util
import pathlib
import sys

import numpy as np
import pandas as pd

spec = importlib.util.spec_from_file_location("rest", pathlib.Path(__file__).with_name("rest.py"))
rest = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rest)
folder, table = sys.argv[1], pd.read_csv(sys.argv[2])
PAIRS = {("sw090a", "sw090b"): 1449.7, ("sw100a", "sw100b"): 2751.0, ("sw078a", "sw078b"): 1224.22}


def dives(tag):
    """Leaves the surface (last second above 1.5 m), comes back, deepest point and kind of every dive below 5 m."""
    z, pitch = rest.load(rest.find(folder, tag))
    r = rest.rests(z, pitch)
    under = np.r_[0, (z > 1.5).astype(int), 0]
    e = np.diff(under)
    out = []
    for a, b in zip(np.flatnonzero(e == 1), np.flatnonzero(e == -1)):
        top = z[a:b].max()
        if top > 5 and b - a > 60:
            kind = "rest" if any(a <= s < b for s in r.start) else "deep" if top > 200 else "other"
            out.append((a, b, top, kind))
    return pd.DataFrame(out, columns=["start", "end", "top", "kind"]), len(z)


moves = np.r_[np.arange(180, 1201, 5), -np.arange(180, 1201, 5)]
for (a, b), offset in PAIRS.items():
    (x, nx), (y, ny) = dives(a), dives(b)
    y["start"] += offset
    y["end"] += offset
    lo, hi = max(0, offset), min(nx, ny + offset)
    x, y = (q[(q.start > lo + 1200) & (q.start < hi - 1200)] for q in (x, y))
    print(f"{a} and {b}")
    for kind in ("rest", "other", "deep"):
        u = x[x.kind == kind]
        if len(u) and len(y):
            far = lambda s, t: np.abs(np.asarray(s)[:, None] - np.asarray(t)).min(1)
            now, back = far(u.start, y.start), far(u.end, y.end)
            null = np.mean([far(u.start, y.start + m) <= 30 for m in moves])
            print(f"  {kind:5} dives of {a} {len(u):2}: partner leaves within 30 s {np.sum(now <= 30):2} (moved {null * len(u):.1f}), median distance {np.median(now):.0f} s; partner is back within 30 s {np.sum(back <= 30):2}, median {np.median(back):.0f} s")
    u, v = x[x.kind == "rest"], y[y.kind == "rest"]
    if not len(u) or not len(v):
        continue
    first, last = min(u.start.min(), v.start.min()), max(u.end.max(), v.end.max())
    for tag, move in ((a, 0), (b, offset)):
        t = table.TsTo[table.Tag == tag].values + move
        under = np.zeros(len(t), bool)
        for s, e in zip((u if tag == a else v).start, (u if tag == a else v).end):
            under |= (t > s) & (t < e)
        print(f"  calls listed on {tag}: 30 min before the first rest {np.sum((t > first - 1800) & (t < first))}, during its rest dives {under.sum()}, between them {np.sum((t > first) & (t < last)) - under.sum()}, 30 min after the last {np.sum((t > last) & (t < last + 1800))}")
        before, after = t[t < first], t[t > last]
        if len(before) and len(after):
            print(f"      last call before {(first - before.max()) / 60:.0f} min, first call after {(after.min() - last) / 60:.0f} min, the series lasts {(last - first) / 60:.0f} min")
