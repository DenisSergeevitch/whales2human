"""Fit once on earlier tags. Evaluate starts with a pause on both sides of the comparison."""
import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier

SHORT = set('sw17_186a sw19_241b sw19_245a sw19_248a sw19_259b'.split())
CUTS = [200, 500, 1000, 2001]
EDGES = np.array([-30, -10, -3, 0, 3, 10])*1000


def features(ts, s):
    ms = s*1000
    bin_id = np.searchsorted(CUTS, np.diff(ts, prepend=-100000), side='right')
    bounds = ms[:, None]+EDGES
    counts = [np.diff(np.searchsorted(ts[bin_id == i], bounds), axis=1)
              for i in range(5)]
    loc = np.searchsorted(ts, ms)
    extended = np.r_[-10000, ts, (ms[-1]+10000)]
    return np.column_stack([np.stack(counts, axis=2).reshape(len(s), 25),
                            np.minimum(10000, ms-extended[loc]),
                            np.minimum(10000, extended[loc+1]-ms)]).astype(np.int32)


def overlap(rc, ts):
    return max(rc[0][0], ts[0])+120000, min(rc[-1][1], ts[-1])-120000


def train(tags, labels, clicks):
    x, y = [], []
    for k in tags:
        rc = labels[k]
        lo, hi = overlap(rc, clicks[k])
        s = 2*np.arange((lo+1999)//2000, hi//2000+1)
        if not len(s):
            print('empty training overlap', k)
            continue
        x.append(features(clicks[k], s))
        edges = np.asarray(rc).reshape(-1)
        y.append(np.searchsorted(edges, s*1000, side='right') % 2)
    target = np.concatenate(y)
    print('training tags, dates, seconds, positives', len(x), len({k[:-1] for k in tags}),
          len(target), target.sum())
    print('training', *tags)
    model = HistGradientBoostingClassifier(
        loss='log_loss', learning_rate=.1, max_iter=80, max_leaf_nodes=15,
        min_samples_leaf=40, l2_regularization=1, early_stopping=False, random_state=0)
    return model.fit(np.vstack(x), target)


def runs(mask):
    change = np.diff(np.r_[0, mask, 0])
    return np.flatnonzero(change == 1), np.flatnonzero(change == -1)


def learned(mask):
    state = mask.copy()
    i, j = runs(~state)
    small = (i > 0) & (j < len(state)) & (j-i <= 2)
    state[i[small]] = state[j[small]-1] = True
    i, j = runs(state)
    return [(int(a)*1000, int(b)*1000) for a, b in zip(i, j) if b-a >= 4]


def rigid(ts):
    d = np.diff(ts)
    i, j = runs((d >= 200) & (d <= 2000))
    return [(int(ts[a]), int(ts[b])) for a, b in zip(i, j) if b-a >= 4]


def starts(spans, lo, hi):
    return np.array([a for (_, e), (a, _) in zip(spans, spans[1:])
                     if lo <= a <= hi and 20000 <= a-e <= 120000], dtype=np.int64)


def hits(a, b, tol=2000):
    left, right = np.searchsorted(b, [a-tol, a+tol+1])
    assert np.all(right-left <= 1)
    return int(sum(right-left))


def count(rc, pred, overlap_ms):
    a, b = [starts(seq, *overlap_ms) for seq in (rc, pred)]
    assert hits(a, b) == hits(b, a)
    return np.array([len(a), len(b), hits(a, b, 1000), hits(a, b),
                     hits(a, b, 5000), hits(a, b+10000)])


def measure(tags, labels, clicks, spans):
    days = sorted({k[:-1] for k in tags})
    print('test', *tags)
    print('empty test overlap', *(k for k in tags
                                    if np.diff(overlap(labels[k], clicks[k]))[0] < 0))
    totals = {m: {k: count(labels[k], seq[k], overlap(labels[k], clicks[k]))
                  for k in tags} for m, seq in spans.items()}

    def ratio(a, b):
        return a/b if b else float('nan')

    def report(name, subset):
        f = {}
        for m in totals:
            sums = sum((totals[m][k] for k in subset), np.zeros(6, dtype=int))
            a, b, _, n, _, shifted = map(int, sums)
            r, p = ratio(n, a), ratio(n, b)
            f[m] = ratio(2*n, a+b)
            print(name, m, *sums, f'{r:.5f} {p:.5f} {f[m]:.5f}')
            if m == 'learned':
                ok = r >= .8 and p >= .8 and n > shifted
        return ok, f['learned']-f['rigid']

    print('panel method reference detected hit1 hit2 hit5 shift10 recall precision F1')
    for day in days:
        report(day, [k for k in tags if k[:-1] == day])
    passed, delta = report('pooled', tags)
    report('without_short', [k for k in tags if k not in SHORT])
    for day in days:
        passed &= report('drop_'+day, [k for k in tags if k[:-1] != day])[0]
    print('pooled F1 change', f'{delta:+.6f}', 'candidate', bool(passed and delta >= .05))
