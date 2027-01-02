"""Second, scalar gate calculation and standalone checks of the interval bounds."""
import argparse
from collections import Counter
import csv
from itertools import combinations, product
import math
from pathlib import Path
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parent.resolve()))

import numpy as np
from inputs import inputs


def coda_times(file, name):
    out = []
    with file.open(encoding="utf-8-sig", newline="") as stream:
        r = csv.reader(stream)
        titles = next(r)
        cols = [titles.index(s) for s in ("Tag", "Focal", "TsTo", "Duration", "nClicks")]
        marks = [i for i, t in enumerate(titles) if t.startswith("ICI")]
        for row in r:
            who, credit, start, duration, count = [row[i] for i in cols]
            if who != name or credit not in ("1", "1.0"):
                continue
            n = int(float(count))
            if not (1 < n <= len(marks)+1):
                continue
            intervals = [float(row[i] or "nan") for i in marks[:n-1]]
            if not all(t > 0 for t in intervals):
                continue
            d = float(duration or "0")
            if not (d > 0 and math.isfinite(d)):
                d = sum(intervals)
            out.append((float(start), float(start)+d, intervals))
    return out


def pressure(rec, moment):
    return float(rec[-1][round(moment*10)])


def covered(rec, moment):
    if moment < rec[2] or moment >= rec[3]:
        return False
    if moment < 90 or (moment+60)*10 > len(rec[-1])-1:
        return False
    return all(math.isfinite(pressure(rec, u))
               for u in range(math.ceil(moment-30), math.floor(moment+60)+1))


def nominal(retag, folder):
    total = Counter()
    histogram = Counter()
    for pair in inputs(retag, folder):
        for x, y in (pair, pair[::-1]):
            own, other = (coda_times(retag, track[0]) for track in (x, y))
            offset = x[1]-y[1]  # listener minus caller, in seconds
            pool = []
            for v in range(0, len(y[-1])//10, 10):
                u = v-offset
                if any(t < rec[2]+90 or t > rec[3]-60 for rec, t in ((x, u), (y, v))):
                    continue
                if not covered(y, v) or not covered(x, u):
                    continue
                if any(abs(s-u) <= 60 for s, *_ in own):
                    continue
                if any(abs(s-v) <= 60 for s, *_ in other):
                    continue
                a, b = pressure(x, u), pressure(y, v)
                if min(a, b) >= 5 and abs(a-b) >= 10:
                    pool.append((v, b, abs(a-b), (b-pressure(y, v-20))/20))
            for s, u, intervals in own:
                total['all'] += 1
                if any(len(z) == len(intervals) and abs(w-s-offset) <= 2 and
                       max(abs(i-j) for i, j in zip(z, intervals)) <= .002
                       for w, _, z in other):
                    total['both'] += 1
                    continue
                v = u + offset
                if s+offset < 0 or v > (len(y[-1])-1)/10:
                    continue
                total['in'] += 1
                if not covered(y, v) or not covered(x, u):
                    continue
                total['wear'] += 1
                a, b = pressure(x, u), pressure(y, v)
                if min(a, b) < 5:
                    continue
                total['deep'] += 1
                if abs(a-b) < 10:
                    continue
                total['gap'] += 1
                slope = (b-pressure(y, v-20))/20
                n = sum(abs(v-t) > 40 and abs(b-d) <= 20 and abs(abs(a-b)-g) <= 20
                        and abs(slope-w) <= .1 for t, d, g, w in pool)
                histogram[n] += 1
    print("scalar replay", *(total[k] for k in ("all", "both", "in", "wear", "deep", "gap")))
    print("scalar nominal matches", sorted(histogram.items()))
    assert total == Counter(all=194, **{"in":126}, wear=99, deep=59, gap=57)
    assert histogram == Counter({0:52, 1:5})


def brute():
    import quiet as q
    count = 0
    universe = [0, 1, 98, 99, 100, 198, 250, 599, 600, 1500]
    for size in range(len(universe)+1):
        for chosen in combinations(universe, size):
            x = np.asarray(chosen, int)
            expected = max(sum(t % 100 == p for t in chosen) for p in range(100))
            assert q.regular(x) == expected
            for gap in (99, 100, 599, 600, 1499, 1500):
                largest = 0
                for m in range(1, size+1):
                    if any(all(j-i >= gap for i, j in zip(z, z[1:]))
                           for z in combinations(chosen, m)):
                        largest = m
                    else:
                        break
                assert q.spacing(x, gap) == largest
                count += 1
    print("spacing versus exhaustive subsets", count)


def tests():
    from fractions import Fraction as Q
    import quiet as q
    n = 0
    # Listener phase and caller-minus-listener offset in ticks. Include half ties.
    for u, phase in product(range(-50*8, 50*8+1), range(32)):
        offset, t = Q(u, 8), Q(phase, 8)
        h, l, c = round(offset), round(t), round(t+offset)
        assert abs(h) <= 50 and abs(c-l-h) <= 1
        assert abs(l - (t+offset-h)) <= 1
        assert round(t+100) == l+100 and round(t-200) == l-200
        assert round(t+offset+100) == c+100
        n += 1
    print("fractional offset and phase cases", n)

    # Synthetic boundary of wear+90, off-60 and closed quiet interval.
    x = q.Track.__new__(q.Track)
    x.start, x.stop, x.last = 100.5, 4600.5, 5000
    x.lo, x.hi = x.start+900, x.stop-600
    x.depth = np.full(x.last+1, 5.)
    x.events = [q.Event(2500.5, 2501., (.05,))]
    exact = x.pool(False)
    cover = x.pool(True)
    ok = 0
    for i in range(800, 4201):
        for d in (-.5, -.125, 0., .125, .5):
            moment = i+d
            admissible = (x.lo <= moment <= x.hi and abs(moment-x.events[0].start) > 600)
            if d == 0:
                assert bool(exact[i]) == admissible
            if admissible:
                assert cover[round(moment)] and x.covers(round(moment), .5+q.PAD)
            ok += 1
    print("wear and quiet boundary cases", ok)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("retag", type=Path, nargs="?")
    cli.add_argument("folder", type=Path, nargs="?")
    args = cli.parse_args()
    brute()
    tests()
    if args.retag and args.folder:
        nominal(args.retag, args.folder)
