"""T-1144. Forecast failure to return to a pre-buzz stroke count."""
from collections import Counter
from pathlib import Path
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from repeated_buzz import TEST, fit, load, logistic
from far_edge import first_end


def decision(A, B, j, i, k):
    if not B.covered(i):
        return 'B_history'
    if not A.covered(j):
        return 'A_history'
    if min(A.depth[j], B.depth[i]) < 100:
        return 'depth'
    ref = B.strokes[k-3:k]
    if k < 3 or not B.use[k-3:k].all() or not np.isfinite(ref).all():
        return 'reference'
    m = np.median(ref)
    d = B.strokes[i-1]-m
    if abs(d) < 3:
        return 'small_change'
    x = B.history(i)+A.history(j, donor=True)
    x += [B.depth[i]-A.depth[j], m, d, abs(d), np.ptp(ref), B.strokes[i-2]-m, A.buzz[j-2]]
    return dict(x=x, buzz=A.buzz[j-1], median=m, pre=abs(ref[-1]-m)>=3)


def cases(tags, offset):
    rows = []
    for pair, names in TEST.items():
        count = Counter()
        for a, b in (names, names[::-1]):
            A, B = tags[a], tags[b]
            ae, be = first_end(A), first_end(B)
            for i, t in enumerate(B.time):
                j = A.time.searchsorted(t-60-offset, side='right')-1
                if j < 1 or t-A.time[j]-offset >= 120:
                    count['clock'] += 1
                    continue
                k = B.time.searchsorted(A.time[j-1]+offset, side='right')-1
                r = decision(A, B, j, i, k)
                if isinstance(r, str):
                    count[r] += 1
                    continue
                # Remove all future strokes and acoustic marks before rescoring.
                if not offset:
                    for tag, end in ((A, j), (B, i)):
                        for v in (tag.strokes, tag.buzz):
                            saved = v[end:].copy()
                            v[end:] = np.nan
                            try:
                                assert r == decision(A, B, j, i, k)
                            finally:
                                v[end:] = saved
                if not np.isfinite(B.strokes[i]):
                    count['missing_'+str(int(r['buzz']))] += 1
                    continue
                count['kept'] += 1
                rows.append(dict(**r, pair=pair, b=b, row=B.row[i], cue=A.row[j-1],
                                 lag=t-A.time[j]-offset, hour=int(t//3600),
                                 first=i<be and j<ae, y=int(abs(B.strokes[i]-r['median'])>1)))
        assert sum(count.values()) == sum(len(tags[n].time) for n in names)
        print(offset, pair, count)
    return pd.DataFrame(rows)


def score(d):
    x = np.stack(d.x)
    for pair in TEST:
        test = (d.pair == pair).to_numpy()
        for col, target in [('s','y'), ('u','buzz')]:
            d.loc[test,col] = fit(x[~test], d[target].to_numpy()[~test])(x[test])
    d['r'] = d.buzz-logistic(d.u)
    d['base'] = logistic(d.s)
    d['update'] = logistic(d.s+np.log(1.5)*d.r)
    d['loss'] = (d.y-d.base)**2
    d['new'] = (d.y-d['update'])**2
    d['gain'] = d.loss-d.new


def report(label, d):
    rates = [(int(g.y.sum()),len(g)) for _,g in d.groupby('buzz')]
    print(label, rates, *d.groupby('pair')[['loss','new','gain']].mean().mean().round(9))


def rotate(d):
    rng = np.random.default_rng(913)
    draws = np.zeros(999)
    w = 1/(4*d.groupby('pair').row.transform('size'))
    for _, g in d.groupby(['b','hour']):
        idx = np.arange(len(g))[:,None]-rng.integers(len(g),size=999)
        p = logistic(g.s.to_numpy()[:,None]+np.log(1.5)*g.r.to_numpy()[idx])
        draws += w[g.index].to_numpy() @ (g.loss.to_numpy()[:,None]-(p-g.y.to_numpy()[:,None])**2)
    print('rotation mean, p95, >= observed', draws.mean(), np.quantile(draws,.95),
          sum(draws >= w @ d.gain-1e-12))


if __name__ == '__main__':
    tags = load(Path(sys.argv[1]), True)
    for tag in tags.values():
        tag.strokes, tag.buzz = tag.strokes.copy(), tag.buzz.copy()
    for offset in (0,-20,20):
        d = cases(tags, offset)
        score(d)
        report(offset, d)
        if not offset:
            nominal = d.set_index('row')
            print('lag', d.lag.min(), d.lag.max())
            for pair, g in d.groupby('pair'):
                report(pair, g)
                report('omit '+pair, d[d.pair != pair])
            report('first', d[d['first']])
            report('pre', d[d.pre])
            report('no pre', d[~d.pre])
            rotate(d)
            d.drop(columns='x').to_csv(sys.argv[2], index=False)
        else:
            shared = nominal.join(d.set_index('row').add_suffix('_shift'), how='inner')
            print('shared, different cue row, different outcome, different class at .5',
                  len(shared), sum(shared.cue != shared.cue_shift), sum(shared.y != shared.y_shift),
                  sum((shared['update'] >= .5) != (shared.update_shift >= .5)))
