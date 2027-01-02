#!/usr/bin/env python3
"""A group of clicks is a call only if it stands alone (T-2871, rule 4). Does that choice change what our count reads? Tagged whales at moments without a call.

    python3 alone.py CALLS.csv clall.txt        prints alone.txt: calls.csv of this folder and the listed clicks of S429C (not in this repository)

T-2871 leaves a group out if a click like its own comes within .6 s before its first or after its last click. So a little of the sound after a call decides whether the call is in the list. We take the worst case: every click of the listener is like those of the call.

On every tag with more than 2,000 listed clicks 20,000 moments are drawn evenly between the first and the last click. Each gets the length of one of our calls. The whale is a listener as in rule 6 of plan.md: an even row of six steps or more in the 15 s before that ends .02 to 2 s before the moment. Its change is that of rule 7, with the cut. A row ends where a step is not .3 to 2 s long or differs from the one before by more than .3 (ln). Clicks less than .02 s apart are one.

Then the moments are chosen as T-2871 would choose calls. Printed is how much smaller or larger the change reads than at all moments of the same tags: with every chosen moment weighing the same, as in our count, and with every tag weighing the same (tags with 20 chosen moments or more). The interval draws tags. Totals only. A minute. Needs numpy.
"""
import array, collections, csv, sys
import numpy as np

if len(sys.argv) < 3 or "--help" in sys.argv: raise SystemExit(__doc__)
ALONE, DRAWS, FEW = .6, 20_000, 20                          # s without a click like its own; moments on each tag; changes a tag needs to count
BEFORE, AFTER, WAIT, NEAR, SEAM = 15., 16., 1., 2., .02     # s, as in pace.py
LEAST, ROUGH, CUT, JUMP = 6, .1, .06, .3
with open(sys.argv[1], newline="") as f: lengths = np.array([float(r["last"]) - float(r["first"]) for r in csv.DictReader(f)])
own = collections.defaultdict(lambda: array.array("d"))
with open(sys.argv[2]) as f:
    next(f)
    for line in f: _, t, tag, _ = line.split(); own[tag].append(float(t))


def row(x, i, way, end):
    """Steps of the even row that leads up to click i (way -1) or on from it (way 1), as far as `end`, in order from i."""
    g = []
    while 0 <= i + way < len(x) and (x[i + way] - end) * way <= 0:
        h = abs(x[i + way] - x[i])
        if not .3 <= h <= 2 or g and abs(np.log(h / g[-1])) > JUMP: break
        g.append(h); i += way
    return np.array(g)


T, change, before, after, tags = [], [], [], [], 0
for n, tag in enumerate(sorted(own)):
    x = np.sort(np.array(own[tag])); x = x[np.r_[True, np.diff(x) > .02]]
    if len(x) <= 2000: continue
    tags += 1; rng = np.random.default_rng([4480, n]); M = rng.uniform(x[0], x[-1], DRAWS); L = rng.choice(lengths, DRAWS); J = np.searchsorted(x, M - SEAM) - 1
    for c0, length, j in zip(M, L, J):
        if j < 0 or c0 - x[j] > NEAR: continue
        g = row(x, j, -1, c0 - BEFORE)
        if len(g) < LEAST or np.std(np.diff(np.log(g))) > ROUGH: continue
        c1 = c0 + length; h = row(x, j, 1, c1 + AFTER); s = x[j] + np.r_[0, np.cumsum(h)]; h = h[(s[:-1] >= c1 + WAIT) & (s[1:] <= c1 + AFTER)]; q = np.searchsorted(x, c1, "right")
        T.append(n); change.append(np.clip(np.median(np.log(h)) - np.median(np.log(g)), -CUT, CUT) if len(h) >= LEAST else np.nan); before.append(c0 - x[j] <= ALONE); after.append(q < len(x) and x[q] - c1 <= ALONE)
T, change, before, after = map(np.array, (T, change, before, after)); good = np.isfinite(change); rng = np.random.default_rng(4480)
print(f"{len(T)} moments with a listener on {tags} tags, {good.sum()} of them followed. Changes in hundredths of the ln, + is slower")
U = np.unique(T); usual = np.array([change[good & (T == n)].mean() for n in U])
for name, k in (("before and after", good & ~before & ~after), ("after", good & ~after), ("before", good & ~before)):
    n = np.array([(k & (T == u)).sum() for u in U]); d = 100 * (np.array([change[k & (T == u)].mean() if x else 0. for u, x in zip(U, n)]) - usual); f = np.where(n >= FEW, 1, 0); o = []
    for w in (n, f): b = rng.integers(0, len(U), (10_000, len(U))); b = (w[b] * d[b]).sum(1) / w[b].sum(1); o.append(f"{(w * d).sum() / w.sum():+.2f} ({np.quantile(b, .025):+.2f} to {np.quantile(b, .975):+.2f})")
    print(f"no click in the .6 s {name:16s} {k.sum():6d} moments  every moment alike {o[0]}  every one of {f.sum()} tags alike {o[1]}")
