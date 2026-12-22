"""Deletion sensitivity. CSV readers adapted from the T-952 screen."""
import csv
from collections import Counter
from datetime import datetime
from fractions import Fraction
from hashlib import sha256
from math import log
from pathlib import Path
import sys

import numpy as np


HASH = ["53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
        "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"]



KEYS = "best worst advantage sensitivity left right gain cost square loose strict longer dominance both remove either tolerance".split()
BINARY = set(KEYS[11:])


def deletion(a,b,c):
    def ratio(i,j):
        return max(i/j,j/i)
    s,t = ratio(a+b,c),ratio(b+c,a)
    u,v = sorted((s,t))
    d = ratio(a,c)
    h,k = sorted((ratio(a,b),ratio(b,c)))
    l,r = log((a+b)/c),log((b+c)/a)
    numeric = [log(i) for i in (u,v,t/s,v/u,(a+b)/c,(b+c)/a,d/u,v/d)]
    numeric.extend(((l*l+r*r)/2,log(k/u),log(h/u)))
    flags = [a+b>c if s<=t else a>b+c, a+b<c or b+c<a, v<h, u<d, u<h, v<k]
    # Check independently by dropping internal marks from cumulative times.
    ticks = [0,a,a+b,a+b+c]
    signed = []
    for drop in (1,2):
        x,y,z = [v for i,v in enumerate(ticks) if i!=drop]
        signed.append(log(y-x)-log(z-y))
    # The plan defines R as second over first for the second deletion.
    signed[1] *= -1
    best,worst = sorted(map(abs,signed))
    u0,v0 = sorted((abs(log(a)-log(b)),abs(log(b)-log(c))))
    outer = abs(log(a)-log(c))
    alt = [best,worst,abs(signed[1])-abs(signed[0]),worst-best,*signed,
           outer-best,worst-outer,sum(t*t for t in signed)/2,v0-best,u0-best]
    np.testing.assert_allclose(numeric,alt,atol=1e-10,rtol=0)
    # Distance of a candidate middle mark from the centre, scaled by duration.
    # This transformation is monotone in absolute log ratio.
    q1,q2 = 2*(a+b)-ticks[-1],2*a-ticks[-1]
    near,far = sorted([abs(q1)/ticks[-1],abs(q2)/ticks[-1]])
    x,y = sorted((abs(a-b)/(a+b),abs(b-c)/(b+c)))
    assert flags==[(q1 if abs(q1)<=abs(q2) else q2)>0,q1<0 or q2>0,
                   far<x,near<abs(a-c)/(a+c),near<x,far<y]
    return numeric+flags


def encode(g):
    a,b,c = g[:3]
    s = a+b+c
    shares = [v/s for v in (a,b,c)]
    base = [log(v) for v in (a,b,c,s)]+list(map(float,shares+sorted(shares)))
    base.extend((v>w)-(v<w) for v,w in ((a,b),(b,c),(c,a)))
    return base,deletion(a,b,c),deletion(*g[3:])


def load(path,index):
    if sha256(path.read_bytes()).hexdigest() != HASH[index]:
        raise ValueError('Wrong version of ' + path.name)
    records = []
    listed = set()
    excluded = Counter()
    with path.open(encoding="utf-8-sig") as f:
        for i,r in enumerate(csv.DictReader(f),2):
            try:
                day = datetime.strptime(r["date"],"%Y-%m-%d") if index else (
                    datetime.strptime(r["Date"].replace("-","/"),"%d/%m/%Y"))
                listed.add(day.date().isoformat())
                if int(r[("nClicks","nclicks")[index]])<7:
                    excluded["short"]+=1
                    continue
                gaps = [Fraction(r["ICI"+str(j)]) for j in range(1,7)]
                if min(gaps)<=0:
                    raise ValueError
            except (ValueError,ZeroDivisionError):
                excluded["invalid"]+=1
                continue
            records.append((day,i,*encode(gaps)))
    n = Counter(r[0] for r in records)
    days,lines,x,c,y = map(np.asarray,zip(*(r for r in records if n[r[0]]>=2)))
    print(index,dict(excluded),"singleton",len(records)-len(x),"kept",len(x),
          len(set(days)),file=sys.stderr)
    return days,lines,x,c,y,listed



