"""T-4992. Replacement, portability and signal level on synthetic scenes."""
import argparse
from hashlib import sha256
from math import log, sqrt
from multiprocessing import Pool
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run  # pins CPU threads before importing NumPy
import numpy as np
from beam import detector, local
from checks import REFERENCE
from instrument import synth
from model import FEATURES, specialist, train

SX = 0.9950054070386335
M = 0.8762359465326037


def scores(work, study, tag, n):
    a = np.load(work / f'{study}_{tag}.npy', allow_pickle=False)
    assert a.shape == (2*n, 3) and np.isfinite(a).all()
    return a


def masks(work):
    # Same row order and bytes as the independent replay in issue 4995.
    for tag in 'NV':
        y = scores(work, 'add', tag, 5000)
        s, x, m = (y >= [.5, .5, .93]).T
        pair = s | x
        fresh = ~pair & m
        print(tag, 'add S X M', *(sha256(z.astype('u1').tobytes()).hexdigest()[:16]
                                   for z in (s, x, m)))
        print('miss gain weak baseline_FP added_FP total_FP',
              (~pair[1::2]).sum(), fresh[1::2].sum(), fresh[1::4].sum(),
              pair[::2].sum(), fresh[::2].sum(), (pair | m)[::2].sum())


def perturb(work, legacy):
    # Selected examples, not estimates of platform effects or their frequencies.
    from sklearn.base import clone
    t = np.load(work / 'T.npy', allow_pickle=False)
    for k, i, j, dtype in [('S', 4576, 3, np.float32), ('X', 25020, 8, np.float64)]:
        a = t[:, FEATURES[k]]
        b = a.copy()
        assert t[i, j] == dtype(t[i, j])
        b[i, FEATURES[k].index(j)] = np.nextafter(dtype(t[i, j]), dtype(np.inf))
        assert np.count_nonzero(a != b) == 1
        original = legacy[k][0]
        changed = clone(original).fit(b, np.arange(len(t)) % 2)
        old = original.predict_proba(a)[:, 1] >= .5
        fixed = original.predict_proba(b)[:, 1] >= .5
        refit = changed.predict_proba(a)[:, 1] >= .5
        print(k, 'training alerts changed fixed refit', (old != fixed).sum(), (old != refit).sum())


def report(label, flag):
    # Order is weak background, weak target, strong background, strong target.
    wf, wh, sf, sh = flag.reshape(-1, 4).sum(axis=0)
    print(label, 'FP weak_FP weak_hits strong_hits', wf+sf, wf, wh, sh)


def cutoff(panels, step, limit):
    # Count every complete score block, never splitting ties. At lower cutoffs
    # the number of hits cannot decrease. Use the lowest feasible cutoff.
    cuts = np.unique(np.concatenate(panels))
    fp = np.array([len(z) - np.searchsorted(np.sort(z), cuts, side='left')
                   for z in [a[::step] for a in panels]])
    index = np.flatnonzero(fp.max(axis=0) <= limit)[0]
    cut = cuts[index]
    # Second method: reject the (limit+1)-st highest background and all ties.
    last = max(np.partition(a[::step], -(limit+1))[-(limit+1)] for a in panels)
    for i, a in enumerate(panels):
        assert np.array_equal(a >= cut, a > last)
        assert np.count_nonzero(a[::step] >= cut) == fp[i, index]
    return float(cut)


def strict(work):
    panels = [scores(work, 'strict', tag, 4000) for tag in 'NV']
    for name, vec, fixed in [('SX', [a[:, :2].max(1) for a in panels], SX),
                             ('M', [a[:, 2] for a in panels], M)]:
        for step, limit in [(2, 40), (4, 20)]:
            cut = cutoff(vec, step, limit)
            if step == 2:
                assert cut == fixed
            print(name, 'common cutoff', cut, 'limit', limit)
            for tag, a in zip('NV', vec):
                report(tag, a >= cut)
    # Descriptive upper envelope on reused labels, separately in each panel.
    for tag, a in zip('NV', panels):
        pair = a[:, :2].max(1) >= .5
        cut = cutoff([a[:, 2]], 2, pair[::2].sum())
        report(tag + ' SX at .5', pair)
        report(tag + ' M at ' + str(cut), a[:, 2] >= cut)
        # Match the pair's expected alarm count by random alerts after M says no.
        b = a[:, 2] >= .93
        for step in (2, 4):
            q = (pair[::step].sum() - b[::step].sum()) / (~b[::step]).sum()
            assert 0 <= q <= 1
            gain = b[1::4].sum() + q*(~b[1::4]).sum() - pair[1::4].sum()
            print(tag, 'matched on', len(pair[::step]), 'backgrounds, weak gain %.5f' % gain)


