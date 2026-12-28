"""Common-distance feasibility with exact rational interval intersections."""
import csv
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, product
from math import sqrt
from pathlib import Path
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory

import numpy as np
from scipy.io import loadmat

C = 1500
STEP = 1_000_000  # steps per ms
HERE = Path(__file__).resolve().parent


def inputs(root, ledger):
    # Reuse only our own verified roster. Its aggregate output stays temporary.
    roster = HERE / 'id-bandcopy-creditpaths.py'
    if roster.is_file():
        code = roster.read_bytes()
    else:
        rev = '90cc794bea5872fd555caf2e7ab163edce39143a'
        code = subprocess.check_output(['git', 'show', rev + ':experiments/' + roster.name], cwd=HERE)
    assert sha256(code).hexdigest() == '7c4dcefb255ed0c04ab4681ecf00e8ad1abda92c6ef55635a375307f92d5cd89'
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / 'keys.py'
        path.write_bytes(code)
        saved = sys.argv
        try:
            sys.argv = [str(path), str(root), str(ledger)]
            keys = runpy.run_path(str(path))
        finally:
            sys.argv = saved
    depths = {}
    hashes = ['f8a49612a76605918ee1876c7d5b16911c81ad5a3e2c3ced080f019aa879d82e',
              'b7baa5cc481c90b2492d3cb0ade81c56fd33735ef0a8d885e965e5388c059853']
    for tag, digest, rows in zip('ab', hashes, keys['rows']):
        path = root / 'S06' / f'sw15_091{tag}prh10.mat'
        assert sha256(path.read_bytes()).hexdigest() == digest
        mat = loadmat(path, variable_names=['p', 'fs'], squeeze_me=True)
        assert mat['fs'] == 10 and mat['p'].ndim == 1
        for i in rows:
            p = float(mat['p'][int(keys['start'][i] * 10)])
            assert np.isfinite(p)
            depths[i] = max(F(0), F(p))
    return keys, depths


def terms(run, reverse, keys, depths):
    """Lag in metres, absolute depth difference, owner sign and owner depth."""
    for i, j in run:
        a_owns = bool(keys['focal'][i]) != reverse
        yield (C * F(keys['start'][j] - keys['start'][i]), abs(depths[i] - depths[j]),
               1 if a_owns else -1, depths[i if a_owns else j])


def bounds(a, b, x, y, width):
    """Closed interval in H² where the two implied offsets differ by at most width."""
    lag, d, s, p = a
    other, e, t, q = b
    z = s * (lag - other) + 2 * (x * p - s * t * y * q)
    if s == t and d < e:
        z = -z
    lo, hi = z - width, z + width

    def inverse(u):
        return ((u*u + d*d - e*e) / (2*u))**2 - d*d

    if s != t:  # increasing sum
        if hi < d + e:
            return None
        return (0 if lo <= d + e else inverse(lo), 0 if hi == d + e else inverse(hi))
    if d == e:
        return (0, None) if lo <= 0 <= hi else None
    gap = abs(d - e)  # decreasing absolute difference, strictly positive at finite H
    if hi <= 0 or lo > gap:
        return None
    return (0 if hi >= gap else inverse(hi), None if lo <= 0 else inverse(lo))


def feasible(events, ticks, direct=False):
    """Each call pattern defines one interval. Cache each edge's four possibilities."""
    memo = {}
    width = F(2 * C * ticks, STEP * 1000)
    edges = list(combinations(range(len(events)), 2))
    for pattern in product((0,) if direct else (0, 1), repeat=len(events)):
        low, high = 0, None
        for i, j in edges:
            key = i, j, pattern[i], pattern[j]
            if key not in memo:
                memo[key] = bounds(events[i], events[j], pattern[i], pattern[j], width)
            interval = memo[key]
            if interval is None:
                break
            left, right = interval
            low = max(low, left)
            if right is not None:
                high = right if high is None else min(right, high)
            if high is not None and low > high:
                break
        else:
            assert high is not None and low >= 0
            yield pattern, low, high