def fit(x, y, train):
    """Ridge with a free intercept. Cross-check using augmented least squares."""
    mean, sd = x[train].mean(0), x[train].std(0)
    sd[sd < 1e-12] = 1
    z = (x[train]-mean)/sd
    m = y[train].mean()
    beta = np.linalg.solve(z.T@z+10*np.eye(len(sd)), z.T@(y[train]-m))
    u = np.c_[np.ones(len(x)),x]
    penalty = np.diag(np.r_[0., np.sqrt(10)*sd])
    other = np.linalg.lstsq(np.vstack([u[train],penalty]),
                            np.r_[y[train],np.zeros(len(penalty))], rcond=None)[0]
    pred = m+((x-mean)/sd)@beta
    np.testing.assert_allclose(u@other,pred,atol=1e-8,rtol=0)
    np.testing.assert_allclose(other[1:]*sd,beta,atol=1e-8,rtol=0)
    return pred, beta[-1], beta[-1] / sd[-1]


def enough(v, ds):
    return (len(v)-max(Counter(v).values()) >= 8 and
            sum(len(set(v[ds==d]))>1 for d in set(ds))>=5)


def evaluate(rows, label, key, j, training):
    d, loc, x, cue, target = map(np.asarray, zip(*rows))
    c, y = cue[:, j], target[:, j]
    binary = key in BINARY
    test = ~training
    assert all(day.startswith(label) for day in d[test])
    assert not ({day[4:] for day in d[test]} & {day[4:] for day in d[training]})

    def score(p):
        return np.clip(p, 0, 1) if binary else p

    def loss(p, v):
        return (score(p)-v)**2 if binary else abs(p-v)

    baseline = fit(x, y, training)[0]
    pred, slope, coef = fit(np.c_[x, c], y, training)
    const = y[training].mean() if binary else np.median(y[training])
    daily, misses = [], []
    for day in sorted(set(d[test])):
        idx = np.flatnonzero(test & (d == day))
        moved = c[np.roll(idx, -(len(idx)//2))]
        shift = pred[idx] + coef * (moved - c[idx])
        observations = y[idx]
        scores = np.column_stack([loss(p, observations)
                      for p in (baseline[idx], pred[idx], const, c[idx], shift)])
        daily.append(scores.mean(0))
        print("day", label, False, key, day, len(idx), *np.round(daily[-1], 10), round(slope, 10))
        for i, row in zip(idx, scores):
            misses.append((row[1]-row[0], str(day), str(loc[i]), y[i], score(baseline[i]), score(pred[i])))
    print("miss", label, False, key, *max(misses))
    scores = np.asarray(daily)
    gains = scores[:, [0, 2, 3, 4]] - scores[:, [1]]
    sd = len(daily)
    # The same coverage floor applies on both sides. Keep the one-sided
    # diagnostic so an apparently useful test forecast cannot mask a sparse fit.
    def support(mask):
        return (mask.sum() >= 30 and len(set(d[mask])) >= 5 and
                enough(c[mask], d[mask]) and enough(y[mask], d[mask]))

    train_ok, test_ok = support(training), support(test)
    ix = np.random.default_rng(4401).integers(sd, size=(9999, sd))
    bounds = np.quantile(gains[ix].mean(1), (.025, .975), axis=0)
    dropped = (gains.sum(0)-gains)/(sd-1)
    lo, omit = bounds[0].min(), dropped.min()
    print("bounds", label, False, key, *bounds.ravel(), *dropped.min(0), *dropped.max(0))
    means = scores.mean(0)
    best = min(means[[0, 2, 3, 4]])
    fail = slope <= 0 or means[1] >= best
    win = not fail and means[1] <= .99*best and min(lo, omit) > 0
    raw = 'fail' if fail else 'pass' if win else 'mixed'
    print('support', label, key, 'train', train_ok, 'test', test_ok,
          'test-only', raw if test_ok else 'low')
    verdict = raw if train_ok and test_ok else 'low'
    print("summary", label, False, key, sum(test), sd, *means, slope,
          sum(gains[:, 0] > 0), lo, omit, verdict)
    return scores, slope, verdict


if __name__=="__main__":
    archives = {}
    for i,path in enumerate(map(Path,sys.argv[1:])):
        label = ('S01','S02')[i]
        days,lines,x,c,y,listed = load(path,i)
        archives[label] = ([(label+'-'+d.date().isoformat(),int(n),u,v,w)
                             for d,n,u,v,w in zip(days,lines,x,c,y)],listed)
    for source,label in [('S01','S02'),('S02','S01')]:
        train,listed = archives[source]
        test = [r for r in archives[label][0] if r[0][4:] not in listed]
        print('selected',source,len(train),label,len(test),len(archives[label][0])-len(test))
        mask = np.arange(len(train)+len(test))<len(train)
        for j,key in enumerate(KEYS):
            evaluate(train+test,label,key,j,training=mask)
