"""One-minute stroke highs after a new feeding buzz on another tag (S160W)."""
import argparse
from collections import Counter
from hashlib import sha256
from itertools import product
from pathlib import Path

import numpy as np
import pandas as pd
import rdata

PAIRS = [('241a', '241b'), ('244a', '245a'), ('255b', '255c'), ('259a', '259b')]
DIGEST = 'aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8'


def read(path):
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError('Expected S160W Supplementary_data.Rdata')
    data = rdata.read_rda(path)
    m = data['mtab']
    m['use'] = np.asarray(data['fitBool_baseline'], dtype=bool)
    return m


class Tag:
    def __init__(self, rows):
        self.row = rows.index.to_numpy()
        fields = ['datetime', 'depth_first', 'fluken', 'BUZZ_pres']
        self.t, self.z, self.s, self.u = rows[fields].to_numpy(float, na_value=np.nan).T
        assert len(rows) > 5 and (np.diff(self.t) == 60).all()
        assert set(self.u[np.isfinite(self.u)]) <= {0, 1}
        self.ok = rows.use.to_numpy() & np.isfinite(self.z)
        self.complete = self.ok & np.isfinite(self.s) & np.isfinite(self.u)

    def covered(self, i):
        return i >= 5 and self.ok[i] and self.complete[i-5:i].all()

    def movement(self, i):
        s = self.s[i-5:i]
        return [*s, max(s[-3:]), self.z[i], *np.diff(self.z[i-2:i+1]),
                self.z[i] - self.z[i-5]]

    def high(self, i):
        return int(self.s[i] > max(self.s[i-3:i]))


