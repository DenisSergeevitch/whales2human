"""T-4992 second independent test range. See variable-plan.md for the two decisions."""
from pathlib import Path
import argparse
from multiprocessing import Pool
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import free_test as ft
import field_features as ff
import variable
import numpy as np

NAMES = ('Wide', 'Mix82', 'Variable')
ARMS = ('free', 'linked', 'double', 'silent')
START = (60000, 64000, 68000, 72000)


def block(task):
    x, tau, alt = ff.data(*task)
    if task[2] >= 90000:
        z = np.column_stack((ff.features(x, tau), variable.extra(x, tau)))
    else:
        z = variable.search(x, tau)
    assert np.array_equal(alt[::2], alt[1::2])
    return z, alt[::2].astype(bool)


def compute(pool, t, arm, i, n):
    tasks = [(t, arm, j) for j in range(i, i+n, 10)]
    rows, flags = zip(*pool.map(block, tasks, chunksize=1))
    return np.concatenate(rows), np.concatenate(flags)


def predict(models, x):
    assert x.shape[1] == 172 and np.isfinite(x).all()
    return np.column_stack([m.predict_proba(z)[:, 1]
                            for m, z in zip(models, (x[:, :82], x))])


def train(get):
    x = np.concatenate([get(t, a, i, 4000)[0] for a, i in zip(ARMS, START) for t in 'NV'])
    assert x.shape == (64000, 172)
    fits = [ft.fit(x[:, :82], True), ft.fit(x, True)]
    limits = []
    for arm in ARMS:
        for t in 'NV':
            s = predict(fits, get(t, arm, 80000, 4000)[0])
            limits.append(np.sort(s[::2], axis=0)[-21])
    return fits, np.max(limits, axis=0)


def panel(t, arm, s, alt, cut):
    n = len(alt)
    assert s.shape == (2*n, 3) and np.isfinite(s).all()
    assert n == (8000 if arm in ARMS else 2000) and alt.dtype == bool
    bg, pos = s[::2], s[1::2]
    neg, hits, wins = bg > cut, pos > cut, pos > bg
    for j, name in enumerate(NAMES):
        print('ROW', t, arm, name, n, neg[:, j].sum(), neg[::2, j].sum(),
              hits[::2, j].sum(), hits[1::2, j].sum(), alt.sum(),
              neg[alt, j].sum(), wins[::2, j].sum(), wins[1::2, j].sum(), flush=True)
    budget = int(neg[:, 2].sum())
    ok = 100*budget <= n and 200*neg[::2, 2].sum() <= n
    bound = np.sort(bg[:, 0])[-budget-1] if budget < n else -np.inf
    f = int((bg[:, 0] > bound).sum())
    h = int((pos[::2, 0] > bound).sum())
    assert f <= budget
    print('RETRO', t, arm, 'Wide', f, h, flush=True)
    return hits[::2], bool(ok)


def test(get, wide, old_cut, fits, thresholds):
    cut = np.r_[old_cut, thresholds]
    for name, value in zip(NAMES, cut):
        print('CUT', name, '%.17g' % value)
    print('ROW panel arm rule pairs FP weak_FP weak_hits strong_hits',
          'replacement_n FP_on_replacement weak_wins strong_wins')
    caps, recovery, timing = [], [], []
    calls = {t: {} for t in 'NV'}
    replacements = {}
    audit_scores = {}
    for arm in ('silent', 'double', 'free', 'linked', 'side', 'same'):
        for t in 'NV':
            x, alt = get(t, arm, 90000, 8000 if arm in ARMS else 2000)
            assert x.shape == (2*len(alt), 398)
            # M + Track + Local occupy columns 0..225. New models see only 226..397.
            s = np.column_stack((wide.predict_proba(x[:, :308])[:, 1],
                                 predict(fits, x[:, 226:])))
            hits, ok = panel(t, arm, s, alt, cut)
            assert np.array_equal(replacements.setdefault(t, alt)[:len(alt)], alt)
            if arm not in ARMS:
                print('STRESS_CAP', t, arm, ok)
                continue
            audit_scores[t, arm] = s
            calls[t][arm] = hits
            caps.append(ok)
            if arm in ('silent', 'double'):
                g, l, n, d, lo, _ = ft.delta(hits[:, 2], hits[:, 0])
                print('GAIN', t, arm, g, l, n, '%.5f %.5f' % (d, lo))
                recovery.append(bool(lo > 0))
    for t, by_arm in calls.items():
        g, l, n, d, lo, hi = ft.delta(by_arm['linked'][:, 2], by_arm['free'][:, 2])
        print('GAP', t, g, l, n, '%.5f %.5f %.5f' % (d, lo, hi))
        timing.append(bool(lo > -2 and hi < 2))
        for j, name in enumerate(NAMES):
            weak = np.column_stack([by_arm[a][:, j] for a in ARMS])
            print('STABLE', t, name, len(weak), weak.all(1).sum(), weak.any(1).sum(),
                  weak.sum(0).min(), weak.sum(0).max())
    assert len(caps) == 8 and len(recovery) == 4 and len(timing) == 2
    print('caps', caps, 'gain', recovery, 'repair', all(caps) and all(recovery))
    print('timing', timing, all(timing))
    # Separate diagnostic added after the initial extreme-condition counts.
    from thresholds import audit
    audit(audit_scores, cut)


def main(jobs):
    with Pool(jobs) as pool:
        def get(t, arm, i, n):
            return compute(pool, t, arm, i, n)
        x = np.concatenate([ff.compute(pool, t, 'free', 0, 6000)[0] for t in 'NV'])
        wide = ft.fit(x, True)
        test(get, wide, .73593730873758989, *train(get))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--jobs', type=int, default=2)
    main(parser.parse_args().jobs)
