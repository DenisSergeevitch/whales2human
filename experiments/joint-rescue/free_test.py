"""Reproduce the two conditional comparisons in free-plan.md."""
import argparse
from multiprocessing import Pool
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import field_features as ff
import numpy as np
from scipy.stats import beta
from sklearn.ensemble import HistGradientBoostingClassifier as HGB

NAMES = ('Track', 'Refit', 'Wide', 'Last82')
SLICES = (slice(206), slice(206), slice(308), slice(226, 308))
ARMS = ('free', 'linked')
STRESS = ('side', 'same', 'double', 'silent')


def fit(x, weighted):
    model = HGB(learning_rate=.08, max_iter=105, max_leaf_nodes=12,
                min_samples_leaf=55, l2_regularization=1., early_stopping=False,
                random_state=20261229)
    y = np.arange(len(x)) % 2
    w = np.tile([1., 1., 1., .05], len(x)//4) if weighted else None
    return model.fit(x, y, sample_weight=w)


def scores(models, x):
    s = np.column_stack([m.predict_proba(x[:, cols])[:, 1]
                         for m, cols in zip(models, SLICES)])
    assert s.shape == (len(x), 4) and np.isfinite(s).all()
    return s


def train(get):
    old = np.concatenate([get(t, 'old', i, n)[0][:, :206] for t in 'NV'
                          for i, n in [(0, 1250), (5000, 3000)]])
    new = np.concatenate([get(t, 'free', 0, 6000)[0] for t in 'NV'])
    assert old.shape == (17000, 206) and new.shape == (24000, 308)
    models = [fit(old, False)] + [fit(new[:, cols], True) for cols in SLICES[1:]]
    thresholds = []
    for arm in ARMS:
        for t in 'NV':
            s = scores(models, get(t, arm, 20000, 4000)[0])
            thresholds.append(np.sort(s[::2], axis=0)[-21])
    cut = np.max(thresholds, axis=0)
    cut[0] = ff.track.CUT[1]  # The old Track has no recalibration.
    for name, threshold in zip(NAMES, cut):
        print('CUT', name, '%.17g' % threshold, flush=True)
    return models, cut


def delta(a, b):
    # Strictly paired. No assumption of independence between arms.
    n = len(a)
    win = int((a & ~b).sum())
    loss = int((~a & b).sum())
    assert win-loss == a.sum()-b.sum()
    q = .05/8
    low = lambda k: beta.ppf(q, k, n-k+1) if k else 0.
    high = lambda k: beta.isf(q, k+1, n-k) if k < n else 1.
    return (win, loss, n, 100*(win-loss)/n,
            100*(low(win)-high(loss)), 100*(high(win)-low(loss)))


def panel(tag, arm, s, alt, cut):
    bg, pos = s[::2], s[1::2]
    n = len(bg)
    assert n == len(alt) and alt.dtype == bool
    neg, hits = bg > cut, pos > cut
    wins = pos > bg
    for j, name in enumerate(NAMES):
        print('ROW', tag, arm, name, n, neg[:, j].sum(), neg[::2, j].sum(),
              hits[::2, j].sum(), hits[1::2, j].sum(), alt.sum(),
              neg[alt, j].sum(), wins[::2, j].sum(), wins[1::2, j].sum())
    ok = 100*neg[:, 2].sum() <= n and 200*neg[::2, 2].sum() <= n
    if arm not in ARMS:
        print('STRESS_CAP', tag, arm, bool(ok))
        return
    wide, refit = hits[::2, 2], hits[::2, 1]
    g, l, m, d, lo, _ = delta(wide, refit)
    print('GAIN', tag, arm, g, l, m, '%.5f %.5f' % (d, lo))
    # Best strict threshold on Refit within Wide's realized overall FP budget.
    budget = int(neg[:, 2].sum())
    bound = np.sort(bg[:, 1])[-budget-1] if budget < n else -np.inf
    f = int((bg[:, 1] > bound).sum())
    h = int((pos[::2, 1] > bound).sum())
    assert f <= budget
    print('RETRO', tag, arm, 'Refit', f, h, flush=True)
    return wide, bool(ok and lo > 0)


def test(get, models, cut):
    print('ROW panel arm rule pairs FP weak_FP weak_hits strong_hits',
          'replacement_n FP_on_replacement weak_wins strong_wins')
    operational, timing = [], []
    for t in 'NV':
        decisions, flags = [], []
        for arm in ARMS:
            x, alt = get(t, arm, 40000, 10000)
            calls, ok = panel(t, arm, scores(models, x), alt, cut)
            decisions.append(calls)
            flags.append(alt)
            operational.append(ok)
        assert np.array_equal(*flags)
        g, l, m, d, lo, hi = delta(decisions[1], decisions[0])
        print('GAP', t, g, l, m, '%.5f %.5f %.5f' % (d, lo, hi), flush=True)
        timing.append(bool(lo > -2 and hi < 2))
    print('operational', operational, all(operational))
    print('timing', timing, all(timing))
    for arm in STRESS:
        for t in 'NV':
            x, alt = get(t, arm, 40000, 2000)
            panel(t, arm, scores(models, x), alt, cut)


def main(jobs):
    with Pool(jobs) as pool:
        def get(t, arm, i, n):
            return ff.compute(pool, t, arm, i, n)
        test(get, *train(get))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--jobs', type=int, default=2)
    main(parser.parse_args().jobs)
