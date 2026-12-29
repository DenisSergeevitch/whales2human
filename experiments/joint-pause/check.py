"""Rebuild timing from the raw arrays, verify flags and refit with Newton steps."""
from pathlib import Path
from bisect import bisect_left, bisect_right
from statistics import median
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score
import numpy as np
from scipy.special import expit

S = 1_000_000


def regular(raw):
    a = list(map(int,raw))
    return [t for x,t,y in zip([-10**15]+a,a,a[1:]+[10**15])
            if t-x > S//4 and y-t > S//4]


def matched(a, b):
    last = []
    for i, t in enumerate(a[:-4]):
        lo = bisect_right(b,t-2500000)
        hi = min(len(b)-4,bisect_left(b,t+2500000))
        for j in range(lo,hi):
            if all(abs((a[i+k+1]-a[i+k])-(b[j+k+1]-b[j+k])) < 2000 for k in range(4)):
                last.append(max(a[i+4],b[j+4]))
    return sorted(last)


def history(seq, end, depth):
    clip = seq[bisect_right(seq,end-60*S):bisect_right(seq,end)]
    if len(clip) < 20 or clip[-4] <= end-10*S:
        return False
    z = [depth[k] for k in clip]
    return min(map(np.isfinite,z)) and z[-1] >= 100


def pairs(pool):
    for day, (group, (x, y, *_)) in pool.items():
        streams = [(list(map(int,k.raw)), regular(k.raw), dict(zip(k.at,k.z))) for k in (x,y)]
        for assigned, second in zip((x,y),streams):
            assert second[1] == list(assigned.at)
        both = matched(streams[0][1],streams[1][1])
        choices = []
        for direction in (0,1):
            raw, b, depth = streams[direction]
            alt, a, otherdepth = streams[1-direction]
            for i in range(5,len(b)):
                u = b[i]
                t = u+3250000
                s = t-700000
                start = s-3250000
                if i+1 < len(b) and b[i+1] <= u+3*S:
                    continue
                if bisect_right(raw,t) > bisect_right(raw,t-250000):
                    continue
                if any(b[j]-b[j-1]>2500000 for j in range(i-4,i+1)):
                    continue
                if raw[0] > t-65*S or alt[0] > t-65*S or raw[-1] < t+8*S or alt[-1] < t+8*S:
                    continue
                if not history(b,u,depth) or not history(a,start,otherdepth):
                    continue
                if bisect_right(both,t-60*S) != bisect_right(both,s-S//4):
                    continue
                c = bisect_right(a,start) == bisect_right(a,start+3*S)
                hit = i+1 < len(b) and b[i+1] <= t+3*S
                choices.append((t, direction, c, hit))
        last = -10**20
        for t, direction, c, hit in sorted(choices):
            if t-last >= 12*S:
                yield day, t, direction, c, hit
                last = t


def newton(x, y, train):
    sd = x[train].std(0)
    keep = np.ptp(x[train],axis=0)>0
    z = ((x-x[train].mean(0))[:,keep]/sd[keep])
    model = np.column_stack((np.ones(len(z)),z))
    active = model[train]
    w = np.zeros(model.shape[1])
    penalty = np.diag(np.r_[0, np.full(len(w)-1,4.)])
    for _ in range(100):
        pp = expit(active @ w)
        grad = active.T @ (pp-y[train]) + penalty @ w
        h = (active.T * (pp*(1-pp))) @ active + penalty
        step = np.linalg.solve(h,grad)
        if np.max(abs(step)) < 1e-10:
            return expit(model @ w).clip(.01,.99)
        w -= step
    raise ArithmeticError('Newton fit failed')


def verify(args):
    pool = score.build(args)
    sample, _ = score.sample(pool)
    expected = [(v.day,v.t,v.direction,v.exposure,v.y) for v in sample]
    independent = list(pairs(pool))
    assert expected == independent, (len(expected), len(independent))
    print('Timing and outcomes match on', len(sample), 'opportunities')
    y, group, c, reference = score.predict(sample)
    x = np.array([a.features for a in sample])
    mean = []
    for day in np.unique(group):
        train = day != group
        p = newton(x,y,train)[~train]
        assert np.max(abs(reference[~train]-p)) < 1e-6
        q = np.where(c[~train], 3*p/(2+p), p)
        mean.append(np.mean((q-p)*(2*y[~train] - q-p)))
    print('Independent fit and Brier gain', f'{np.mean(mean):+.8f}')


if __name__ == '__main__':
    verify(score.parse())
