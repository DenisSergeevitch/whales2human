"""T-571. Run with input directory and optional --details."""
import sys
from collections import Counter
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd
import rdata

PAIRS = [('241a', '241b'), ('244a', '245a'), ('255b', '255c'), ('259a', '259b')]


class Track:
    def __init__(self, table, name):
        rows = table[table.ind == 'sw19_' + name]
        self.row = rows.index.to_numpy()
        self.t, self.z, self.f, self.b = rows[
            ['datetime', 'depth_first', 'fluken', 'BUZZ_pres']
        ].to_numpy(float, na_value=np.nan).T
        assert len(rows) and (np.diff(self.t) == 60).all()
        self.ok = rows.use.to_numpy(bool) & np.isfinite(self.z)

    def complete(self, start, end):
        return (start >= 0 and end < len(self.t) and self.ok[start:end+1].all()
                and np.isin(self.b[start:end], [0, 1]).all())

    def motion(self, i):
        strokes = self.f[i-5:i]
        return [self.z[i], self.z[i]-self.z[i-1], self.z[i]-self.z[i-5],
                strokes[-1], strokes.mean()]

    def lull(self, j):
        return int(self.b[j-5:j-2].any() and not self.b[j-2:j].any())


def cases(tags, delay, fresh):
    for group, pair in enumerate(PAIRS):
        counts = Counter()
        for name, other in (pair, pair[::-1]):
            b, a = tags[name], tags[other]
            shallow = np.flatnonzero(b.z <= 10)
            for k in np.flatnonzero(b.b == 1):
                counts['marked'] += 1
                i = k + 1
                pos = shallow.searchsorted(i, side='right')
                s = shallow[pos-1] if pos else -1
                if (i-s < 5 or not b.complete(s, i) or b.z[i] < 100
                        or not np.isfinite(b.f[i-5:i]).all()):
                    counts['B'] += 1
                    continue
                j = a.t.searchsorted(b.t[i]-delay, side='right') - 1
                if (not a.complete(j-10, j) or (fresh and b.t[i]-a.t[j] >= delay+60)
                        or not np.isfinite(a.f[j-5:j]).all()):
                    counts['A'] += 1
                    continue
                if pos == len(shallow) or not b.complete(i, shallow[pos]):
                    counts['censored'] += 1
                    continue
                end = shallow[pos]
                y = int(not b.b[i:end].any())
                own = b.motion(i)
                own += [i-s, max(0, -own[1]), b.z[s:i+1].max()-b.z[i],
                        b.b[i-5:k].sum(), b.b[s:i].sum()]
                shared = a.motion(j) + [a.b[j-5:j].sum(), abs(a.z[j]-b.z[i])]
                yield [group, name, b.row[k], b.row[s], a.row[j], b.t[i]-a.t[j],
                       y, *own, *shared, a.lull(j), a.lull(j-5)]
        print(delay, pair, counts)


def predict(x, y, test):
    train = ~test
    sd = x[train].std(axis=0)
    z = (x-x[train].mean(axis=0))/np.where(sd == 0, 1, sd)
    z = np.column_stack((np.ones(len(x)), z))
    w = np.zeros(z.shape[1])
    penalty = np.diag([0] + [1]*(len(w)-1))
    m = z[train]
    assert len(np.unique(y[train])) == 2
    for _ in range(100):
        p = 1/(1+np.exp(-m @ w))
        grad = m.T @ (p-y[train]) + penalty @ w
        if abs(grad).max() < 1e-8:
            return 1/(1+np.exp(-z[test] @ w)), w[-1]
        w -= np.linalg.solve((m.T*(p*(1-p))) @ m + penalty, grad)
    raise ArithmeticError('no convergence')


def score(tags, delay, fresh=True):
    d = pd.DataFrame(cases(tags, delay, fresh), columns=[
        'pair', 'tag', 'mark', 'start', 'Aend', 'lag', 'y',
        *range(17), 'lull', 'old'])
    for g in range(4):
        test = (d.pair == g).to_numpy()
        for key, cols in [('own', list(range(10))), ('shared', list(range(17))),
                          ('cue', [*range(17), 'lull']), ('decoy', [*range(17), 'old'])]:
            p, slope = predict(d[cols].to_numpy(float), d.y.to_numpy(), test)
            d.loc[test, key] = p
            if key == 'cue':
                print(g, 'slope', round(slope, 6))
    print('lag', d.lag.min(), d.lag.max())
    print(d.groupby(['pair', 'lull']).y.agg(['size', 'sum']))
    print('dives', d.groupby('pair').start.nunique().tolist())
    probs = d[['own', 'shared', 'cue', 'decoy']]
    loss = probs.sub(d.y, axis=0)**2
    for y in (0, 1):
        print('errors', y, ((probs[d.y == y] >= .5) != bool(y)).sum().tolist())
    for keep in [d.y >= 0, d[1] > -10]:
        scores = loss[keep].groupby(d.pair).mean()
        gains = scores.shared - scores.cue
        print(keep.sum(), d.y[keep].sum(), scores, scores.mean(), sep='\n')
        print('omit', ((gains.sum()-gains)/3).tolist())
    if fresh and delay == 60:
        for omit in range(4):
            subset = d[d.pair != omit]
            delta = []
            for g in sorted(subset.pair.unique()):
                test = (subset.pair == g).to_numpy()
                losses = []
                for cols in [list(range(17)), [*range(17), 'lull']]:
                    p, _ = predict(subset[cols].to_numpy(float), subset.y.to_numpy(), test)
                    losses.append(np.mean((subset.y.to_numpy()[test]-p)**2))
                delta.append(losses[0]-losses[1])
            print('refit without', omit, np.mean(delta))
    if '--details' in sys.argv:
        print(d.drop(columns=list(range(17))).assign(
            miss=(d.cue >= .5) != d.y).to_csv(index=False))


if __name__ == '__main__':
    path = Path(sys.argv[1])/'Supplementary_data.Rdata'
    assert sha256(path.read_bytes()).hexdigest() == (
        'aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8')
    data = rdata.read_rda(path)
    table = data['mtab'].assign(use=data['fitBool_baseline'])
    tags = {n: Track(table, n) for pair in PAIRS for n in pair}
    print(len(table), sum(len(t.t) for t in tags.values()))
    for delay in (60, 120):
        score(tags, delay)
    print('Allow stale A endpoints')
    for delay in (60, 120):
        score(tags, delay, fresh=False)
