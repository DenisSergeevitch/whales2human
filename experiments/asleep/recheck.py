"""Asked for in review: waking pair by pair, the clock of 10 April an hour off, and the rests that the edge rule drops.

Usage: python3 -I experiments/asleep/recheck.py S06_DIR S19A.csv
"""
import importlib.util
import itertools
import pathlib
import sys

import numpy as np
import pandas as pd

spec = importlib.util.spec_from_file_location("rest", pathlib.Path(__file__).with_name("rest.py"))
rest = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rest)
calls = pd.read_csv(sys.argv[2])


def get(tag):
    z, pitch = rest.load(rest.find(sys.argv[1], tag))
    return z, rest.rests(z, pitch)


def under(z, s, e):
    up, down = np.flatnonzero(z[:int(s)] < 1.5), np.flatnonzero(z[int(e):] < 1.5)
    return int(up[-1]), int(e) + int(down[0])


both = []
for a, b, o in (("sw090a", "sw090b", 1449.7), ("sw100a", "sw100b", 2751.0)):
    (za, ra), (zb, rb) = get(a), get(b)
    end = min(len(za), len(zb) + o)
    print(f"{a}, {b}: both tags ran from {max(0, o):.0f} to {end:.0f} s on the clock of {a}; the edge rule keeps rests that start from {max(0, o) + 1200:.0f} to {end - 1200:.0f} s")
    for name, r, shift in ((a, ra, 0), (b, rb, o)):
        print(f"   {name} starts and ends:", [(round(s + shift), round(e + shift)) for s, e in zip(r.start, r.end)])
    got = []
    for s, e in zip(ra.start, ra.end):
        k = int(np.abs(rb.start + o - s).values.argmin())
        if abs(rb.start[k] + o - s) <= 30 and max(0, o) + 1200 < s < end - 1200:
            (u1, d1), (u2, d2) = under(za, s, e), under(zb, rb.start[k], rb.end[k])
            got.append((d1 - u1, d2 - u2, d2 + o - d1))
    v = np.array(got, float)
    both.append(v)
    every = list(itertools.permutations(range(len(v))))
    diff = [np.abs(v[:, 0] - v[list(q), 1]).mean() for q in every]
    link = [np.corrcoef(v[:, 0], v[list(q), 1])[0, 1] for q in every]
    print(f"   {len(v)} common rests: time under differs by {diff[0]:.0f} s, other matchings {np.mean(diff):.0f} s, as small in {np.mean(np.array(diff) <= diff[0] + 1e-9):.3f} of {len(every)}; "
          f"correlation of time under {link[0]:+.2f}, as high in {np.mean(np.array(link) >= link[0] - 1e-9):.3f}; back at the surface, second minus first {[round(x) for x in v[:, 2]]} s")
center = lambda q: np.sum([((v[:, 0] - v[:, 0].mean()) * (v[list(o), 1] - v[:, 1].mean())).sum() for v, o in zip(both, q)]) / np.sqrt(np.prod([sum(((v[:, i] - v[:, i].mean()) ** 2).sum() for v in both) for i in (0, 1)]))
every = [center(q) for q in itertools.product(*[itertools.permutations(range(len(v))) for v in both])]
print(f"named in plan-2.md, correlation of time under inside the pairs, nine rests: {every[0]:+.2f}, as high in {np.mean(np.array(every) >= every[0] - 1e-9):.4f} of {len(every)} matchings")
(za, ra), (zb, rb) = get("sw100a"), get("sw100b")
for o in (2751 - 3600, 2751, 2751 + 3600):
    lo, hi = max(0, o), min(len(za), len(zb) + o)
    x, y = ra.start.values.astype(float), rb.start.values + float(o)
    x = x[(x > lo + 1200) & (x < hi - 1200)]
    print(f"clock of 10 April {o - 2751:+5} s: rests of 100a in the shared time {len(x)}, nearest start of 100b {[round(float((y - s)[np.abs(y - s).argmin()])) for s in x]} s, within 30 s {sum(np.abs(y - s).min() <= 30 for s in x)}")
for tag, o in (("sw100a", 0), ("sw100b", 2751), ("sw090a", 0), ("sw090b", 1449.7)):
    q = calls[calls.Tag == tag].sort_values("TsTo").TsTo + o
    r = ra if tag == "sw100a" else rb if tag == "sw100b" else get(tag)[1]
    print(f"{tag}: listed codas inside each rest", [int(((q >= s + o) & (q <= e + o)).sum()) for s, e in zip(r.start, r.end)], "| listed codas from", round(q.min()), "to", round(q.max()), "| first after each rest", [round(q[q > e + o].min()) if (q > e + o).any() else None for e in r.end])
