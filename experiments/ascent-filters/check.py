"""Replay filter combinations on the published paired-rowreset panel."""
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.optimize import linprog

# @loglapa 82903f2430d199c79752d89995fdff2a50acb379, hashes from #3733.
PINS = {
    'paired_rowreset.py': 'd148c4cb76109d30a19847409f78e7b9f3539c651a3ae762ea9ea67138023f26',
    'paired_context.py': '8bad37a8550c3d3516df9ecf05f5209c45f8dab86a826e9af0aca0b0a8040526',
    'paired_quiet.py': 'c2f4124e1e051f0c7866f5a283dceb7f3e42527831cc56fb216327dd0cde6246',
    'paired_swing.py': 'f94d699e579600cd42e593bc060cf3ea8466818a574f9b2bc390f61d2319bcf5',
    '../tools/s06.py': '7dfe2926e01b40ab0552cba2aaf760402dd727e9675e2101cb70e132d12fd139',
    'inputs.sha256': 'dab192fd1443e1a41176ff4dabc7b92cec9c0d8bc9ca98e846005a1542174747',
    'recipient-pace.sha256': '2f1ea3183e6a29eb35749841dbe4b6a85c52c405e36ef77b83efd2d5da542713',
}
DAYS = ('078', '090', '091')
SKIPS = {'091a': 64320, '078c': 163460}
EPS = 1e-10


def recover(parent, mat, table):
    src = parent / 'experiments'
    for name, expected in PINS.items():
        if sha256((src / name).read_bytes()).hexdigest() != expected:
            raise ValueError(f'Source hash mismatch in {name}')
    p = runpy.run_path(str(src / 'paired_rowreset.py'))
    ctx = p['ctx']
    calls = ctx['markers'](table)
    depth = {k: ctx['sensors'](mat, k) for k in calls}
    log = StringIO()
    with redirect_stdout(log):
        rows = p['cohort'](calls, depth, 'main')
    cases = [r for r in map(json.loads, log.getvalue().splitlines()) if r['kind'] == 'case']
    assert len(rows) == 68 and list(rows) == [r['key'] for r in cases]
    return p, depth, cases, p['inputs'](rows)


def screens(faults, depth, cases):
    def clean(tag, lo, hi):
        if tag in SKIPS and lo <= SKIPS[tag] <= hi:
            return False
        return all(round(10*b)+10 < lo or round(10*a)-10 > hi
                   for a, b in faults.get('sw15_' + tag, []))

    no_fault, no_rise, missing = [], [], []
    for r in cases:
        a, b = [s.split(':')[0] for s in r['key'].split('/')]
        t, s = r['t'], r['s']
        no_fault.append(clean(a, s-99, s) and clean(b, t-200, t+50))
        triple = depth[b][[t-200, t-100, t]] if t >= 200 else [np.nan]*3
        missing.append(not np.isfinite(triple).all())
        no_rise.append(not missing[-1] and not np.all(np.diff(triple) <= -3))
    return tuple(map(np.array, (no_fault, no_rise, missing)))


def supported(query, train):
    # #3785 unrestricted convex hull, in the original units of each speed.
    delta = train - query
    diff = np.hstack((delta, -delta)).T
    n = len(train)
    sol = linprog(np.r_[np.zeros(n), 1], np.c_[diff, -np.ones(8)], np.zeros(8),
                  np.array([np.r_[np.ones(n), 0]]), [1.], bounds=(0, None),
                  method='highs', options={'primal_feasibility_tolerance': EPS,
                                           'dual_feasibility_tolerance': EPS})
    if not sol.success:
        raise ValueError(sol.message)
    assert abs(sol.x[:-1].sum()-1) < 1e-9
    assert abs(max(abs(sol.x[:-1] @ delta))-sol.fun) < 1e-9
    return sol.fun <= 1e-8


def upward(pred):
    # #3688 strict projection. A tie goes to the downward ray.
    pred[:, :, :15] = pred[:, :, :15].clip(min=0.)
    paths = pred.reshape(*pred.shape[:2], 4, 5)
    down, up, distance, net = np.moveaxis(np.diff(paths, axis=-1, prepend=0.), 2, 0)
    d = (down + distance + net).clip(min=0.)/3
    u = (up + distance - net).clip(min=0.)/3
    return np.where(u > d, u, 0.)[:, :, :4].sum(axis=2)


