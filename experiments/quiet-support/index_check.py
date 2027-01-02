"""Second geometry. Work back from the sampled index at a potential listener cue."""
import argparse
import math
from pathlib import Path
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parent.resolve()))

import numpy as np
from inputs import inputs
from check import coda_times

EPS = 1e-8


def capacity(ids, gap):
    """Dynamic program on a sorted list. best[k] optimizes the first k ticks."""
    prev = np.searchsorted(ids, ids-gap, side="right")
    best = [0]
    for j in prev:
        best.append(max(best[-1], 1+best[j]))
    return best[-1]


def record(data, path):
    key, origin, wear, off, depth = data
    assert np.isfinite(depth).all()
    rows = coda_times(path, key)
    # Check individually that no time ties in these files affect sampled witnesses.
    assert all(abs((10*end) % 1 - .5) > EPS for _, end, _ in rows)
    assert all(abs(round(10*s) - 10*s) > EPS for s, _, _ in rows)
    starts = np.sort([-np.inf, np.inf, *(10*s for s, *_ in rows)])
    ix = np.arange(len(depth))
    right = np.searchsorted(starts, ix)
    dist = np.minimum(ix-starts[right-1], starts[right]-ix)
    begin, stop = 10*wear, 10*off
    last = len(depth)-1
    pools = []
    for slop, eps in ((0., 0.), (.5, EPS)):
        lo = max(0, begin) + 900-slop-eps
        hi = min(last, stop) - 600+slop+eps
        pools.append((ix >= lo) & (ix <= hi) & (depth >= 5-eps) & (dist > 600-slop-eps))
    def inside(t, slop):
        return begin-slop <= t < stop+slop and 900-slop <= t <= last-600+slop
    return rows, origin*10, depth, pools, inside


def check_direction(caller, listener):
    a, on_a, da, pools_a, worn_a = caller
    b, on_b, db, pools_b, worn_b = listener
    origin = round(on_b-on_a)
    assert origin == on_b-on_a
    # In this panel the double-credit screen cannot exclude a cue at any offset.
    assert not any(len(r) == len(s) and max(abs(i-j) for i, j in zip(r, s)) <= .002
                   for _, _, r in a for _, _, s in b)
    order = np.flatnonzero(pools_b[1])
    order = order[np.argsort(db[order])]
    levels = db[order]
    maxima = np.zeros((2, len(a), 6), int)
    passed = np.zeros((2, len(a)), bool)
    for k, (start, end, _) in enumerate(a):
        e = 10*end
        if not worn_a(e, EPS) or da[round(e)] < 5-EPS:
            continue
        co = da[round(e)]
        low = math.ceil(e-origin-50.5-EPS)
        high = math.floor(e-origin+50.5+EPS)
        for p in range(low, high+1):
            if not worn_b(p, .5+EPS):
                continue
            g = abs(co-db[p])
            if db[p] < 5-EPS or g < 10-EPS:
                continue
            u, v = np.searchsorted(levels, [db[p]-20-EPS, db[p]+20+EPS])
            choices = order[u:v]
            choices = choices[abs(choices-p) >= 399]
            speed = (db[p]-db[p-200])/20
            for outer in (0, 1):
                if outer:
                    # For a fixed p the real offset is within .5 ticks of e-p.
                    # Rounding both control times costs at most one more tick.
                    left = max(origin-51, math.ceil(e-p-1.5-EPS))
                    right = min(origin+51, math.floor(e-p+1.5+EPS))
                    opt = range(left, right+1)
                    history = choices
                else:
                    h = round(e)-p
                    if not (abs(h-origin) <= 50 and worn_b(e-h, 0) and worn_a(e, 0)):
                        continue
                    if start*10 < h or min(co, db[p]) < 5 or g < 10:
                        continue
                    opt = [h]
                    history = choices[(abs(choices-(e-h)) > 400) & pools_b[0][choices]
                                      & (abs(db[choices]-db[p]) <= 20)]
                passed[outer, k] = True
                found = np.zeros(len(history), bool)
                for shift in opt:
                    c = history+shift
                    ok = (c >= 0) & (c < len(da))
                    g2 = abs(da[c[ok]]-db[history[ok]])
                    found[ok] |= pools_a[outer][c[ok]] & (g2 >= 10-EPS*outer) & (
                        abs(g2-g) <= 20+EPS*outer)
                ix = np.sort(history[found])
                if not len(ix):
                    continue
                broad = capacity(ix, 100-outer)
                ix = ix[abs((db[ix]-db[ix-200])/20-speed) <= .1+EPS*outer]
                grid = np.bincount(ix % 100, minlength=100).max()
                values = [grid, *(capacity(ix, n-outer) for n in (100, 600, 1500)),
                          len(ix), broad]
                maxima[outer, k] = np.maximum(maxima[outer, k], values)
    return maxima, passed


def run(path, folder):
    maxima, passed = [], []
    for group in inputs(path, folder):
        pair = tuple(record(x, path) for x in group)
        for x, y in (pair, pair[::-1]):
            sizes, picked = check_direction(x, y)
            maxima.append(sizes)
            passed.append(picked)
    all_sizes = np.concatenate(maxima, axis=1)
    all_passed = np.concatenate(passed, axis=1)
    print("sampled and outer, union sizes", *all_passed.sum(axis=1))
    print("maxima from index-based search, grid and three spacings")
    for group in all_sizes:
        print(*group.max(axis=0)[:4])
    print("ever matchable", *(all_sizes[:, :, 1] > 0).sum(axis=1))
    print("best dense count", all_sizes[0, :, 4].max())
    print("apart10 upper without speed", all_sizes[1, :, 5].max())
    assert np.array_equal(all_passed[0], all_passed[1])
    assert np.array_equal(all_sizes[0, :, :4], all_sizes[1, :, :4])
    print("bounds coincide cue by cue on the four primary schedules")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("retag", type=Path)
    cli.add_argument("folder", type=Path)
    args = cli.parse_args()
    run(args.retag, args.folder)
