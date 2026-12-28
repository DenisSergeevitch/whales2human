"""Small-pair replication by fixing both ends before matching interiors."""
import csv
from pathlib import Path
import runpy
import sys
import numpy as np


def expand(state, k, elapsed, y):
    """Branch on all eligible interior target marks and narrow the slope."""
    a, b, end, prev, lo, hi = state
    u = elapsed[a, k]
    # Pad the lookup only. Exact interval tests below decide membership.
    left = np.maximum(prev+1, y.searchsorted(y[b]+u*(1+lo)-.002000001))
    right = np.minimum(end, y.searchsorted(y[b]+u*(1+hi)+.002000001))
    count = np.maximum(right-left, 0)
    idx = np.repeat(np.arange(len(a)), count)
    j = left[idx] + np.arange(len(idx)) - (count.cumsum()-count)[idx]
    err = y[j]-y[b[idx]]-u[idx]
    low = np.maximum(lo[idx], (err-.002)/u[idx])
    high = np.minimum(hi[idx], (err+.002)/u[idx])
    ok = low <= high
    return a[idx[ok]], b[idx[ok]], end[idx[ok]], j[ok], low[ok], high[ok]


def directed(x, y):
    grid = np.lib.stride_tricks.sliding_window_view(x, 8)
    gaps = np.diff(grid)
    starts = np.flatnonzero((gaps.min(1) >= .1) & (gaps.max(1) <= 2) & (gaps.std(1) > .025))
    elapsed = grid[starts] - x[starts, None]
    last = elapsed[:, -1]
    order = np.argsort(last)
    # Seven target marks require an index difference of at least six.
    counts = np.maximum(y.searchsorted(y+14.017)-np.arange(len(y))-6, 0)
    b = np.repeat(np.arange(len(y)), counts)
    end = b+6+np.arange(len(b))-(counts.cumsum()-counts)[b]
    duration = y[end]-y[b]
    left = last[order].searchsorted((duration-.002000001)/1.001)
    right = last[order].searchsorted((duration+.002000001)/.999)
    count = right-left
    idx = np.repeat(np.arange(len(b)), count)
    a = order[left[idx]+np.arange(len(idx))-(count.cumsum()-count)[idx]]
    err = duration[idx]-last[a]
    lo = np.maximum(-.001, (err-.002)/last[a])
    hi = np.minimum(.001, (err+.002)/last[a])
    ok = lo <= hi
    initial = a[ok], b[idx[ok]], end[idx[ok]], b[idx[ok]], lo[ok], hi[ok]
    for skip in range(1, 7):
        state = initial
        for k in range(1, 7):
            if k != skip:
                state = expand(state, k, elapsed, y)
        yield from zip(starts[state[0]].tolist(), state[1].tolist())


def peak(origins, x, y):
    hits = [(x[i]-y[j], int(x[i]//60)) for i, j in origins]
    best, edge = 0, None
    for low in sorted({lag for lag, _ in hits}):
        minutes = sorted({m for lag, m in hits if 0 <= lag-low <= 2})
        next_minute = minutes[0]
        n = 0
        for m in minutes:
            if m >= next_minute:
                n += 1
                next_minute = m+2
        if n > best:
            best, edge = n, low
    return best, edge


def main(root, helper):
    api = runpy.run_path(str(helper))
    old, search, stamps = api['load'](root)
    i, x, y = min(api['pairs'](old, stamps), key=lambda p: (len(p[1])+len(p[2]), p[0]))
    draw = search.plant(old, x, y, 363900+i, minimum=3)
    if draw is None:
        raise ValueError('unsupported plant')
    lag, _, original, starts, added = draw
    src = x[np.asarray(starts)[:, None]+np.arange(8)]
    joint = added + .0005*(src-src[:, :1])
    mix = np.union1d(y, np.delete(joint.ravel(), [3, 11]))
    rows = []
    for name, target in [('blank', y), ('two', np.union1d(y, added[:2])),
                         ('original', original), ('joint', mix)]:
        origins = set(directed(x, target))
        origins.update((a, b) for b, a in directed(target, x))
        n, edge = peak(origins, x, target)
        assert (n, edge) == search.peak(origins, x, target)
        hit = n >= 3 and (name in ('blank', 'two') or abs(edge-lag) <= 2)
        rows.append([i, len(x), len(y), name, len(origins), n, int(hit)])
    with Path(__file__).with_name('id-clockfoil.csv').open('w', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['pair', 'x_size', 'y_size', 'condition', 'origins', 'minutes', 'hit'])
        writer.writerows(rows)


if __name__ == '__main__':
    main(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv) > 2
         else Path(__file__).with_name('id_clockloss.py'))
