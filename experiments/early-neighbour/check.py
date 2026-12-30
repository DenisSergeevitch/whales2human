"""Recount links and forecasts, then test a drift veto on the same initial alarms."""

from collections import Counter
import math
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run
from reference import inputs, np, tables

counts = Counter()


def nearest(g, options):
    ranked = sorted((math.acos(min(1., float(g @ h))), i) for i, (h, _) in enumerate(options))
    if ranked and ranked[0][0] < math.pi / 60 and (len(ranked) == 1 or ranked[0][0] < ranked[1][0]):
        return ranked[0][1]


def verify(left, right, links):
    expected = []
    for i, (g, _) in enumerate(left):
        j = nearest(g, right)
        if j is not None and nearest(right[j][0], left) == i:
            expected.append((i, j))
    assert links == expected
    counts["runs"] += 1
    counts["links"] += len(links)


def independent_share(a, b):
    # Recount disjoint histogram cells by binary search, with the original float edges.
    edges = np.arange(-2.6, 2.6 + .004, .004)
    top = 0.
    for s in np.arange(max(a[0], b[0]), min(a[-1], b[-1]), 60.):
        x = [v for v in b if s <= v < s + 60]
        y = [v for v in a if s - 3 <= v < s + 63]
        if min(len(x), len(y)) >= 20:
            lags = [u - v for u in y for v in x if abs(u - v) < 2.6]
            bins = Counter(np.searchsorted(edges, lags, side="right") - 1)
            top = max([top] + [(bins[i] + bins[i + 1]) / len(x) for i in bins])
    return top


def veto(pair, start):
    x, y = [np.array(sorted(s)) for s in pair[:2]]
    scores = []
    for k in range(-8, 9):
        peak = 0.
        for u, v in ((x, y), (y, x)):
            w = u + (k * .00025) * (u - start)
            for a, b in ((w, v), (v, w)):
                share = tables.copy_share(a, b)
                assert share == independent_share(a, b)
                peak = max(peak, share)
        scores.append(peak)
    print("counts", len(x), len(y), "constant/best", f"{scores[8]:.3f}", f"{max(scores):.3f}")
    return max(scores) >= .25


def overlap(actual, expected):
    common = sum(1 for t in actual if t in expected)
    print(f"{common}/{len(actual)}/{len(expected)}", end=" ")
    return common > len(actual) // 2 and common > len(expected) // 2


def check(path):
    for stamp, group, cont, a, rec, d, ref, f, x, y, train in inputs(path):
        c = 60 * (a + 1)
        for kind in ("base", "gap", "grid"):
            _, _, pairs = run.detect(run.variant(d, c, kind), stamp, a, verify)
            if len(pairs) != 1:
                continue
            t, b, values = pairs[0]
            print(stamp, kind, end=" ")
            for actual, expected in ((t, x), (b, y)):
                if kind == "grid":
                    expected = {np.float32(round(float(v), 3)) for v in expected}
                    expected = {v for v in expected if v < c}
                if kind == "gap":
                    expected = {v for v in expected if v < c - 31 or v >= c - 29}
                assert overlap(actual, expected)
            counts[kind, "issued"] += 1
            counts[kind, "vetoed"] += veto(pairs[0], c - 60)
            if kind == "base":
                cue, now, earlier, preceding = map(math.log, values)
                h = now + np.clip(earlier - preceding, -math.log(1.1), math.log(1.1))
                delta = np.clip(cue - now, -math.log(1.25), math.log(1.25)) / 4
                pred, losses = run.forecasts(values, ref["y"])
                logs = np.array([h, h + delta, h - delta])
                assert np.allclose(np.exp(logs), pred, atol=1e-12, rtol=0)
                assert np.allclose(abs(logs - ref["y"]), losses, atol=1e-12, rtol=0)
        if cont:
            continue
        counts["old negative lags"] += int(np.sum(train > 60 * a + 185))
        slopes = (None, 0, .002, "bend")
        for slope, (n, pairs, minute) in zip(slopes, run.stress(d, stamp, a, rec, train, verify, slopes)):
            counts[slope, "support"] += n > 0
            counts[slope, "full"] += minute == a
            if len(pairs) == 1:
                print(stamp, slope, end=" ")
                assert overlap(pairs[0][1], y)
                counts[slope, "issued"] += 1
                counts[slope, "vetoed"] += veto(pairs[0], c - 60)
    for k, v in counts.items():
        print(k, v)


if __name__ == "__main__":
    check(Path(sys.argv[1]))
