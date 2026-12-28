"""Independent coverage check for #3901 using the public #3895 input reader."""
import argparse
import importlib.util
import itertools
from fractions import Fraction
from hashlib import sha256
from pathlib import Path

import numpy as np


def load_reader(path):
    """Only EDGES, times and veto are used. See #3895 for those definitions."""
    if sha256(path.read_bytes()).hexdigest() != '5db166e420f1060c1f58704a289ff47105a24a90c645095a76b6d98fcb9f320a':
        raise ValueError('expected the pinned #3895 independent.py')
    spec = importlib.util.spec_from_file_location('clock_reader', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def clean(times, veto):
    bad = np.array([-np.inf, *sorted(veto), np.inf])
    k = np.searchsorted(bad, times)
    return times[(times-bad[k-1] >= 30.) & (bad[k]-times >= 30.)]


def windows(t, r):
    """Merge strict radius-r neighbourhoods of all B anchors on the B clock.

    Integer times. Each component is represented as [start, stop).
    Neighbouring anchors 2*r ticks apart leave one tick uncovered.
    """
    if not len(t):
        return t, t
    separate = np.diff(t) >= 2*r
    return t[np.r_[True, separate]] - r + 1, t[np.r_[separate, True]] + r


def intervals(x, components, lo, hi):
    """Translate every reachable component to a range of valid delays for A."""
    left, right = components
    first = np.searchsorted(right, x+lo, side='right')
    count = np.searchsorted(left, x+hi, side='right') - first
    row = np.repeat(np.arange(len(x)), count)
    col = np.arange(len(row)) + (first+count-np.cumsum(count))[row]
    return (np.sort(left[col]-x[row]), np.sort(right[col]-x[row]))


def coverage(endpoints, points):
    a, b = endpoints
    return a.searchsorted(points, 'right') - b.searchsorted(points, 'right')


def candidates(x, windows_n, windows_m, lo, hi):
    n = intervals(x, windows_n, lo, hi)
    m = intervals(x, windows_m, lo, hi)
    jumps = np.concatenate([np.array([lo]), *n, *m])
    points = np.unique(jumps[(jumps >= lo) & (jumps <= hi)])
    return coverage(n, points), coverage(m, points)


def frontier(n, m):
    """At each denominator keep its highest numerator, then discard dominated pairs."""
    assert np.all((0 <= m) & (m <= n))
    first = int(n.min())
    best = np.full(int(n.max()) - first + 1, -1, dtype=np.int64)
    np.maximum.at(best, n-first, m)
    keep = np.flatnonzero(best > np.r_[-1, np.maximum.accumulate(best)[:-1]])
    return keep+first, best[keep]


def optimize(groups, offset, wn, wm, lo, hi):
    # Add attainable count pairs across blocks, retaining efficient sums only.
    n = m = np.zeros(1, dtype=np.int64)
    for marks in groups:
        bn, bm = frontier(*candidates(marks+offset, wn, wm, lo, hi))
        n, m = frontier(np.add.outer(n, bn).ravel(), np.add.outer(m, bm).ravel())
    assert n[0] > 0, 'direction can be empty'
    j = max(range(len(n)), key=lambda i: Fraction(int(m[i]), int(n[i])))
    return int(m[j]), int(n[j]), int(n[0]), int((10*m-3*n).max())


def direct(x, y, r):
    """Separate nearest-neighbour count at one delay."""
    if not len(y):
        return 0
    loc = np.searchsorted(y, x)
    j, k = np.maximum(0, loc-1), np.minimum(len(y)-1, loc)
    return int(np.sum(np.minimum(abs(x-y[j]), abs(x-y[k])) < r))


def audit(ts, source, a, b, seconds, multiplier):
    scale = multiplier * 1_000_000
    lo, hi = -scale, 3*scale
    offset = round(seconds * scale)
    y = ts[b]
    after = np.diff(y)
    trigger = np.r_[(after > .25) & (after < 1.5), False]
    A, B = (np.rint(x*1_000_000).astype(np.int64)*multiplier for x in (source[a], y))
    C = B[trigger]
    near, broad = 15_000*multiplier, 1_500_000*multiplier
    fixed = A+offset+scale//2
    counts = [direct(fixed, z, r) for z, r in [(B, broad), (C, near), (B, near)]]
    assert counts[1] <= counts[2] <= counts[0]
    info = [f'{a}>{b}', str(len(A)), *(str(v) for v in counts)]
    wn, wk, wm = windows(B, broad), windows(C, near), windows(B, near)
    def groups(seconds):
        return np.split(A, np.flatnonzero(np.diff(A//(scale*seconds)))+1)
    minutes = groups(60)
    tests = [([A], wn, wk), ([A], wn, wm), (groups(1200), wn, wm),
             (minutes, wn, wm), (minutes, windows(B, broad-5000*multiplier),
                                windows(B, near+5000*multiplier))]
    for i, (blocks, denominator, numerator) in enumerate(tests):
        top, bottom, minimum, margin = optimize(blocks, offset, denominator, numerator, lo, hi)
        info.append(f'{top}/{bottom}')
        if i >= 3:
            info.extend((str(minimum), str(margin)))
    n, k, _ = counts
    info.append(str(n - 3*k//10) if k else 'undefined')
    for percent in (70, 90, 95, 99, 100):
        missing = (100-percent)*n//100
        info.append(f'{max(0,k-missing)}/{k}' if k else 'undefined')
    return ' '.join(info)


def selftest():
    # Compare with every integer delay in a small model with exact ties and overlaps.
    y = np.array([0, 2, 8, 10, 11, 20])
    xs = [np.array([-14, -7, 3, 16]), np.array([0, 1, 2, 7, 24])]
    lo, hi = -3, 4
    ref = []
    for x in xs:
        row = [(direct(x+d, y, 3), direct(x+d, y, 1)) for d in range(lo, hi+1)]
        n, m = candidates(x, windows(y, 3), windows(y, 1), lo, hi)
        assert set(row) == set(zip(n, m))
        ref.append(row)
    pairs = [(a+c, b+d) for (a,b), (c,d) in itertools.product(*ref)]
    m, n, least, margin = optimize(xs, 0, windows(y, 3), windows(y, 1), lo, hi)
    assert Fraction(m,n) == max(Fraction(b,a) for a,b in pairs)
    assert least == min(a for a,b in pairs) and margin == max(10*b-3*a for a,b in pairs)
    assert direct(np.array([-1, 1, 3, 7]), y, 1) == 0
    assert direct(y, y[:0], 1) == 0
    assert not np.any(candidates(y, windows(y, 3), windows(y[:0], 1), 0, 1)[1])
    for size in range(9):
        for triggers in range(size+1):
            for heard in range(size+1):
                counts = {sum(i < triggers for i in subset)
                          for subset in itertools.combinations(range(size), heard)}
                assert counts == set(range(max(0, heard+triggers-size), min(triggers, heard)+1))
                if triggers:
                    assert (10*min(counts) >= 7*triggers) == (heard >= size-3*triggers//10)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('clall', type=Path)
    p.add_argument('reader', type=Path, help='external pinned #3895 independent.py')
    p.add_argument('--half', action='store_true', help='also cover open intervals between integer delays')
    args = p.parse_args()
    selftest()
    reader = load_reader(args.reader)
    ts = reader.times(args.clall)
    veto = reader.veto(ts)
    source = {tag:clean(x, veto[tag]) for tag,x in ts.items()}
    print('A>B sent N K M maxK/N maxM/N 1200 60 minN max(10M-3N) relaxed minN max(10M-3N)'
          ' H_force70 minK70 minK90 minK95 minK99 minK100')
    for day, b, a, dt in reader.EDGES:
        for i,j,off in [(a,b,dt), (b,a,-dt)]:
            print(audit(ts, source, day+i, day+j, off, 2 if args.half else 1), flush=True)
