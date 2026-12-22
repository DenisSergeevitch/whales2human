"""T-1153. Forecast the middle depth residual on later tag pairs."""
from collections import Counter
from pathlib import Path
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pace_transfer import PAIRS, S, BIN, BLOCK, read, shared, ridge

TEST = ('sw18_140', 'sw21_215')
SKIP = ('sw15_091', 'sw19_241')


def window(tag, start):
    t, z, loc = tag
    lo, hi = t.searchsorted([start, start+BIN])
    if hi-lo < 6:
        return None
    u, d = t[lo:hi], z[lo:hi]
    g = np.diff(u)/S
    span = u[-1]-u[0]
    if span < 6*S or min(g)<.25 or max(g)>1.5 or not np.isfinite(d).all():
        return None
    mid = np.argmin(abs(2*u-u[0]-u[-1]))
    error = d[mid]-d[0]-(d[-1]-d[0])*(u[mid]-u[0])/span
    return [d[-1], (d[-1]-d[0])*S/span, np.log1p(abs(error)),
            len(u), span/S, np.log(np.median(g)), np.std(np.log(g))]


def history(tag, start):
    bins = [window(tag, start+i*BIN) for i in range(3)]
    if None in bins:
        return None
    t, _, loc = tag
    lo, hi = t.searchsorted([start, start+3*BIN])
    return np.array(bins), t[lo:hi], loc[hi-1]


def sample(data, shift):
    rows = []
    for day, pairs in PAIRS.items():
        if day in SKIP:
            continue
        counts = Counter()
        for pair, off in pairs.items():
            a = data[day+pair[0]]
            t, z, loc = data[day+pair[1]]
            b = t+off*(S//100)+shift*S, z, loc
            left = int(max(a[0][0], b[0][0])//BLOCK)*BLOCK
            right = int(min(a[0][-1], b[0][-1]))
            for start in range(left, right+1, BLOCK):
                ha, hb = history(a,start), history(b,start)
                if ha is None or hb is None:
                    counts['history'] += 2
                    continue
                peak, n = shared(ha[1], hb[1])
                if peak>=4 and 5*peak>=n:
                    counts['shared'] += 2
                    continue
                if shift == 0:
                    for tag, h in ((a,ha),(b,hb)):
                        end = tag[0].searchsorted(start+3*BIN)
                        cut = history(tuple(v[:end] for v in tag),start)
                        assert all(np.array_equal(x,y) for x,y in zip(h,cut))
                for order, A, B, tag in ((pair,ha,hb,b),(pair[::-1],hb,ha,a)):
                    x, y = A[0], B[0]
                    features = np.r_[x[:,:6].ravel(), y.ravel(), x[0,6]]
                    future = window(tag,start+3*BIN)
                    counts['abstain' if future is None else 'score'] += 1
                    rows.append(dict(day=day, order=order, start=start//S, a=A[2], b=B[2],
                                     strict=peak<3 or 10*peak<n, pre=y[0,2], buffer=y[2,2],
                                     cue=x[1,6], features=features,
                                     target=np.nan if future is None else future[2]))
        print(shift, day, counts)
    return pd.DataFrame(rows)


def score(rows, label, output=None):
    test = rows.day.isin(TEST)
    ok = rows.target.notna()
    d = rows[ok].reset_index(drop=True)
    train = ~d.day.isin(TEST).to_numpy()
    x, c, y = np.stack(d.features), d.cue.to_numpy(), d.target.to_numpy()
    out = d[~train].copy()
    base = ridge(x,y,train)
    # Evaluate a one-training-SD increase to identify the partial slope.
    aug = np.column_stack((x,c))
    pred = ridge(aug,y,train)
    aug[~train,-1] += c[train].std()
    slope = (ridge(aug,y,train)-pred)[0]
    out['history'] = base
    out['added'] = pred if slope>0 else base
    out['shifted'] = base
    print(label, 'slope per SD', slope, 'training', sum(train))
    for _, g in out.groupby(['day','order']):
        aug[g.index,-1] = np.roll(g.cue,1)
    if slope>0:
        out['shifted'] = ridge(aug,y,train)
    for day,g in out.groupby('day'):
        loss = g[['history','added','shifted']].sub(g.target,axis=0)**2
        means = loss.groupby(g.order).mean().mean()
        print(label, day, len(g), g.b.nunique(), *means, 'fraction saved',1-means.added/means.history)
        if output:
            prior = rows[test & (rows.day==day)]
            for high,h in prior.groupby(prior.cue>=np.median(c[train])):
                print(day, 'high',high,'eligible, missing',len(h),h.target.isna().sum(),
                      'pre, buffer, target',*h[['pre','buffer','target']].mean())
            print(g.loc[(loss.added-loss.history).idxmax(),['order','start','a','b','target','history','added']])
    if output:
        out.drop(columns='features').to_csv(output,index=False)
    return out.set_index(['day','order','start'])


if __name__ == '__main__':
    data = read(Path(sys.argv[1]))
    rows = sample(data,0)
    nominal = score(rows,'main',sys.argv[2])
    score(rows[rows.strict],'strict')
    score(rows[rows.day!='sw15_078'],'omit078')
    for shift in (-2,2):
        shifted = score(sample(data,shift),str(shift))
        both = nominal.join(shifted.add_suffix('_other'), how='inner')
        for day,g in both.groupby(level='day'):
            change = (g.added-g.history)*(g.added_other-g.history_other)
            print('clock', shift, day, 'shared, changed A row, changed B row, opposite update',
                  len(g),sum(g.a!=g.a_other),sum(g.b!=g.b_other),sum(change<0))