def predict(pool, tag, start, n, legacy, fitted):
    tasks = [(tag, 8, i, i+10, 'local', None) for i in range(start, start+n, 10)]
    z, _ = run.build(pool, tasks, (2*n, 206))
    pair = [legacy[k][0].predict_proba(z[:, FEATURES[k]])[:, 1] for k in ('S', 'X')]
    y = np.column_stack(pair + [fitted.predict_proba(z[:, 12:])[:, 1]])
    assert np.isfinite(y).all()
    return y


def vary(task):
    tag, start = task
    waves, delays, db = [], [], []
    for i in range(start, start+20, 2):
        (x, y), tau, meta = synth(tag, 8, i)
        if meta[0]:
            continue  # negative has a replacement train, so y-x is not the target
        assert x.dtype == y.dtype == np.float32
        d = y - x
        waves.extend((x, x + .5*d, y, x + 2*d))
        delays.extend([tau]*4)
        delta = y.astype(float) - x.astype(float)
        db.append(10*np.log10((delta**2).sum() / (x.astype(float)**2).sum()))
    if not waves:
        return np.empty((0, 194)), []
    z, tau = np.stack(waves), np.stack(delays)
    return np.column_stack((detector(z, tau)[0], local(z, tau))), db


def levels(pool, tag, fitted):
    rows = pool.map(vary, [(tag, j) for j in range(90000, 94000, 20)])
    z, ratios = map(np.concatenate, zip(*rows))
    n = len(ratios)
    if not n:
        print(tag, 'no eligible scenes, inconclusive')
        return False
    assert z.shape == (4*n, 194) and np.isfinite(z).all() and np.isfinite(ratios).all()
    y = fitted.predict_proba(z)[:, 1]
    assert np.isfinite(y).all()
    flags = (y >= M).reshape(n, 4)
    gain = int((~flags[:, 2] & flags[:, 3]).sum())
    loss = int((flags[:, 2] & ~flags[:, 3]).sum())
    fp, half, base, twice = map(int, flags.sum(0))
    assert gain - loss == twice - base
    bound = (gain-loss)/n - sqrt(2*log(2/.05)/n)
    print(tag, 'level n excluded', n, 2000-n, 'median_dB %.5f' % np.median(ratios))
    print('FP half base twice gains losses', fp, half, base, twice, gain, loss,
          'lower %.6f' % bound)
    return bound > .10


def audit(work, jobs):
    for name in ['T.npy', 'fit_local.npy', 'strict_N.npy', 'strict_V.npy',
                 'add_N.npy', 'add_V.npy']:
        if sha256((work / name).read_bytes()).hexdigest() != REFERENCE[name]:
            raise ValueError(f'{name} differs from Linux reference. Keep and report both runs.')
    strict(work)
    legacy, fitted = train(work), specialist(work)
    perturb(work, legacy)
    with Pool(jobs) as pool:
        for tag in 'NV':
            old = scores(work, 'strict', tag, 4000)
            new = predict(pool, tag, 30000, 40, legacy, fitted)
            np.testing.assert_allclose(new, old[:80], atol=1e-10, rtol=0)
        print('Strict first 40 pairs per panel reproduced')
        for tag in 'NV':
            y = predict(pool, tag, 80000, 4000, legacy, fitted)
            s, x, m = (y >= [SX, SX, M]).T
            report(tag + ' transfer SX', s | x)
            report(tag + ' transfer M', m)
            for key, sl in [('background', slice(0, None, 2)), ('target', slice(1, None, 2)),
                            ('weak', slice(1, None, 4))]:
                print(key, 'SX 00 01 10 11', *np.bincount(2*s[sl]+x[sl], minlength=4))
        passes = [levels(pool, tag, fitted) for tag in 'NV']
        print('Level test passed in both panels:', all(passes))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions must be enabled')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--work', type=Path, required=True)
    parser.add_argument('--jobs', type=int, default=4)
    parser.add_argument('--masks-only', action='store_true')
    args = parser.parse_args()
    masks(args.work)
    if not args.masks_only:
        audit(args.work, args.jobs)