def select(m, offset, groups=PAIRS, stops=None, prefix='sw19_'):
    cases = []
    for pair in groups:
        stop = (stops or {}).get(pair[0][:3], np.inf)
        count = Counter()
        for a, b in zip(pair, pair[1:] + pair[:1]):
            A, B = (Tag(m[m.ind == prefix + name]) for name in (a, b))
            for i, t in enumerate(B.t):
                if t + 60 > stop:
                    count['past cutoff'] += 1
                    continue
                if not B.covered(i):
                    count['B history'] += 1
                    continue
                if B.z[i] < 100:
                    count['shallow'] += 1
                    continue
                j = A.t.searchsorted(t - 30 - offset, side='right') - 1
                lag = t - A.t[j] - offset
                if not A.covered(j) or not 30 <= lag < 90:
                    count['A alignment/history'] += 1
                    continue
                if A.u[j-3:j-1].any():
                    count['recent A buzz'] += 1
                    continue
                if not np.isfinite(B.s[i]):
                    count['no target'] += 1
                    continue
                count['scored'] += 1
                gap = A.z[j] - B.z[i]
                h = B.movement(i) + [B.u[i-1], B.u[i-5:i].mean()]
                c = h + A.movement(j) + [*A.u[j-5:j-3], gap, abs(gap), lag]
                # k is the start of the last complete pre-cue B minute.
                k = B.t.searchsorted(A.t[j-1] + offset, side='right') - 2
                pre = B.high(k) if k >= 3 and B.complete[k-3:k+1].all() else np.nan
                cases.append(dict(pair=pair[0][:3], A=a, B=b, ar=A.row[j-1], br=B.row[i],
                                  hour=int(t // 3600), lag=round(lag, 3), cue=int(A.u[j-1]),
                                  flat=int(B.s[i-1] <= B.s[i-2]), pre=pre, y=B.high(i), x=c))
        if not offset:
            print(pair, sum(count.values()), dict(count))
    return pd.DataFrame(cases)


def logits(x, target, train):
    """Newton fit on training pairs. The intercept has no penalty."""
    mu, sd = x[train].mean(axis=0), x[train].std(axis=0)
    design = np.column_stack((np.ones(len(x)), (x - mu) / np.where(sd > 0, sd, 1)))
    z, y = design[train], target[train]
    penalty = np.diag([0.] + [10.] * x.shape[1])
    w = np.zeros(z.shape[1])
    for _ in range(60):
        p = 1 / (1 + np.exp(-z @ w))
        g = z.T @ (p - y) + penalty @ w
        if np.max(abs(g)) < 1e-8:
            return design[~train] @ w
        w -= np.linalg.solve((z.T * (p * (1 - p))) @ z + penalty, g)
    raise RuntimeError('Fit did not converge')


def predict(raw, *, lag=True, training=None):
    if training is None:
        d = raw.copy()
        folds = [(d.pair != pair).to_numpy() for pair in d.pair.unique()]
    else:
        d = pd.concat([training, raw], ignore_index=True)
        folds = [np.arange(len(d)) < len(training)]
    x = np.stack(d.pop('x'))
    if not lag:
        x = x[:, :-1]
    y = d.y.to_numpy()
    for train in folds:
        d.loc[~train, 'H'] = logits(x[:, :12], y, train)
        d.loc[~train, 'C'] = logits(x, y, train)
        d.loc[~train, 'q'] = 1 / (1 + np.exp(-logits(x, d.cue.to_numpy(), train)))
    if training is not None:
        d = d.iloc[len(training):].copy()
        y = d.y.to_numpy()
    d['r'] = d.cue - d.q
    d['F'] = d.C + np.log(1.5) * d.r
    d['opposite'] = d.C - np.log(1.5) * d.r
    d['slope'] = (1 / (1 + np.exp(-d.C)) - y) * d.r
    for name in ['H', 'C', 'F', 'opposite']:
        d['loss_' + name] = np.logaddexp(0, d[name]) - y * d[name]
        d['p_' + name] = 1 / (1 + np.exp(-d[name]))
    d['gain'] = d.loss_C - d.loss_F
    return d


def summarize(d):
    print(d.groupby(['pair', 'cue'])[['y', 'pre']].agg(['sum', 'count']).to_string())
    print(d.groupby('cue')[['y', 'pre']].agg(['sum', 'count']).to_string())
    scores = d.groupby('pair')[['loss_H', 'loss_C', 'loss_F', 'loss_opposite',
                                'gain', 'slope']].mean()
    print(scores.to_string(float_format='%.8f'), '\nmean', scores.mean().round(8).to_dict())
    print('improved', sum(d.gain > 0), 'worsened', sum(d.gain < 0))
    print('errors at 0.5', {s: int(((d['p_' + s] >= .5) != d.y).sum()) for s in 'HCF'})
    return scores.gain


def controls(d, gains):
    print('omit one (fixed fits)', ((gains.sum() - gains) / (len(gains)-1)).to_dict())
    means = [np.mean(p) for p in product(gains, repeat=len(gains))]
    print('pair resampling', np.quantile(means, [.025, .975]))
    rotations(d, gains)
    print('last count did not rise')
    summarize(d[d.flat == 1])


def rotations(d, gains):
    rng = np.random.default_rng(241)
    null = np.zeros(1999)
    movable = mixed = 0
    for _, g in d.groupby(['B', 'hour']):
        n = len(g)
        movable += n * (n > 1)
        mixed += n * (g.cue.nunique() > 1)
        # One circular shift per block per draw, including identity.
        idx = (np.arange(n) - rng.integers(n, size=(len(null), 1))) % n
        f = g.C.to_numpy() + np.log(1.5) * g.r.to_numpy()[idx]
        saving = g.loss_C.to_numpy() - np.logaddexp(0, f) + g.y.to_numpy() * f
        null += saving.sum(axis=1) / (len(gains) * (d.pair == g.pair.iloc[0]).sum())
    print('movable, mixed, shifts >= observed, limits', movable, mixed,
          sum(null >= gains.mean()), np.quantile(null, [.025, .975]))
    parts = d.groupby(['pair', 'cue']).gain.sum().unstack()
    print('contributions by cue', parts.div(d.groupby('pair').size(), axis=0).to_string())
    print('direction totals', d.groupby(['pair', 'B']).gain.sum().to_string())


def sensitivity(primary, shifted):
    common = primary.merge(shifted, on=['pair', 'br'], validate='one_to_one')
    same = common[common.ar_x == common.ar_y]
    print('common B, same A, cue flips', len(common), len(same),
          sum(common.cue_x != common.cue_y))
    print('same rows, original vs shifted gains',
          same.groupby('pair')[['gain_x', 'gain_y']].mean().to_string())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file', type=Path)
    parser.add_argument('--cases', action='store_true')
    args = parser.parse_args()
    table = read(args.file)
    for shift in (0, -20, 20):
        print('A clock shift', shift)
        rows = select(table, shift)
        frame = predict(rows)
        gains = summarize(frame)
        if not shift:
            raw, primary = rows, frame
            controls(frame, gains)
            if args.cases:
                columns = 'pair A B ar br lag cue pre flat y p_H p_C q p_F gain'.split()
                print(frame[columns].to_csv(index=False, float_format='%.9f'), end='')
                print('End cases')
        else:
            sensitivity(primary, frame)
        ablation = predict(rows, lag=False)
        scores = ablation.groupby('pair')[['loss_C', 'loss_F', 'gain']].mean()
        print('without lag', shift, scores.mean().to_dict(), scores.gain.to_dict())
    for omit in raw.pair.unique():
        reduced = predict(raw[raw.pair != omit].copy())
        print('refit without', omit, reduced.groupby('pair').gain.mean().mean())
