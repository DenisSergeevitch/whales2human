"""Bound the decisions supported by two pinned sparring panels."""
import argparse
import sys
from collections import Counter
from itertools import permutations
from pathlib import Path
from statistics import median

import numpy as np
from scipy.optimize import linprog

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sparring_tempo import PLOTS, read  # S130 SHA, T-137 stem extraction


def projection_bounds(times, half):
    """Extrema of last time plus median gap over a box of stem times.

    Inside each gap ordering the forecast is linear. Optimise in units
    of half a pixel. Infeasible orderings contribute no endpoints.
    """
    if not half:
        point = times[-1]+median(np.diff(times))
        return point, point
    diff = np.diff(np.eye(4), axis=0)
    d = np.diff(times)/half
    lo, hi = [], []
    for i, j, k in permutations(range(3)):
        a = [diff[i]-diff[j], diff[j]-diff[k]]
        b = [d[j]-d[i], d[k]-d[j]]
        c = diff[j]+[0, 0, 0, 1]
        left = linprog(c, a, b, bounds=(-1, 1))
        if left.status == 2:
            continue
        right = linprog(-c, a, b, bounds=(-1, 1))
        if not left.success or not right.success:
            raise RuntimeError("unresolved projection bounds")
        lo.append(d[j]+left.fun)
        hi.append(d[j]-right.fun)
    return times[-1]+half*min(lo), times[-1]+half*max(hi)


def valid(times, h, unit):
    return (times[0] >= h and
            all(50*unit+2*h <= y-x <= 600*unit-2*h for x, y in zip(times, times[1:])))


def next_track(tracks, end, unit, pixel, h, details):
    """A. All times use integer units from the left tick."""
    excluded = Counter()
    scored = Counter()
    switches = []
    events = sorted((x, name) for name, xs in tracks.items() for x in xs)
    for t in range(1500*unit, end-500*unit+1, 250*unit):
        past = {k: [x for x in xs if x <= t][-4:] for k, xs in tracks.items()}
        if any(len(x) < 4 or t-x[-1]+h > 600*unit or not valid(x, h, unit)
               for x in past.values()):
            excluded["history"] += 1
            continue
        if h and any(t-h < x <= t+h for x, _ in events):
            excluded["at cutoff"] += 1
            continue
        (x, _), (y, prev), (z, last) = [p for p in events if p[0] <= t][-3:]
        if min(y-x, z-y) <= pixel:
            excluded["pooled order"] += 1
            continue
        a, b = (projection_bounds(past[k], h) for k in ("Ali", "Daren"))
        low, high = a[0]-b[1], a[1]-b[0]
        # Expand the closed dead zone by a numerical tolerance only.
        eps = 1e-6
        if low <= eps and high >= -eps:
            excluded["projection tie or overlap"] += 1
            continue
        base = "Ali" if high < 0 else "Daren"
        cue = base
        if last == prev == base:
            near, far = sorted((abs(low), abs(high)))
            if far < 50*unit-eps:
                cue = "Daren" if base == "Ali" else "Ali"
            elif near < 50*unit-eps:
                excluded["50 ms straddled"] += 1
                continue
        following = [(x, name) for x, name in events if x > t]
        if not following or following[0][0]+h > t+500*unit:
            excluded["censored"] += 1
            continue
        first, target = following[0]
        if any(name != target and x-first <= 2*h for x, name in following[1:]):
            excluded["winner tie or overlap"] += 1
            continue
        scored["n"] += 1
        scored["tempo"] += int(base == target)
        scored["cue"] += int(cue == target)
        if cue != base:
            switches.append(t//unit)
            # Opposite translations by half a pixel each move the
            # projected difference by a full pixel in either direction.
            if not h and (abs(low) <= pixel or abs(low)+pixel >= 50*unit):
                scored["translation-sensitive"] += 1
        if details:
            print("A ms", t//unit, base, cue, target)
    print("A", dict(scored), "changed at ms", switches, "excluded", dict(excluded))


def classify(xs, t, prev, h, unit):
    if h and any(abs(x-t) <= 2*h for x in xs):
        return "ambiguous order"
    past = [x for x in xs if x < t]
    if not past or t-past[-1]+2*h > 600*unit or past[-1] < h:
        return "no recent"
    d = min(abs(x-prev) for x in past)
    if d+2*h <= 40*unit:
        return "near"
    if d-2*h >= 80*unit:
        return "far"
    return "grey"


def delayed_gap(tracks, end, unit, h, details):
    """B. Compare the same own-track histories for every shifted cue."""
    savings = np.zeros(100)
    loss, counts = np.zeros(2), Counter()
    for b, xs in tracks.items():
        other, = [ys for k, ys in tracks.items() if k != b]
        rotations = [sorted((x+(k*end)//100) % end for x in other) for k in range(100)]
        earlier = positive = 0
        tally = Counter()
        for j, t in enumerate(xs):
            if j < 4 or t+h > end-600*unit or not valid(xs[j-4:j+1], h, unit):
                tally["history or edge"] += 1
                continue
            if j+1 == len(xs) or xs[j+1]+h > end:
                tally["censored"] += 1
                continue
            d = xs[j+1]-t
            m = median(np.diff(xs[j-4:j+1]))
            if d-2*h > 1.5*(m+2*h):
                y = 1
            elif d+2*h <= 1.5*(m-2*h):
                y = 0
            else:
                tally["uncertain target"] += 1
                continue
            # Only previous own outcomes are known at this B click.
            p = (1+positive)/(2+earlier)
            q = min(1, p+.10)
            earlier += 1
            positive += y
            base = (p-y)**2
            reduced = (q-y)**2
            for k, shifted in enumerate(rotations):
                label = classify(shifted, t, xs[j-1], h, unit)
                if label == "near":
                    savings[k] += base-reduced
                if k:
                    continue
                tally[label] += 1
                if label in ("near", "far"):
                    counts[label] += 1
                    counts[label+" long"] += y
                    loss += [base, reduced if label == "near" else base]
                    if details:
                        print("B", b, "stem within ticks", j+1, label, y,
                              round(p, 6), round(q if label == "near" else p, 6))
        print("B", b, "inside", len(xs), "own resolved", earlier, dict(tally))
    n = counts["near"]+counts["far"]
    print("B", dict(counts), "Brier", np.round(loss/n, 6) if n else "undefined",
          "gain", round(savings[0]/n, 6) if n else "undefined",
          "shifts beaten", int((savings[0] > savings[1:]+1e-12).sum()), "of 99")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("pdf", type=Path)
    p.add_argument("--details", action="store_true")
    args = p.parse_args()
    panels = read(args.pdf)
    for scene in [3, 8]:
        _, _, (x0, t0), (x1, t1), _ = PLOTS[scene]
        unit = int(2*(x1-x0))  # scaled units per millisecond
        end = (t1-t0)*1000*unit
        pixel = 2*(t1-t0)*1000
        tracks = {k: [int((x-x0)*pixel) for x in xs if x0 <= x <= x1]
                  for k, xs in panels[scene].items()}
        for h in [0, pixel//2]:
            print("scene", scene, "half-width ms", h/unit)
            next_track(tracks, end, unit, pixel, h, args.details)
            delayed_gap(tracks, end, unit, h, args.details)


if __name__ == "__main__":
    main()
