"""Rebuild T-1806 and fit a single common law within each analysis."""

import argparse
import hashlib
import importlib.util
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from ranks import cells, solve


def parent():
    path = HERE.parent / 'after-overlap' / 'score.py'
    assert hashlib.sha256(path.read_bytes()).hexdigest() == (
        'fd3d285f5c71c84e951797786c40df54595b5f83b3fb886c01f75354d6808333')
    spec = importlib.util.spec_from_file_location('parent', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.censor(True)
    return module


P = parent()


def rates(k, clock):
    """W and combined C rates on the union of aged quarter-second grids."""
    edges = np.arange(1, 121)/4
    times = np.unique(np.concatenate([[0., 3., 15.]] + [edges-a for _, a, *_ in k.run]))
    times = times[(0 <= times) & (times <= 15)]
    mid = (times[1:] + times[:-1])/2
    pairs = np.zeros((2, len(mid)))
    pairs[1] = clock.newcomer
    for side, age, prev, recent in k.run:
        bins = np.minimum(((mid + age) * 4).astype(int), 120)
        pairs[side] += np.array(clock.curve(side, prev, recent))[bins]
    return times, pairs


def visible(k):
    if not k.cue:
        return True
    first = k.pair[0]
    for c in k.home.between(k.t + P.MS10, k.t + 1):
        if c.focal == 0 and not P.is_copy(c, first, k.t + 1):
            return c.clicks[2] <= k.t + 1
    raise ValueError('joined without a candidate')


def arm(study, cohort, n, omitted):
    """One subset. Keep unresolved anchors in the unconditioned early bound."""
    sums = np.zeros((3, n, n))
    counts = np.zeros(2)
    observed, total = 0, 0
    raw_w, bound, early = 0., np.zeros(2), np.zeros(2)
    maxerr = 0.
    for k in cohort:
        clock = study.clocks(k.date, omitted) if omitted else study.clocks(k.date)
        matrix, low, high, before, end, ind = cells(n, *rates(k, clock))
        raw_w += before[0]
        baseline = clock.race(k.run) if omitted else k.p
        maxerr = max(maxerr, abs(matrix.mean()-baseline))
        if k.y is None:
            continue
        total += 1
        observed += k.y
        counts[k.y] += int(k.next.t <= k.t + 4)
        early += ind
        bound += before/end.max()
        sums += np.array([matrix, low, high])
    assert maxerr < 1e-10
    print(f'{len(cohort):3}/{total:3} C {observed:3}/{sums[0].mean():7.3f}'
          f'  W {counts[0]:3.0f}/{early[0]:7.3f}/{bound[0]:7.3f}/{raw_w:7.3f}'
          f'  C {counts[1]:3.0f}/{early[1]:7.3f}/{bound[1]:7.3f}')
    if total:
        return sums / total, observed / total


def run(study, name, n=64, omitted=None, screen=False, date=None, witness=None):
    rows = [k for k in study.all if k.date != omitted and (not date or k.date == date)
            and (not screen or visible(k))]
    print(name, n)
    arms = [arm(study, [k for k in rows if k.cue == side], n, omitted) for side in (1, 0)]
    if date or None in arms:
        return
    exact, low, high = np.stack([item[0] for item in arms], axis=1)
    target = np.array([item[1] for item in arms])
    for sym in (False, True):
        gap, p, means, _ = solve(exact, exact, target, sym)
        outer, _, _, _ = solve(low, high, target, sym)
        assert outer <= gap+1e-8
        result = ''
        if gap <= 1e-6:
            cap, p, means, _ = solve(exact, exact, target, sym, cap=True)
            result = f' min density cap {cap:.6f}'
        if witness is not None and not sym:
            np.savetxt(witness, p, fmt='%.17g')
        print(f'{"symmetric" if sym else "any      "} gap {gap:.8f} outer {outer:.8f}'
              f'  C fractions {means[0]:.8f} {means[1]:.8f}' + result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('--witness', type=Path, help='write the main 64-bin law outside Git')
    args = parser.parse_args()
    codas, skipped = P.read_s19a(args.directory)
    P.mark_disputed(codas)
    first = [c for c in codas if c.tag in P.FIRST]
    study = P.Study(first)
    print('valid / dropped / REC / dates', len(first), sum(skipped[t] for t in P.FIRST),
          len(study.recs), len(study.dates))
    print('exclusions', dict(study.tally))
    print('anchors / resolved', len(study.all), len(study.cases))
    for cue, count, cases, expected in [(1, 98, 262, 139.6), (0, 323, 544, 348.2)]:
        actual = P.arm(study.cases, cue)
        assert actual[:2] == (count, cases) and round(actual[2], 1) == expected
    print('joined then plain. all/scored, C observed/independent, through opener+4')
    print('W early observed/independent/upper/all upper, C early observed/independent/upper')
    for n in (64, 32, 16):
        run(study, 'full', n, witness=args.witness if n == 64 else None)
    for day in study.dates:
        run(study, 'date '+day, date=day)
    for day in study.dates:
        run(study, 'refit without '+day, omitted=day)
    run(study, 'three visible', screen=True)
    run(P.Study(first, one_clock=True), 'one C voice')


if __name__ == '__main__':
    main()
