"""Check whether an undated trio in LATTE can be joined to the Gulf panels."""
from collections import Counter
import hashlib
from itertools import permutations
from pathlib import Path
import sys
from typing import NamedTuple

import numpy as np
import pymupdf

from . import trio_choice

LATTE = "764f42ccabc5e98badad5d228d0218704b97c6f7f75de16ca23ab0a7522da963"
SWSS = "d63abe59950191c69c88b3d9500b35614ffcc755d3626155e0e7b362204ed8e3"
TIMES = np.arange(2450, 43695, 3)
CLOCK = np.arange(675, 931)*60
TRAIN = CLOCK <= 795*60
PANELS = ("top", "mid", "low")


def plots(path):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == LATTE
    with pymupdf.open(path) as doc:
        page = doc[378]
        assert [x[4] for x in page.get_text("words")[23:26]] == ["dAB", "dBC", "dAC"]
        dots = page.get_drawings()
    # Black, red, green in each rotated panel. Red depth B has the full
    # grid. Infer pixel-to-time from its extrema, check against ticks.
    out = np.full((6, len(TIMES)), np.nan)
    residual = []
    for mark in dots:
        if mark["type"] != "f":
            continue
        x1, y1, x2, y2 = mark["rect"]
        x, y = (x1+x2)/2, (y1+y2)/2
        distance = x > 280
        red, green, _ = mark["fill"]
        line = 3*int(distance) + (1 if red else 2 if green else 0)
        i = round((569.941-y)/(569.941-165.157)*(len(TIMES)-1))
        assert 0 <= i < len(TIMES) and np.isnan(out[line, i])
        t = 10000 + (495.850-y)*30000/(495.850-201.411)
        residual.append(abs(t-TIMES[i]))
        out[line, i] = ((421.353-x)*3000/(421.353-286.645) if distance else
                        (x-93.548)*800/(262.416-93.548))
    print("tick error s", max(residual))
    for k, row in zip(("A", "B", "C", "AB", "BC", "AC"), out):
        print(k, np.isfinite(row).sum(), np.round(np.nanpercentile(row, [0, 25, 50, 75, 100]), 2))
    print("means", np.round(np.nanmean(out, axis=1), 2))
    assert max(residual) < 1.5
    return out


def audit(arr):
    ranges = arr[3:].copy()
    for i, (a, b) in enumerate(((0, 1), (1, 2), (0, 2))):
        dz = abs(arr[a]-arr[b])
        bad = dz > ranges[i]+20
        print("vertical contradictions", i, bad.sum())
        ranges[i, bad | ~np.isfinite(dz)] = np.nan
    common = np.isfinite(ranges).all(axis=0)
    bad = 2*np.max(ranges, axis=0) > np.sum(ranges, axis=0)+20
    print("all ranges, triangle contradictions", common.sum(), bad.sum())
    ranges[:, bad] = np.nan
    return ranges


def align(arr, gulf):
    # Offset is local seconds minus report seconds. A three-second grid
    # fixes the phase at the first simultaneous dot for minute boundaries.
    offsets = np.arange(CLOCK[0]-TIMES[0], CLOCK[-1]-TIMES[-1]-1, -3)
    idx = (CLOCK[None, :]-offsets[:, None]-TIMES[0])//3
    target = np.array([[gulf[s][t][0] for t in CLOCK] for s in PANELS])
    errors = abs(target[:, None, None, :]-arr[None, :3, idx])
    stats = []
    for mask in (TRAIN, ~TRAIN):
        e = errors[..., mask]
        count = np.isfinite(e).sum(-1)
        stats.append((count, np.nanmean(e, axis=-1)))
    perms = list(permutations(range(3)))
    fits = np.stack([stats[0][1][range(3), p].mean(0) for p in perms])
    k, i = np.unravel_index(fits.argmin(), fits.shape)
    rival = fits.copy()
    rival[k, abs(offsets-offsets[i]) < 300] = np.inf
    q, j = np.unravel_index(rival.argmin(), rival.shape)
    def inspect(label, m, n):
        print(label, "panels", perms[m], "local minus LATTE", offsets[n])
        scores = []
        for count, loss in stats:
            numbers = count[range(3), perms[m], n]
            cost = loss[range(3), perms[m], n]
            print("  pairs", numbers, "MAE", cost.round(3), "pooled",
                  round(np.average(cost, weights=numbers), 3))
            scores.append((numbers, cost))
        return scores
    best, other = inspect("selected", k, i), inspect("runner", q, j)
    def validation(v):
        numbers, cost = v[1]
        return np.average(cost, weights=numbers)
    ok = (all(min(n) >= 100 and max(loss) < 25 for n, loss in best)
          and validation(other)-validation(best) >= 10)
    print("eligible", ok)
    return (perms[k], int(offsets[i])) if ok else None


class Decision(NamedTuple):
    a: int
    minute: int
    mark: int
    near: int
    near_range: float
    far_range: float
    order: int
    past: float
    forecast: float
    actual: float


