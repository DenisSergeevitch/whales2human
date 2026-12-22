"""T-789. Search two-receiver March patterns in the pinned WhAM collection."""

import argparse
from bisect import bisect_left
from collections import Counter, defaultdict
from itertools import accumulate
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import two_tag_audio as detector
from quietjoin_transfer import SEC, read


ROWS = ((2037, 2322), (2043, 2328), (2045, 2330), (2137, 2422), (2139, 2424),
        (2180, 2467), (2205, 2492), (2272, 2567), (2278, 2573))
KINDS = ("pooled", "reverse", "delay")
TOLS = (150, 1000)


def jobs(path):
    rows = {r.row: r for seq in read(path).values() for r in seq}
    for pair in ROWS:
        for tag, n in zip(("sw090a", "sw090b"), pair):
            x, y = sorted((rows[n], rows[n+1]), key=lambda r: r.start)
            assert x.rec == y.rec and x.tag == y.tag == tag and x.start < y.start
            first = list(accumulate(x.steps, initial=0))
            second = list(accumulate(y.steps, initial=y.start-x.start))
            pooled = np.array(sorted(first + second), dtype=np.int64)
            reverse = pooled[-1] - pooled[::-1]
            delay = np.array(sorted(first + [v+3*SEC//100 for v in second]), dtype=np.int64)
            others = [r for r in rows.values() if r.rec == x.rec and len(r.steps) >= 3]
            before = max((r for r in others if r.start < x.start), key=lambda r: r.start, default=None)
            after = min((r for r in others if r.start > y.start), key=lambda r: r.start, default=None)
            context = [(r.row, list(accumulate(r.steps, initial=r.start-x.start)))
                       for r in (before, after) if r]
            print("template", tag, n, n+1, "marks", len(pooled), "span", pooled[-1]/SEC)
            for kind, ticks in zip(KINDS, (pooled, reverse, delay)):
                yield n, kind, ticks, context


def distinct(points, anchor, ticks, rate, tolerance):
    """Earliest available peak in each successive inclusive interval."""
    j = 0
    if ticks[0] == 0:
        j = bisect_left(points, anchor)
    for t in ticks:
        lo = anchor + ((int(t)-tolerance)*rate+SEC-1)//SEC
        j = bisect_left(points, lo, j)
        if j == len(points) or (points[j]-anchor)*SEC > (int(t)+tolerance)*rate:
            return False
        j += 1
    return True


def matches(points, rate, ticks):
    """Start at an observed peak. Compare two ways of enforcing distinct marks."""
    if len(points) < len(ticks):
        return {tol: [] for tol in TOLS}
    # Nearest-peak test in milliseconds, followed by exact sample-order check.
    distances = detector.residuals(points, rate, ticks/SEC).max(axis=1)
    result = {}
    for tol in TOLS:
        bound = tol*SEC//1_000_000
        candidates = points[distances <= tol/1000]
        valid = [int(p) for p in candidates if distinct(points, int(p), ticks, rate, bound)]
        # Independent backward pass. Take the last available peak inside each
        # upper bound, then test the corresponding lower bound by cross-product.
        ok = points
        last = np.full(len(points), len(points))
        for tick in ticks[:0:-1]:
            limit = ok + (int(tick)+bound)*rate//SEC
            j = np.minimum(last, np.searchsorted(points, limit, side="right")) - 1
            fit = (j >= 0) & (points[j] > ok) & ((points[j]-ok)*SEC >= (int(tick)-bound)*rate)
            ok, last = ok[fit], j[fit]
            if not len(ok):
                break
        if valid != ok.tolist():
            raise AssertionError((rate, tol, valid, ok))
        result[tol] = valid
    return result


def check_matching():
    # One peak cannot serve two marks, even when both lie within tolerance.
    ticks = np.array([0, 10_000, 11_000])
    assert not matches(np.array([0, 120, 480]), 120000, ticks)[150]
    assert matches(np.array([0, 120, 132]), 120000, ticks)[150] == [0]
    # An error exactly on the tolerance boundary remains admissible.
    ticks = np.array([0, 100_000, 200_000])
    assert matches(np.array([100, 1318, 2500]), 120000, ticks)[150] == [100]
    assert not matches(np.array([100, 1319, 2500]), 120000, ticks)[150]


def main(table, dialogue, folder):
    check_matching()
    detector.clips.check(folder)
    templates = list(jobs(table))
    rows = {r["row"]: r for group in detector.order.load(dialogue).values() for r in group}
    controls = {1258: 56, 1260: 58}
    passed = set()
    coverage = Counter()
    counts = defaultdict(list)
    tight = defaultdict(list)
    for number in range(1, 1502):
        fs, pcm = detector.clips.pcm(folder, number)
        signals = detector.peaks(detector.filtered(pcm, fs), round(fs/1000))
        for ch, mask in enumerate(signals.T, 1):
            peaks = np.flatnonzero(mask)
            coverage[fs] += 1
            if number in controls:
                ticks = np.rint(detector.anchors(rows[controls[number]])*SEC).astype(np.int64)
                hits = matches(peaks, fs, ticks)[150]
                near = [k for k in hits if abs(k/fs-.5) <= .001]
                print("control", number, ch, near)
                if near:
                    passed.add((number, ch))
            for row, kind, ticks, context in templates:
                if (len(pcm)-1)*SEC < (ticks[-1]-SEC//1000)*fs:
                    continue
                for tol, offsets in matches(peaks, fs, ticks).items():
                    if offsets:
                        counts[kind, tol].append((number, ch, row, fs, len(offsets)))
                    if tol == 150:
                        for k in offsets:
                            tight[number, row, kind, fs].append((ch, k))
                            covered = [(i, distinct(peaks, k, neighbor, fs, 1500))
                                       for i, neighbor in context
                                       if k*SEC + neighbor[0]*fs >= 0 and
                                       k*SEC + neighbor[-1]*fs <= (len(pcm)-1)*SEC]
                            print("tight", number, ch, k, fs, row, kind, "neighbors", covered)
    assert passed == {(i, j) for i in controls for j in (1, 2)}
    print("channels", coverage)
    for kind in KINDS:
        for tol in TOLS:
            for rate in (None, 120000):
                rows = [t for t in counts[kind, tol] if not rate or t[3] == rate]
                print(kind, tol, rate or "all", "files channels templates offsets",
                      len({v[0] for v in rows}), len({v[:2] for v in rows}),
                      len({v[2] for v in rows}), sum(v[-1] for v in rows))
    for key, items in tight.items():
        if any(a < b and 1000*abs(s-t) <= key[-1] for a, s in items for b, t in items):
            print("stereo", key)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("retag", "dialogue", "wav"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    main(args.retag, args.dialogue, args.wav)
