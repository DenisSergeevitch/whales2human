"""A lagged two-direction count forecast from Miller (2010), Figure 4.5."""
from collections import Counter
import hashlib
from itertools import combinations
from pathlib import Path
from statistics import median
import sys

import numpy as np
import pymupdf

PIN = "e46fc879b7ada5218bbc9f8af4084707c1e12df963960ce07e486b9fc9bda020"


def read(path):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == PIN
    with pymupdf.open(path) as doc:
        page = doc[84]
        assert "Figure 4.5:" in page.get_text()
        shapes = page.get_drawings()
    plus, cross, black, grey = [], [], [], []
    for item in shapes:
        x, y, r, b = item['rect']
        w, h = r-x, b-y
        mid = (round((x+r)/2, 3), round((y+b)/2, 3))
        if w == 0 and 1.5 < h < 1.55:
            plus.append(mid)
        elif 1 < w < 1.04 and 1 < h < 1.04:
            cross.append(mid)
        elif 1.50 < w < 1.55 and 1.88 < h < 1.93:
            black.append(mid)
        elif 3.78 < w < 3.84 and 4.91 < h < 5.00:
            grey.append(mid)
    assert (len(plus), len(cross), len(black), len(grey)) == (6846, 13692, 2936, 2997)
    print("counts including legend", *(len(x) for x in (plus, cross, black, grey)))
    print("plus vs diagonals", np.abs(np.repeat(plus, 2, axis=0)-np.array(cross)).max(axis=0))
    print("distinct centers", len(set(plus)), "unique x", len(set(x for x, _ in plus)))
    assert all(410 < line[-1][0] < 417 and 150 < line[-1][1] < 175 for line in (black, grey))
    def data(rows, delay=False):
        x, y = np.array(rows).T
        clock = 1800+(x-208.808)*1800/(439.496-208.808)
        value = (20+(315.829-y)*120/(315.829-142.812) if delay else
                 (513.171-y)*100/(567.604-458.675))
        return np.array([clock, value])
    return data(plus), data(black[:-1], True), data(grey[:-1], True)


def clusters(a, width):
    out = []
    a = sorted(q for q in a if q < -5)
    while len(a) >= 6:
        bins = []
        for center in range(-85, -5):
            band = [x for x in a if abs(x-center) <= width]
            if len(band) >= 6:
                m = median(band)
                bins.append((-len(band), abs(m-center), center, m))
        if not bins:
            break
        m = min(bins)[-1]
        out.append(m)
        a = [x for x in a if abs(x-m) > 8]
    return out


def window(data, start):
    t, y = data
    return y[(t >= start) & (t < start+20)]


def inside(a, center, width):
    return int(np.count_nonzero(abs(a-center) <= width))


def choose(old, new, width):
    early, recent = clusters(old, width), clusters(new, width)
    if min(len(early), len(recent)) < 2:
        return "few"
    joint = []
    for x in early:
        same = [y for y in recent if abs(x-y) <= 5]
        if len(same) != 1 or sum(abs(z-same[0]) <= 5 for z in early) != 1:
            continue
        y = same[0]
        u, v = inside(old, x, width), inside(new, y, width)
        if min(u, v) >= 6:
            joint.append((x, y, u, v))
    if len(joint) < 2:
        return "match/count"
    pairs = []
    for a, b in combinations(sorted(joint), 2):
        if min(b[0]-a[0], b[1]-a[1]) < 15:
            continue
        n = a[2:]+b[2:]
        pairs.append((-min(n), -sum(n), a, b))
    return min(pairs)[2:] if pairs else "separation"


def build(arrays, width, strict=True):
    def eligible(values):
        return values[values < -5] if strict else values

    angles, black, grey = arrays
    reasons = Counter()
    rows = []
    for t in range(1380, 3961, 20):
        old, recent = [window(angles, t-d) for d in (60, 40)]
        pair = choose(eligible(old), eligible(recent), width)
        if isinstance(pair, str):
            reasons[pair] += 1
            continue
        def outside(values):
            return sum(all(abs(z-m) > width for track in pair for m in track[:2]) for z in values)
        common = np.clip((10+outside(recent))/(10+outside(old)), .75, 1.25)
        for j, (x, y, u, v) in enumerate(pair):
            expected = 2000/15*np.sin(np.deg2rad(abs(y)))
            def matches(src, d):
                base = t-40+d
                if base < 1310 or base+20 > 4020:
                    return -1
                return inside(window(src, base), expected, 12)
            support = [matches(black, d) for d in (0, -300, 300)]
            count = inside(eligible(window(angles, t)), y, width)
            own = max(0, v+(v-u)/2)
            rows.append((t, j, x, y, u, v, count, own, own*common, *support,
                         matches(grey, 0), inside(recent, -y, 10),
                         inside(eligible(window(angles, t-20)), y, width)))
    print("grid width", width, "paired", len(rows)//2, "excluded", dict(reasons))
    return np.array(rows)


def score(rows, verbose):
    if not len(rows):
        return
    t, rank, x, y, past, last, obs, own, shared, black, left, right, grey, echo, gap = rows.T
    thin = np.maximum(0, 1-last/past)
    donor = thin[np.arange(len(thin)) ^ 1]
    pred = shared*(1-donor/2)
    estimates = np.stack([last, own, shared, pred, shared*(1+donor/2), shared*(1-thin/2)])
    err = np.abs(estimates-obs)
    def report(key, use):
        print(key, "n", use.sum(), "warnings", (donor[use] > 0).sum(),
              "errors", err[:, use].mean(1).round(5) if use.any() else "-")
    report('all', t > 0)
    report('warn', donor > 0)
    report('steep', rank == 0)
    report('shallow', rank == 1)
    report('early', t < 2700)
    report('late', t >= 2700)
    report('no boat', (t+20 <= 2220) | (t-60 >= 2460))
    report('not thinning', (donor > 0) & (thin == 0))
    report('both delays', np.repeat((black.reshape(-1, 2) >= 3).all(1), 2))
    both = (left >= 0) & (right >= 0)
    print('support', both.sum(), [int((v[both] >= 3).sum()) for v in (black, left, right, grey, echo)])
    losses = [np.mean(abs(shared*(1-np.roll(donor, i)/2)-obs)) for i in range(0, len(t), 2)]
    print("rotations at least as good", sum(k <= losses[0]+1e-10 for k in losses), len(losses))
    if verbose:
        for i, row in enumerate(rows):
            print("trial", *(f"{v:.6f}" for v in [*row, donor[i], pred[i], err[2, i]-err[3, i]]))


if __name__ == "__main__":
    data = read(Path(sys.argv[1]))
    once = np.unique(data[0], axis=1), *data[1:]
    for strict in (True, False):
        print("strict", strict)
        for w, delta in [(4, 0), (3, 0), (5, 0), (4, 1), (4, -.5), (4, .5)]:
            # Move the clock, preserving integer issue labels.
            shifted = tuple(np.array([t-delta, v]) for t, v in data)
            print("issue shift", delta)
            score(build(shifted, w, strict), w == 4 and delta == 0)
        print("unique plotted centers")
        score(build(once, 4, strict), False)
