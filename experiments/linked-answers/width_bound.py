"""Conditional bounds for #664. Supply its original opening_width.py and S19A CSV."""
import hashlib
import runpy
import sys
from collections import Counter, defaultdict
from math import fsum, inf, lcm
from pathlib import Path
from statistics import fmean
from types import SimpleNamespace

SHA = '750662af4eb44e83d683688bb76f8b65689ea75e8bfba633c019b57e8eed1cf9'
U = 4 * 10**13  # units per ms, exact quarter changes including S19A line 1135
# Post hoc subdivisions of repeat errors (CSV line, milliseconds).
CUTS = [(1389, 45), (1965, 45), (1823, 40), (1888, 40), (557, 50),
        (1372, 60), (2141, 50), (3423, 25), (1441, 20), (3261, 45),
        (557, 180), (1823, 90), (1091, 145), (2100, 25), (1286, 50)]


def load(source, csv):
    if hashlib.sha256(source.read_bytes()).hexdigest() != SHA:
        raise ValueError('Expected opening_width.py at #664 d6ed8fa4')
    m = SimpleNamespace(**runpy.run_path(str(source)))
    raw, flags = m.load(csv)  # checks S19A hash
    gaps = {r.line: int(r.gap()*U) for seq in raw.values() for r in seq}
    assert all(gaps[r.line] == r.gap()*U and gaps[r.line] % 4 == 0
               for seq in raw.values() for r in seq)

    def group(tags):
        cases = [c for (t, _), seq in sorted(raw.items()) if t in tags
                 for c in m.select(sorted(seq, key=lambda r: r.start), Counter(), flags)]
        assert len({c.target.line for c in cases}) == len(cases)
        return {c.target.line: c for c in cases}

    early, late = group(m.EARLY), group(m.LATE)
    near, y, change, widths = {}, {}, {}, {}
    for i, c in {**early, **late}.items():
        def distance(j):
            return fsum(abs(a-b) for a, b in zip(c.features, early[j].features)), j

        near[i] = sorted((j for j in early if early[j].target.tag != c.target.tag),
                         key=distance)[:20]
        _, b, p, q, a, t = [gaps[j] for j in c.lines]
        y[i] = abs(t-b)
        change[i] = (abs(a-q) - abs(q-p)) // 4
        assert y[i]/U == c.error and abs(change[i]/U - (c.change-c.previous)/4) < 1e-10
    for i, c in {**early, **late}.items():
        widths[i] = sorted(y[j] for j in near[i])[15]
        assert widths[i]/U == m.width(c, early.values())
    return early, late, gaps, near, y, change, widths


def gain(w, d, y):
    """Saving scaled by 5 in input units."""
    q = max(0, w+d)
    return max(4*(y-w), w-y) - max(4*(y-q), q-y)


def summarize(cases, y, change, widths):
    anchors = [{c.lines[k] for c in cases.values() for k in ks}
               for ks in [(), (1,), (1, 4), range(5)]]
    daily = defaultdict(list)
    for i, c in cases.items():
        w, d = widths[i], change[i]
        actual, best = gain(w, d, y[i]), gain(w, d, max(0, w+d))
        daily[c.target.tag].append([actual] + [actual if i in a else best for a in anchors])
    print('tag n observed free b ba all (ms)')
    means = []
    for day, rows in sorted(daily.items()):
        avg = [sum(s)/(5*U*len(rows)) for s in zip(*rows)]
        print(day, len(rows), *(f'{v:.6f}' for v in avg))
        means.append(avg)
    print('panel', len(cases), *(f'{fmean(v):.6f}' for v in zip(*means)))
    print('anchored', *(len(cases.keys() & a) for a in anchors))
    omitted = [fmean(s[-1] for s in means if s is not drop) for drop in means]
    print('all, omit one score date', f'{min(omitted):.6f}', f'{max(omitted):.6f}')
    return anchors[-1]


def row_bound(lo, hi, d, l, h):
    # For a wider prediction use highest error and lowest width.
    if d >= 0:
        return 4*d if h == inf else gain(lo, d, h)
    # For a narrower one use lowest error. Width has no interior maximum
    # above both endpoints, including when w+d is clipped to zero.
    return -d if hi == inf else max(gain(lo, d, l), gain(hi, d, l))


def certify(early, near, change, low, high, cuts=CUTS, stop=20):
    counts = Counter(c.target.tag for c in early.values())
    scale = lcm(*counts.values())
    den = 5 * U * len(counts) * scale
    weights = {i: scale//counts[c.target.tag] for i, c in early.items()}

    def bound(left, right):
        total = 0
        for i, weight in weights.items():
            lo = sorted(left[j] for j in near[i])[15]
            hi = sorted(right[j] for j in near[i])[15]
            total += weight * row_bound(lo, hi, change[i], left[i], right[i])
        return total

    print('refit, undivided upper', f'{bound(low, high)/den:.9f}')
    stack, leaves = [(low, high, 0)], []
    while stack:
        left, right, k = stack.pop()
        upper = bound(left, right)
        if 100*upper <= stop*den or k == len(cuts):
            leaves.append(upper)
            continue
        j, ms = cuts[k]
        if left[j] < ms*U < right[j]:
            stack.append((left, {**right, j: ms*U}, k+1))
            stack.append(({**left, j: ms*U}, right, k+1))
        else:
            stack.append((left, right, k+1))
    print('refit, leaves and upper', len(leaves), f'{max(leaves)/den:.9f}')
    assert 4*max(leaves) < den


if __name__ == '__main__':
    early, late, gaps, near, y, change, widths = load(*map(Path, sys.argv[1:]))
    fixed = summarize(early, y, change, widths)
    summarize(late, y, change, widths)
    certify(early, near, change,
            {i: y[i] if i in fixed else 0 for i in early},
            {i: y[i] if i in fixed else inf for i in early})