def minimum(events, direct):
    lo, hi = -1, STEP
    while not next(feasible(events, hi, direct), None):
        lo, hi = hi, hi * 2
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if next(feasible(events, mid, direct), None):
            hi = mid
        else:
            lo = mid
    return max(0, lo) / STEP, hi / STEP


def numerical(events, direct):
    """Independent check using active extrema of unsquared offsets, no inverse roots."""
    lag, gap, sign, own = np.asarray(events, dtype=float).T
    patterns = np.array(list(product((0,) if direct else (0, 1), repeat=len(events))))
    # Remove common lag for conditioning. Active range is a maximum over ordered
    # differences. Each is monotone. A descending active term rules out smaller H.
    base = lag - lag[0] + 2 * sign * own * patterns

    def evaluate(h):
        r = np.hypot(h[:, None], gap)
        offsets = base - sign * r
        slope = -sign / np.maximum(r, 1e-100)
        i = np.arange(len(h))
        descending = slope[i, offsets.argmax(1)] < slope[i, offsets.argmin(1)]
        return np.ptp(offsets, axis=1) * 500 / C, descending

    lo = np.zeros(len(base))
    hi = np.ones(len(base))
    while np.any(falling := evaluate(hi)[1]):
        hi[falling] *= 2
    for _ in range(65):
        mid = (lo + hi) / 2
        falling = evaluate(mid)[1]
        lo = np.where(falling, mid, lo)
        hi = np.where(falling, hi, mid)
    return evaluate(hi)[0]


def main(root, ledger):
    keys, depths = inputs(root, ledger)
    # #3193 individual-switch first-mark witnesses with two own reflections.
    published = [321.107, 326.396, 332.215, 337.942, 344.007, 350.396, 356.722, 363.075, 382.421, 388.846]
    for switch, expected in zip(keys['published'], published, strict=True):
        a, b = terms(switch, True, keys, depths)
        low, _ = bounds(a, b, 1, 1, F(3))
        assert abs(sqrt(low) - expected) < .000501

    runs = []
    for first, last in keys['switches']:
        if not runs or runs[-1][-1] != first:
            runs.append([first])
        runs[-1].append(last)
    assert sum(map(len, runs)) == 23
    print('Events per maximal run', list(map(len, runs)))
    rows, solutions = [], []
    for number, run in enumerate(runs, 1):
        if len(run) < 3:
            continue
        for reverse in (False, True):
            events = list(terms(run, reverse, keys, depths))
            for direct in (True, False):
                passing = list(feasible(events, STEP, direct))
                lower, upper = minimum(events, direct)
                check = numerical(events, direct)
                assert lower - 1e-8 <= check.min() <= upper + 1e-8
                assert len(passing) == (check <= 1).sum()
                for flags, left, right in passing:
                    solutions.append(dict(run=number, roles='reversed' if reverse else 'listed',
                                          paths='direct' if direct else 'either',
                                          pattern=''.join('DR'[r] for r in flags),
                                          lower_H_m=round(sqrt(left), 6), upper_H_m=round(sqrt(right), 6)))
                rows.append(dict(run=number, switches=len(run)-1, events=len(run),
                                 roles='reversed' if reverse else 'listed',
                                 paths='direct' if direct else 'either', patterns=len(check),
                                 passing=len(passing), min_lag_lower_ms=lower, min_lag_upper_ms=upper,
                                 numerical_ms=round(float(check.min()), 9),
                                 min_passing_H_m=round(sqrt(min(v[1] for v in passing)), 6) if passing else '',
                                 max_passing_H_m=round(sqrt(max(v[2] for v in passing)), 6) if passing else ''))
    with (HERE/'id-bandcopy-jointpath-intervals.csv').open('w', newline='') as f:
        out = csv.DictWriter(f, fieldnames=solutions[0], lineterminator='\n')
        out.writeheader()
        out.writerows(solutions)
    with (HERE/'id-bandcopy-jointpath-counts.csv').open('w', newline='') as f:
        out = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


if __name__ == '__main__':
    main(Path(sys.argv[1]), Path(sys.argv[2]))