def predict(train, test, data, motion):
    # 2729 uses sign of A's latest speed, the absolute A-B speed difference
    # and B's log ratio of its last two gaps, adjusted for history.
    days, mag, signs, base, y = (data[i] for i in (1, 3, 4, 6, 8))
    current = data[9][:, 3]
    history = data[10][:, 3] * np.array([.5**(float(b)/5) for b in data[16]])
    factor = mag[:, 6] * signs[1]
    z = data[2][:, 3] * factor
    idx = [np.flatnonzero(train & (days == d)) for d in np.unique(days[train])]
    assert len(idx) == 2
    den = np.mean([np.mean(z[ix]**2) for ix in idx])
    cross = np.mean([(z[ix, None]*(y[ix]-base[ix])).mean(axis=0) for ix in idx], axis=0)
    slope = .8*cross/den if den > 1e-12 else np.zeros(20)
    donors = []
    for ix in idx:
        dist = ((motion[test, None, :]-motion[ix])**2).sum(axis=-1)
        donors.append(ix[dist.argmin(axis=1)])
    features = np.column_stack([z[test]] + [(current[k]-history[test])*factor[test]
                                             for k in donors])
    return upward(base[test, None, :] + features[:, :, None]*slope)


def evaluate(data, keep):
    days, mag, signs, base, y = (data[i] for i in (1, 3, 4, 6, 8))
    recent = mag[:, [0, 3]] * signs[[1, 0]].T
    change = mag[:, [2, 5]] * signs[[3, 2]].T
    motion = np.column_stack((recent, recent-change))
    forecast = np.full((len(days), 3), np.nan)
    inside = np.zeros(len(days), bool)
    for d in DAYS:
        train = keep & (days != d)
        test = np.flatnonzero(keep & (days == d))
        if not len(test) or len(np.unique(days[train])) != 2:
            continue
        inside[test] = [supported(motion[i], motion[train]) for i in test]
        forecast[test] = predict(train, test, data, motion)
        changed = list(data)
        changed[8] = y.copy()
        changed[8][test] += 100
        np.testing.assert_array_equal(forecast[test], predict(train, test, changed, motion))
    error = abs(forecast-y[:, 8:9])
    actual, persistence, borrowed = error[:, 0], abs(base[:, 8]-y[:, 8]), error[:, 1:].mean(1)
    scores = np.column_stack((actual, persistence, borrowed,
                              persistence-actual, borrowed-actual))
    return scores, inside, forecast


def show(scores):
    return ' '.join(f'{0 if abs(x) < 1e-13 else x:.9f}' for x in scores)


def main(parent, mat, table):
    p, depth, cases, data = recover(parent, mat, table)
    days = data[1]
    f, a, missing = screens(p['ctx']['s06']['FAULTS'], depth, cases)

    def counts(mask):
        return [int(sum(mask & (days == d))) for d in DAYS]

    def daily(scores, mask):
        return np.array([scores[mask & (days == d)].mean(0) for d in np.unique(days[mask])])

    all_rows = np.ones(len(days), bool)
    assert counts(all_rows) == [3, 41, 24]
    print('Dates 2015-03-19 2015-03-31 2015-04-01')
    print('Panel', counts(all_rows), 'fault', counts(~f), 'rising', counts(~a & ~missing),
          'missing endpoints', counts(missing))
    print('Metres. Actual MAE, speed MAE, borrowed MAE, speed gain, borrowed gain')
    for label, keep in [('', all_rows), ('F', f), ('A', a), ('FA', f & a)]:
        scores, inside, pred = evaluate(data, keep)
        valid = np.isfinite(scores).all(axis=1)
        if not label:
            original = scores
            old_pred = pred
            baseline = daily(original, valid).mean(0)
            np.testing.assert_allclose(baseline[-2:], [.020242, .031565], atol=1e-6, rtol=0)
            assert counts(inside) == [0, 4, 12] and (pred[inside] == 0).all()
        for m in (False, True):
            key = (label + 'M'*m) or 'none'
            mask = inside if m else valid
            print(key, counts(mask), 'unavailable folds by case', counts(keep & ~valid))
            if not mask.any():
                print('  unresolved')
                continue
            values = daily(scores, mask)
            result = values.mean(0)
            fixed = daily(original, mask).mean(0)
            split = fixed-baseline, result-fixed
            np.testing.assert_allclose(result-baseline, sum(split), atol=EPS, rtol=0)
            print('  final', show(result))
            print('  composition', show(split[0]))
            print('  refit and donors', show(split[1]))
            zero = (pred == 0).all(axis=1) & (data[6][:, 8] == 0)
            print('  all forecasts zero', counts(mask & zero))
            print('  positive measured ascent', counts(mask & (data[8][:, 8] > 0)))
            print('  changed actual forecasts', counts(mask & (abs(pred[:, 0]-old_pred[:, 0]) > EPS)))
            stable = len(values) > 1 and np.all(result[-2:] > EPS)
            for i, day in enumerate(np.unique(days[mask])):
                print('  day', day, show(values[i]))
                if len(values) > 1:
                    left = np.delete(values, i, axis=0).mean(0)[-2:]
                    print('  omit', day, 'gains', show(left))
                    stable = stable and np.all(left > EPS)
            if key == 'FAM':
                print('Joint result', 'insufficient dates' if len(values) < 2 else
                      'stable' if stable else 'no stable joint advantage')


if __name__ == '__main__':
    main(*map(Path, sys.argv[1:]))
