"""Reproduce the six-cell forecast with original public inputs kept outside Git."""
import argparse
import os
import sys
from pathlib import Path

for var in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[var] = '1'
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from windows import build, prepare
from joint import fit_fold, six
from pilot import fixture


def mean_by_group(g, values):
    return np.array([values[g == k].mean(0) for k in np.unique(g)])


def fit(windows, older=False):
    x = np.array([v.features for v in windows], dtype=float)
    if older:
        # A onset count minus 2 to minus 1 is computed on exactly the
        # same prefix and assigned as a separate replacement flag.
        x[:, 0] = [v.delayed for v in windows]
    c = x[:, 0].astype(bool)
    # B click and onset ages, and the most recent movement.
    x = np.column_stack((x, c[:, None]*x[:, [2, 7, -2]]))
    y = np.array([v.category for v in windows])
    m = np.array([v.moved for v in windows])
    g = np.array([v.day for v in windows])
    s = np.array([v.stale for v in windows])
    a = np.array([v.lead for v in windows])
    pred = np.empty((len(x), 5, 6))
    ks = []
    for day in np.unique(g):
        test = g == day
        margins, k = fit_fold(x, y, m, c, ~test)
        mods = [1., np.where(c[test], 2., 1.), np.where(c[test], .5, 1.),
                np.where(a[test], 2., 1.), np.where(s[test], 2., 1.)]
        for i, adjust in enumerate(mods):
            pred[test, i, :] = six(margins[test], k*adjust)
        ntrain = int(np.sum((g != day) & ~c & (y != 2)))
        ks.append((k, ntrain))
    assert np.allclose(pred.sum(2), 1)
    for cols in ([0,1], [2,3], [4,5], [0,2,4]):
        assert np.allclose(pred[:, :, cols].sum(2), pred[:, :1, cols].sum(2),
                           rtol=0, atol=1e-14)
    loss = -np.log(pred[np.arange(len(y)), :, 2*y + 1 - m.astype(int)])
    gain = loss[:, [0]] - loss[:, 1:]
    assert np.all(gain[(y == 2) | ~c, 0] == 0)
    return g, c, a, s, y, m, gain, loss, ks, pred


def summary(label, data, older=False, details=False):
    if len(set(v.day for v in data)) < 2:
        print(label, 'unscored, fewer than two groups')
        return
    g, c, lead, stale, y, m, gain, loss, ks, pred = fit(data, older)
    by = mean_by_group(g, gain)
    overall = by.mean(0)
    print(label, 'groups grid cues lead stale', len(by), len(g), int(c.sum()),
          int(lead.sum()), int(stale.sum()), 'gains', *[f'{z:+.8f}' for z in overall])
    print('  cue groups R N E', len(np.unique(g[c])), *np.bincount(y[c], minlength=3))
    if not details:
        return
    # Check the marginal forecasts and give the size of the joint update.
    rm = pred[c, :, 0]
    print('  cue RM sums reference and doubled', *[f'{z:.4f}' for z in rm[:, :2].sum(0)])
    print('  cue-only R and M (sum of predictions, observed)',
          f'{pred[c, 0, :2].sum():.3f}', int((c & (y == 0)).sum()),
          f'{pred[c, 0, ::2].sum():.3f}', int((c & m).sum()))
    print('  losses', *[f'{z:.8f}' for z in mean_by_group(g, loss).mean(0)])
    if c.any():
        print('  cue-only gain', f'{mean_by_group(g[c], gain[c, 0]).mean():+.8f}')
    for flag in (1, 0):
        keep = c == flag
        counts = np.bincount(2*y[keep] + 1 - m[keep].astype(int), minlength=6)
        print('  cue', flag, 'RM R- NM N- EM E-', *counts)
    print('  group n cue train-noC-nonE K gain reverse lead stale')
    for j, k in enumerate(np.unique(g)):
        base, n = ks[j]
        idx = g == k
        print(f'  {j+1:2d}', idx.sum(), c[idx].sum(), n, f'{base:.6f}',
              *[f'{u:+.8f}' for u in by[j]])
    z = by[:, 0]
    leave = (z.sum()-z)/(len(z)-1)
    sample = np.random.default_rng(4053).choice(z, (10000, len(z))).mean(1)
    print('  omissions', f'{leave.min():+.8f}', f'{leave.max():+.8f}',
          'bootstrap', *[f'{u:+.8f}' for u in np.quantile(sample, [.025,.975])])
    return overall


def run(args):
    fixture()
    plan, inventory = prepare(args.source, args.directory, args.tools, args.labels, args.all_files)
    if args.all_files:
        original, _ = prepare(args.source, args.directory, args.tools, args.labels)
        assert inventory['verified'] == 27 and not inventory['unavailable']
        print('all ordered eligible views identical', original == plan)
        for i, label in ((0, 'first'), (-1, 'last')):
            earlier = {v[i][1] for v in original}
            later = {v[i][1] for v in plan}
            print('change of view', label, 'dropped', len(earlier-later),
                  'new', len(later-earlier))
    print('views', dict(inventory), 'selected dates', len(plan))
    sets, checks = build(plan, shifts=(0, -200_000, 200_000))
    main = sets[0]
    print('selection', dict(checks))
    print('Order of gains: doubled, halved, future, stale.')
    summary('primary', main, details=True)
    summary('spaced', [v for v in main if v.second % 3 == 0])
    summary('continuous', [v for v in main if v.continuity])
    summary('clean', [v for v in main if v.clean])
    summary('older flag', main, older=True)
    for k in (-200_000, 200_000):
        summary(f'sensor {k/1e6:+.1f}', sets[k])
        a = {(v.day, v.second): v.moved for v in main}
        b = {(v.day, v.second): v.moved for v in sets[k]}
        print('  removed added motion-changes', len(a.keys()-b.keys()),
              len(b.keys()-a.keys()), sum(a[j] != b[j] for j in a.keys() & b.keys()))
    other, _ = build(plan, index=-1)
    summary('last view', other[0])


def parse():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('directory', type=Path)
    parser.add_argument('--all-files', action='store_true',
                        help='Run the extension with all 27 S06 versions checked')
    parser.add_argument('--tools', type=Path, default=HERE.parents[1]/'tools')
    parser.add_argument('--labels', type=Path, default=HERE.parent/'behaviour-labels')
    return parser.parse_args()


if __name__ == '__main__':
    run(parse())