def prior_check(arr, g, perm, offset):
    for k, label in enumerate(PANELS):
        measured = arr[perm[k], (CLOCK-offset-TIMES[0])//3]
        delta = np.array([g[label][t][0] for t in CLOCK])-measured
        bias = np.nanmedian(delta[TRAIN])
        print("training bias and later MAE after removal", label, round(bias, 2),
              round(np.nanmean(abs(delta[~TRAIN]-bias)), 2))
    original = [row for a in g for row in trio_choice.cases(g, a)]
    a = np.array([r[-3:] for r in original])
    flags, pred, target = a.T
    print("#199 n, marked, errors", len(a), int(flags.sum()),
          np.mean(abs(target-pred)), np.mean(abs(target-pred-10*flags)))


def decisions(arr, ranges, g, perm, offset, counts, fitting=False, lag=0,
              guard=False, substitute=False, triple=False):
    for a, label in enumerate(PANELS):
        peers = [k for k in range(3) if k != a]
        for minute in (range(675, 796) if fitting else range(796, 929)):
            def index(step):
                return ((minute+step)*60-offset-TIMES[0])//3

            def depth(k, step):
                if substitute:
                    return arr[perm[k], index(step)]
                return g[PANELS[k]][(minute+step)*60][0]

            layer = (depth(a, -2)+depth(a, -1))/2
            d = np.array([[depth(k, step) for step in range(-2, 3)] for k in peers])
            if not np.isfinite(layer) or not np.isfinite(d).all():
                counts["depth gaps"] += 1
                continue
            if min(layer, *d[:, 2]) < 50:
                counts["shallow"] += 1
                continue
            j = index(0)-lag//3
            # Range rows 0,1,2 correspond to AB, BC, AC (missing C, A, B).
            r = ranges[[(perm[k]+1) % 3 for k in peers[::-1]], j]
            if not np.isfinite(r).all() or (triple and not np.isfinite(ranges[:, j]).all()):
                counts["range gap"] += 1
                continue
            if abs(r[0]-r[1]) < 50:
                counts["range tie"] += 1
                continue
            i = int(r[1] < r[0])
            old, now, later = d[[i, 1-i]][:, [0, 2, 4]].T
            predict = np.maximum(0, now + (now-old)/2)
            gap = abs(now-layer)
            order = 0 if abs(gap[0]-gap[1]) < 20 else (1 if gap[0] < gap[1] else -1)

            def contrast(z):
                closure = gap-abs(z-layer)
                return closure[0]-closure[1]

            past = -contrast(old)
            if guard and past > 0:
                counts["already ahead"] += 1
                continue
            counts["used"] += 1
            yield Decision(a, minute, g[label][(minute-2)*60][1], peers[i], r[i], r[1-i],
                           order, past, contrast(predict), contrast(later))


def errors(part):
    values = []
    for a in range(3):
        group = [r for r in part if r.a == a]
        if not group:
            continue
        flags = np.array([r.mark for r in group])
        signed = np.array([r.forecast-r.actual for r in group])
        order = np.array([r.order for r in group])
        shifted = np.mean([abs(signed+10*np.roll(flags, j)) for j in range(1, len(flags))],
                          axis=0) if len(flags) > 1 else abs(signed+10*flags)
        values.extend(zip(abs(signed), abs(signed+10*flags), abs(signed+10), shifted,
                          abs(signed+10*flags*order)))
    return np.array(values)


def summarize(name, part):
    if not part:
        print(name, "empty")
        return
    e = errors(part)
    saved = e[:, 0]-e[:, 1]
    print(name, len(part), sum(c.mark for c in part), np.round(e.mean(axis=0), 5),
          "saved", round(np.mean(saved), 5), "wins losses", int(sum(saved > 0)),
          int(sum(saved < 0)), "orders", dict(Counter(c.order for c in part)),
          "marked", dict(Counter(c.order for c in part if c.mark)))


def compare(arr, ranges, g, perm, offset):
    prior_check(arr, g, perm, offset)
    print("errors in m: motion, mark, always, shifted, vertical")
    for run, options in (("primary", {}), ("training", dict(fitting=True)),
                         ("earlier", dict(lag=60)), ("-30", dict(lag=30)),
                         ("+30", dict(lag=-30)), ("guard", dict(guard=True)),
                         ("LATTE", dict(substitute=True)), ("triples", dict(triple=True))):
        counts = Counter()
        rows = list(decisions(arr, ranges, g, perm, offset, counts, **options))
        print(run, dict(counts))
        summarize(run, rows)
        if run == "primary":
            for k, label in enumerate(PANELS):
                summarize(label, [r for r in rows if r.a == k])
                summarize("omit "+label, [r for r in rows if r.a != k])
            for r in rows:
                print("trial", *r)


def main(root):
    path = root/"swss.pdf"
    assert hashlib.sha256(path.read_bytes()).hexdigest() == SWSS
    arr = plots(root/"latte.pdf")
    ranges = audit(arr)
    g = trio_choice.gulf(path)
    matched = align(arr, g)
    if matched is not None:
        compare(arr, ranges, g, *matched)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
