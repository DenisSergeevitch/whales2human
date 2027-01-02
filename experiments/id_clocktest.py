"""Fixed-path sensitivity using the four active-background plants from #3534."""
from collections import Counter
import csv
from itertools import combinations
from pathlib import Path
import runpy
import sys

import numpy as np

RATES = (0, -0.5, 0.5, -1, 1)


def paths(x, y, draw):
    lag, _, original, starts, copied = draw
    src = x[np.asarray(starts)[:, None] + np.arange(8)]
    u = src - src[:, :1]
    err = 1000 * (copied[:, 1:] - copied[:, :1] - u[:, 1:])
    low = np.max((-2 - err) / u[:, 1:], axis=1)
    high = np.min((2 - err) / u[:, 1:], axis=1)
    assert np.all(np.diff(src[:, 0] // 60) >= 2)
    offsets = src[:, 0] - copied[:, 0]
    assert np.ptp(offsets) <= 2 and max(abs(offsets - lag)) <= 2
    for rate in RATES:
        shifted = copied + rate / 1000 * u
        mix = np.union1d(y, shifted)
        if rate == 0:
            assert np.array_equal(mix, original)
        positions = np.searchsorted(mix, shifted)
        assert np.array_equal(mix[positions], shifted)
        allowed = (low <= rate) & (rate <= high)
        direct = np.max(abs(shifted - shifted[:, :1] - u), axis=1) <= .002
        assert np.array_equal(allowed, direct)
        gaps = np.diff(shifted)
        shape = ((gaps >= .1) & (gaps <= 2)).all(axis=1) & (gaps.std(axis=1) > .025)
        steps = np.diff(positions)
        space = ((steps >= 1) & (steps <= 3)).all(axis=1)
        yield rate, np.select([~allowed, ~shape, ~space], ['time', 'shape', 'crowded'], 'ok')


def summarize(rows, omit, rate):
    pool = [r for pair, r in rows if omit not in pair]
    supported = [r for r in pool if r is not None]
    counts = Counter(reason for r in supported for reason in r[rate])
    result = dict(omit=omit or 'none', ms_per_s=rate, pairs=len(pool),
                  unsupported=len(pool)-len(supported))
    for k in ('time', 'shape', 'crowded', 'ok'):
        result[k] = counts[k]
    passed = np.array([r[rate] == 'ok' for r in supported], bool).reshape(-1, 4)
    baseline = np.array([r[0] == 'ok' for r in supported], bool).reshape(-1, 4)
    result.update(lost=(baseline & ~passed).sum(), gained=(passed & ~baseline).sum())
    n, n0 = passed.sum(axis=1), baseline.sum(axis=1)
    for k in range(5):
        result[f'paths_{k}'] = (n == k).sum() + (result['unsupported'] if k == 0 else 0)
    result.update(three_plus=(n >= 3).sum(), lost_three=((n0 >= 3) & (n < 3)).sum(),
                  gained_three=((n0 < 3) & (n >= 3)).sum())
    return result


def main(root, helper):
    old, search, stamps = runpy.run_path(str(helper))['load'](root)
    first = {d: stamps[min(s for s in stamps if s[:8] == d)] for d in old.DAYS}
    rows = []
    for i, (a, b) in enumerate(combinations(old.DAYS, 2)):
        x, y = first[a], first[b]
        draw = search.plant(old, x, y, 352600+i, minimum=3)
        rows.append(((a, b), None if draw is None else dict(paths(x, y, draw))))
    assert len(rows) == 28
    results = [summarize(rows, omit, rate) for omit in [None, *old.DAYS] for rate in RATES]
    with Path(__file__).with_name('id-clocktest.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=results[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(results)


if __name__ == '__main__':
    main(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv) > 2
         else Path(__file__).with_name('id_clockloss.py'))
