"""T-906. Predict crossing the far side of B's recent depth band."""
from collections import Counter
from pathlib import Path
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from repeated_buzz import TEST, fit, load, logistic


def first_end(tag):
    start = np.flatnonzero(tag.use)[0]
    return next((i for i in range(start, len(tag.use)) if not tag.use[i]), len(tag.use))


def cases(tags, offset):
    rows = []
    for pair, names in TEST.items():
        counts = Counter()
        for a, b in (names, names[::-1]):
            A, B = tags[a], tags[b]
            ae, be = first_end(A), first_end(B)
            for i, t in enumerate(B.time):
                j = A.time.searchsorted(t-60-offset, side="right")-1
                if not B.covered(i):
                    counts["B_history"] += 1
                elif not A.covered(j) or t-A.time[j]-offset >= 120:
                    counts["A_clock_history"] += 1
                elif min(A.depth[j], B.depth[i]) < 100:
                    counts["shallow"] += 1
                elif abs(B.depth[i]-A.depth[j]) < 10:
                    counts["close"] += 1
                elif i+1 == len(B.time) or not B.use[i+1] or not np.isfinite(B.depth[i+1]):
                    counts["followup"] += 1
                else:
                    counts["kept"] += 1
                    gap = B.depth[i]-A.depth[j]
                    z = np.sign(gap)*B.depth[i-5:i+2]
                    k = B.time.searchsorted(A.time[j-1]+offset, side="right")-1
                    assert i-4 <= k < i
                    pre = np.sign(gap)*(B.depth[k]-B.depth[k-1])
                    edge = max(z[:-1])
                    last = z[-2]-z[-3]
                    x = B.history(i)+A.history(j, donor=True)
                    x += [gap, edge-z[-2], last, z[-2]-z[0]]
                    rows.append(dict(pair=pair, a=a, b=b, cue=A.row[j-1], row=B.row[i],
                                     hour=int(t//3600), lag=t-A.time[j]-offset,
                                     first=j<ae and i+1<be, outward=last, pre=pre,
                                     buzz=A.buzz[j-1], y=int(z[-1]>=edge+10), x=x))
        assert sum(counts.values()) == sum(len(tags[n].time) for n in names)
        print(pair, counts)
    return pd.DataFrame(rows)


def score(df):
    x = np.stack(df.x)
    for pair in TEST:
        test = (df.pair == pair).to_numpy()
        for key, target in [('s', 'y'), ('u', 'buzz')]:
            model = fit(x[~test], df[target].to_numpy()[~test])
            df.loc[test, key] = model(x[test])
    df['r'] = df.buzz-logistic(df.u)
    df['history'] = logistic(df.s)
    df['updated'] = logistic(df.s+np.log(1.5)*df.r)
    df['base'] = (df.history-df.y)**2
    df['loss'] = (df.updated-df.y)**2
    df['gain'] = df.base-df.loss


def report(label, d):
    m = d.groupby('b')[['base', 'loss', 'gain']].mean()
    rates = [(int(g.y.sum()), len(g)) for _, g in d.groupby('buzz')]
    print(label, len(m), len(d), rates, *m.mean().round(9))


def rotations(d):
    rng = np.random.default_rng(912)
    w = 1/(8*d.groupby('b').row.transform('size'))
    draws = np.zeros(999)
    movable = 0
    for _, g in d.groupby(['b', 'hour']):
        r = g.r.to_numpy()
        if len(g)>1:
            movable += len(g)
        idx = np.arange(len(g))[:, None]-rng.integers(len(g), size=999)
        p = logistic(g.s.to_numpy()[:, None]+np.log(1.5)*r[idx])
        draws += w[g.index].to_numpy() @ (g.base.to_numpy()[:, None]-(p-g.y.to_numpy()[:, None])**2)
    print("movable, mean gain, draws at least observed", movable, draws.mean(),
          sum(draws >= w @ d.gain-1e-12))


if __name__ == '__main__':
    tags = load(Path(sys.argv[1]), True)
    for offset in (0, -20, 20):
        d = cases(tags, offset)
        score(d)
        report(offset, d)
        if offset:
            continue
        print('lag', d.lag.min(), d.lag.max())
        for pair, g in d.groupby('pair'):
            report(pair, g)
            report('omit '+pair, d[d.pair != pair])
        report('first', d[d['first']])
        report('not outward', d[d.outward <= 0])
        report('before cue nonoutward', d[d.pre <= 0])
        report('before cue outward', d[d.pre > 0])
        rotations(d)
        d.drop(columns='x').to_csv(sys.argv[2], index=False)
