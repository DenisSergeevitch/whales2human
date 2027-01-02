"""One conditional risk estimate per target, never one per directed edge."""
import csv
import hashlib
from collections import defaultdict
from pathlib import Path
import random
import numpy as np

FILE = Path(__file__).resolve().parents[1] / 'norway-beat/pace-rows.csv'
DIGEST = '7bffbe46057e224145a7300aa1777419e76fe76b92bcf8f8eb1295f9471aab81'


def load():
    assert hashlib.sha256(FILE.read_bytes()).hexdigest() == DIGEST
    targets, edges = {}, defaultdict(dict)
    with FILE.open() as f:
        for row in csv.DictReader(f):
            k = row['encounter'], int(row['bin']), int(row['track_b'])
            a = int(row['track_a'])
            value = tuple(float(row[c]) for c in ('b_pace', 'db_prev', 'db_next'))
            assert targets.setdefault(k, value) == value
            assert a != k[-1] and a not in edges[k]
            edges[k][a] = float(row['a_pace']), float(row['da_prev'])
    assert sum(map(len, edges.values())) == 4774
    return targets, edges


def design(targets, edges, lag):
    keys, rows, labels = [], [], []
    for k in sorted(targets):
        d, t, b = k
        future = d, t + lag, b
        if future not in targets:
            continue
        p, delta, _ = targets[k]
        pairs = list(edges[k].values())
        keys.append(k)
        rows.append([1., p, delta, abs(delta), len(pairs),
                     sum(a for a, _ in pairs) / len(pairs),
                     max(abs(da) for _, da in pairs)])
        labels.append(abs(targets[future][2]) >= .1)
    return keys, np.array(rows), np.array(labels, float)


def fit(x, y, days):
    coeff = {}
    prob = np.empty_like(y)
    for d in np.unique(days):
        test = days == d
        coef = np.linalg.lstsq(x[~test], y[~test], rcond=None)[0]
        coeff[d] = coef[-1]
        prob[test] = np.clip(x[test] @ coef, 0, 1)
    return prob, coeff


def rel(a, b):
    return 100 * (1 - b.mean() / a.mean())


def summary(keys, x, y, main=True):
    days = np.array([d for d, _, _ in keys])
    own = fit(x[:, :4], y, days)[0]
    base = fit(x[:, :6], y, days)[0]
    add, coef = fit(x, y, days)
    ob, cb, ab = [(p-y)**2 for p in (own, base, add)]
    print('date decisions breaks B control cue rel_gain_pct slope worst_bin,B,y,base,cue')
    enough, wins = 0, 0
    for d in np.unique(days):
        m = days == d
        i = np.argmax(np.where(m, ab-cb, -np.inf))
        gain = rel(cb[m], ab[m])
        print(d, m.sum(), int(y[m].sum()), *(f'{v[m].mean():.8f}' for v in (ob, cb, ab)),
              f'{gain:+.5f} {coef[d]:+.5f}',
              f'{keys[i][1]},{keys[i][2]},{int(y[i])},{base[i]:.6f},{add[i]:.6f}')
        enough += int(m.sum() >= 30 and np.ptp(y[m]) > 0)
        wins += int(gain > 0 and coef[d] > 0)
    print('pooled', len(y), int(y.sum()), *(f'{v.mean():.8f}' for v in (ob, cb, ab)),
          f'{rel(cb,ab):+.5f} vs_B_pct={rel(ob,ab):+.5f} support={enough} wins_with_positive_slope={wins}')
    if not main:
        return
    for d in np.unique(days):
        keep = days != d
        c, a = [(fit(x[keep, :n], y[keep], days[keep])[0]-y[keep])**2 for n in (6, 7)]
        print('without', d, keep.sum(), f'{c.mean():.8f} {a.mean():.8f} {rel(c,a):+.5f}')
    blocks = defaultdict(list)
    for i, d in enumerate(days):
        blocks[d, int(x[i, 4])].append(i)
    rng = random.Random(29122026)
    gains = []
    for _ in range(999):
        z = x.copy()
        for _, idx in sorted(blocks.items()):
            if len(idx) > 1:
                z[idx, -1] = np.roll(x[idx, -1], rng.randrange(1, len(idx)))
        gains.append(rel(cb, (fit(z, y, days)[0]-y)**2))
    print('rotations lower/equal/higher', sum(g < rel(cb, ab) for g in gains),
          sum(g == rel(cb, ab) for g in gains), sum(g > rel(cb, ab) for g in gains),
          'gain_pct p05/50/95', *(f'{g:+.5f}' for g in np.percentile(gains, [5, 50, 95])))


if __name__ == '__main__':
    data = load()
    for lag in range(3):
        print('outcome row t +', lag)
        summary(*design(*data, lag), main=lag == 0)
