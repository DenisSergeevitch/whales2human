"""Independent risk and feature reconstruction, conditional fits, and bound checks."""
from bisect import bisect_left, bisect_right
from collections import defaultdict
import csv
from decimal import Decimal
from importlib.util import module_from_spec, spec_from_file_location
import math
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import score
from score import U
import censor

spec = spec_from_file_location('earlier_check', HERE.parent/'join-end-audit/check.py')
earlier = module_from_spec(spec)
spec.loader.exec_module(earlier)


def read(root, drop):
    events = defaultdict(dict)
    b = defaultdict(set)
    a = defaultdict(list)
    with (root/score.prior.old.S19A).open(encoding='utf-8-sig', newline='') as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            if not r['Focal'].strip():
                continue
            t = [int(Decimal(r['TsTo'])*U)]
            for j in range(1, min(int(r['nClicks']), 41)):
                dt = int(Decimal(r['ICI'+str(j)])*U)
                if dt <= 0:
                    break
                t.append(t[-1] + dt)
            tag = r['Tag']
            if int(float(r['Focal'])):
                b[tag].update(t)
                events[tag][t[0]] = i
            else:
                a[tag].append(t)
    for tag, marks in b.items():
        rows = a[tag]
        if drop:
            rows = [r for r in rows if all(abs(x-y) > U//1000 for x in r for y in marks)]
        yield tag, events[tag], sorted({x for r in rows for x in r}), sorted(marks)


def reference(a, b, t):
    """Group only what is visible. One extra second resolves boundary restarts."""
    def split(seq):
        marks = seq[bisect_left(seq, t-61*U):bisect_left(seq, t)]
        return ([v for k, v in enumerate(marks) if k == 0 or v-marks[k-1] > U],
                [v for k, v in enumerate(marks) if k+1 == len(marks) or marks[k+1]-v > U])
    ap, ae = split(a)
    bp, _ = split(b)
    ends = [t-e for e in ae if t-e > U//4]
    return [math.log1p(sum(t-v <= 60*U for v in bp)),
            math.log1p(sum(U < t-v <= 60*U for v in ap)),
            math.log1p(sum(2*U < e <= 60*U for e in ends)),
            int(any(e <= 2*U for e in ends)),
            int(any(t-v <= U for v in ap)), int(any(10*U < t-v <= 11*U for v in ap)),
            int(bisect_left(a, t) != bisect_left(a, t-U))]


def verify_streams(root, data, drop):
    found = {(s.tag, s.time): s for s in data}
    n = 0
    for tag, starts, a, b in read(root, drop):
        for t, line in starts.items():
            j = bisect_left(b, t)
            if not j or b[j-1] < t-60*U:
                continue
            s = found.pop((tag, t))
            e = t - b[j-1]
            assert (line, b[j-1]) == (s.line, s.origins[0])
            clocks = {v for v in b if bisect_right(b, v) == bisect_left(b, v+e)}
            assert clocks == set(s.origins) and len(clocks) == len(s.origins)
            for v, x in zip(s.origins, s.x):
                now = v+e
                assert reference(a, b, now) == list(x)
                # Delete later marks and insert a tied mark for each role.
                # The 61-second prefix is enough for all history terms.
                ac = a[bisect_left(a, now-61*U):bisect_left(a, now)]
                bc = b[bisect_left(b, now-61*U):bisect_left(b, now)]
                assert bc[-1] == v
                assert score.features(now, score.history(ac, bc)) == list(x)
                assert score.features(now, score.history(ac+[now], bc+[now])) == list(x)
                n += 1
    assert not found
    print('verified open events and prefix comparisons', len(data), n)


def check_scores(data):
    blocks = score.held_scores(data)
    sizes = np.array([len(s.x) for s in data])
    days = np.array([s.day for s in data])
    X = np.vstack([s.x for s in data])
    error = 0.
    estimates = np.empty((len(data), 4))
    for day in sorted(set(days)):
        train = days != day
        test = ~train
        mask = train.repeat(sizes)
        ids = np.repeat(np.arange(train.sum()), sizes[train])
        ix = np.r_[0, np.cumsum(sizes[train])[:-1]]
        tst = np.r_[0, np.cumsum(sizes[test])[:-1]]
        for model, cols in enumerate(([0,1,2,3], [0,1,2,3,4], [0,1,2,3,5], [0,1,2,3,6])):
            coef = earlier.separate_fit(X[mask][:, cols], ids, ix)
            z = X[~mask][:, cols] @ coef
            estimates[test, model] = z[tst] - np.logaddexp.reduceat(z, tst)
    for z, check in zip(blocks, estimates):
        error = max(error, np.max(abs(score.prior.logp(z)-check)))
    assert error < 1e-7
    print(f'SciPy check {len(data)} events max difference {error:.2g}, gains',
          *(f'{v:+.8f}' for v in (estimates[:,1:]-estimates[:,:1]).mean(0)))
    return blocks


def optimize(z, include, minimize):
    """Iterate a ratio fixed point instead of sorting the optional terms."""
    a, b = np.exp(z[:, :2]).T
    r = a.sum()/b.sum()
    for _ in range(len(a)+2):
        mask = include | ((a < r*b) if minimize else (a > r*b))
        v = a[mask].sum()/b[mask].sum()
        if abs(v-r) < 1e-13:
            return math.log(v*b[0]/a[0]), v
        r = v
    raise ArithmeticError('Ratio check did not converge')


def fractional(options, col, minimize=True):
    """Optimize a ratio of sums by bisecting the sum of optimal residuals."""
    left, right = -100., 100.
    for _ in range(60):
        r = (left+right)/2
        choose = min if minimize else max
        f = sum(choose(choice[col]-r*choice[0] for choice in pair) for pair in options)
        if f > 0:
            left = r
        else:
            right = r
    return (left+right)/2


def tag_bounds(panel):
    keep = {s.origins[0] for s, _ in panel}
    low, high = 0., 0.
    switches = defaultdict(list)
    for s, z in panel:
        locked = np.array([base or v in keep for base, v in zip(s.old, s.origins)])
        g, r = optimize(z, locked, True)
        low += g
        high += optimize(z, locked, False)[0]
        a, b = np.exp(z[:, :2]).T
        d = a-r*b
        q = np.abs(d[~locked]).sum()
        scale = math.log1p(q/(r*b.sum()))/q if q else 0.
        for j in np.flatnonzero(~locked):
            switches[s.origins[j]].append((s.time-s.origins[0], d[j]*scale))

    # Score every possible single cutoff by direct comparison with each entry.
    penalty = 0.
    for items in switches.values():
        e, cost = np.asarray([t for t, _ in items], dtype=object), np.asarray([c for _, c in items])
        wrong = (e[None, :] <= np.r_[0, e][:, None]) != (cost < 0)
        penalty += np.min(wrong @ np.abs(cost))
    bound, feasible, _ = censor.single(panel)
    assert abs(low+penalty-bound) < 1e-8 and bound <= feasible+1e-8
    return len(panel), low, high, low+penalty, feasible


def check_bounds(data, blocks):
    old = np.array([s.target for s in data])
    limits = []
    by_tag = defaultdict(list)
    for s, z in zip(data, blocks):
        base = s.old.copy()
        base[0] = True
        pair = [optimize(z, base, m)[0] for m in (True, False)]
        assert max(abs(np.array(score.limits(z, s.old)) - pair)) < 1e-10
        limits.append(pair)
        by_tag[s.tag].append((s, z))
    for k in (0, 1):
        options = [[(1, g[k])] if keep else [(0, 0.), (1, g[k])] for g, keep in zip(limits, old)]
        bound = score.with_events(np.array(limits)[:,k], old, k==0)[0]
        assert abs(fractional(options, 1, k==0)-bound) < 1e-10

    options = []
    for panel in by_tag.values():
        options.append((tag_bounds([(s,z) for s,z in panel if s.target]), tag_bounds(panel)))
    fixed, tags, _, _ = score.coupled(data, blocks)
    _, single = censor.combined(data, blocks)
    for col, result in enumerate([*tags, *single], 1):
        assert abs(fractional(options, col, col != 2)-result) < 1e-10
    assert max(abs(sum(p[1][j+1] for p in options)/len(data)-fixed[j]) for j in (0,1)) < 1e-10
    print('verified optional competitors, event selection, tag and single-cutoff bounds', len(data))


def main(root):
    data, first = score.panels(root)
    verify_streams(root, data, False)
    for active in (data, [s for s in data if s.day != score.DAY]):
        check_scores([s.original() for s in active if s.target])
        check_bounds(active, check_scores(active))
    check_scores([s for s in data if s.tag in first])
    clean, _ = score.panels(root, True)
    verify_streams(root, clean, True)
    check_scores(clean)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
