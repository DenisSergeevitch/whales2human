"""Fixed operating rules, stratified paired resampling and the post hoc cutoff sweep."""
import json

import numpy as np
from scipy.stats import beta

ALPHA = .05 / 8


def lower(x, n):
    return float(beta.ppf(ALPHA, x, n - x + 1)) if x else 0.


def upper(x, n):
    return float(beta.ppf(1 - ALPHA, x + 1, n - x)) if x < n else 1.


def counts(old, new):
    """Rows are background and target, in alternating order."""
    bg, signal = new[::2], new[1::2]
    return dict(each=len(bg), old_fp=int(old[::2].sum()), old_tp=int(old[1::2].sum()),
                fp=int(bg.sum()), tp=int(signal.sum()),
                gained=int((signal & ~old[1::2]).sum()), lost=int((~signal & old[1::2]).sum()))


def baseline(scores):
    return scores[:, :2].max(axis=1) >= .5


def by_level(before, after):
    return {'weak': counts(before.reshape(-1, 4)[:, :2].ravel(),
                           after.reshape(-1, 4)[:, :2].ravel()),
            'strong': counts(before.reshape(-1, 4)[:, 2:].ravel(),
                             after.reshape(-1, 4)[:, 2:].ravel()),
            'total': counts(before, after)}


def fixed(scores, additive):
    """Use exact one-sided bounds within each level, then average the two limits."""
    old = baseline(scores)
    hit = scores[:, 2] >= .93
    rows = by_level(old, old | hit if additive else hit)
    lo, hi = ('lower_gain', 'upper_added_fp') if additive else ('lower_tp', 'upper_fp')
    for key in ('weak', 'strong'):
        r = rows[key]
        r[lo] = lower(r['gained'] if additive else r['tp'], r['each'])
        r[hi] = upper(r['fp'] - r['old_fp'] if additive else r['fp'], r['each'])
    total = rows['total']
    for k in (lo, hi):
        total[k] = (rows['weak'][k] + rows['strong'][k]) / 2
    if additive:
        x = total['gained']
        y = total['fp'] - total['old_fp']
        assert total['lost'] == 0
        total.update(extra_recall=x / total['each'], extra_false=y / total['each'],
                     extra_precision_1pct=x / (x + 99 * y) if x + y else None)
        rows['passes'] = total[lo] > .02 and rows['weak'][lo] > 0 and total[hi] < .01
    else:
        rows['passes'] = total[hi] < .01 and rows['weak'][lo] > .5
    return rows


def frontier(scores):
    """Enumerate all attainable decisions for M >= t on the strict test, ties intact."""
    m = scores[:, 2]
    cutoffs = np.r_[np.unique(m), np.inf]
    bg = np.sort(m[::2])
    weak = np.sort(m[1::4])
    fp = len(bg) - np.searchsorted(bg, cutoffs)
    tp = len(weak) - np.searchsorted(weak, cutoffs)
    return dict(threshold_options=len(cutoffs), weak_total=len(weak), background_total=len(bg),
                max_weak_with_at_most_40_fp=int(tp[fp <= 40].max()),
                minimum_fp_at_1000_or_more_weak=int(fp[tp >= 1000].min()),
                possible=bool(np.any((fp <= 40) & (tp >= 1000))))


def angle(scores):
    rows = {}
    for key, a in zip(('opposite', '90', '45'), scores):
        old = baseline(a)
        r = counts(old, old | (a[:, 2] >= .93))
        r['added_fp'] = r['fp'] - r['old_fp']
        r['fp_increment_below_one_point'] = r['added_fp'] < 10
        rows[key] = r
    return rows


def neighbor(scores):
    """Keep S calls and reallocate X-only calls, preserving the total positive count."""
    s = scores[:, 0] >= .5
    old = baseline(scores)
    z = np.flatnonzero(~s)
    lottery = np.random.default_rng(625713).random(len(z))
    rows = {}
    for name, column in (('R', 2), ('M', 3)):
        order = z[np.lexsort((lottery, -scores[z, column]))]
        new = s.copy()
        new[order[:old[z].sum()]] = True
        assert new.sum() == old.sum()
        rows[name] = by_level(old, new)
        if name == 'M':
            m_order = order

    # Resample intact background/target pairs within the two intensity strata.
    # The quota also changes with each resample. Weight tied copies together.
    pair = m_order // 2
    weak = pair % 2 == 0
    signal = m_order % 2
    base = old[m_order].astype(int)
    rng = np.random.default_rng(918423)
    stats = np.empty((5000, 2))
    for i in range(len(stats)):
        draw = 2 * rng.integers(0, 1500, (2, 1500)) + np.arange(2)[:, None]
        w = np.bincount(draw.ravel(), minlength=3000)[pair]
        quota = w @ base
        accepted = np.minimum(w, np.maximum(0, quota - np.cumsum(w) + w))
        delta = (accepted - base * w) * signal
        stats[i] = delta.sum() / 3000, delta[weak].sum() / 1500
    bounds = np.quantile(stats, .0125, axis=0)
    rows.update(lower_all=float(bounds[0]), lower_weak=float(bounds[1]),
                passes=bool(np.all(bounds > 0) and np.all(np.ptp(stats, axis=0) > 0)))
    return rows


def evaluate(work):
    results = {}
    for tag in 'NV':
        def load(name, shape):
            scores = np.load(work / f'{name}_{tag}.npy', allow_pickle=False)
            assert scores.shape == shape and np.all((scores >= 0) & (scores <= 1))
            return scores

        strict = load('strict', (8000, 3))
        results[tag] = dict(add=fixed(load('add', (10000, 3)), True),
                            strict=fixed(strict, False), frontier=frontier(strict),
                            angle=angle(load('angle', (3, 2000, 3))),
                            neighbor=neighbor(load('neighbor', (6000, 4))))
    (work / 'results.json').write_text(json.dumps(results, indent=2, allow_nan=False) + '\n')
    print('Wrote', work / 'results.json', flush=True)
