"""Separate event enumeration and prediction for T-1191. Share loading and output."""
import runpy
import sys
from bisect import bisect_right
from pathlib import Path

import numpy as np

code = runpy.run_path(str(Path(__file__).with_name('coda_1191.py')))
S = 1_000_000_000


def recent(a, when):
    j = bisect_right(a, when)-1
    if j < 8 or 2*(when-a[j]) >= 3*S:
        return
    d = sorted(a[k]-a[k-1] for k in range(j-7, j+1))
    if d[0] < S//5 or d[-1] > 1_500_000_000:
        return
    m = (d[3]+d[4])/2
    return j, m, int(max(m-d[0], d[-1]-m)*10 <= m)


def reject(a, b, t):
    x, y = [z[bisect_right(z, t-20*S):bisect_right(z, t)] for z in (a, b)]
    limit = max(4, (min(len(x), len(y))+4)//5)
    delta = sorted(int(v)-int(u) for u in x for v in y if abs(v-u) <= 3*S)
    return any(v-u <= 4_000_000 for u, v in zip(delta, delta[limit-1:]))


def second(data, day, shift):
    letters, delta = code['PAIRS'][day]
    result = []
    for letter in letters:
        other = letters[1-letters.index(letter)]
        a, za, _ = data[day+other]
        b, zb, ids = data[day+letter]
        a = a + (delta*10_000_000+shift*S)*(1 if letter == letters[0] else -1)
        last = -100*S
        past = []
        for k in range(9, len(b)):
            q = b[k]
            end_gap = q-b[k-1]
            if q-last < 20*S or end_gap >= 2*S:
                continue
            intervals = sorted(b[h]-b[h-1] for h in range(k-8, k))
            lo, hi = intervals[0], intervals[-1]
            if lo < 200_000_000 or hi > 1_500_000_000:
                continue
            m = (intervals[3]+intervals[4])/2
            if lo < .75*m or hi > 1.25*m or .75*m <= end_gap <= 1.25*m:
                continue
            last = q
            if q-b[0] < 60*S or b[-1]-q < 20*S:
                continue
            future = b[k:bisect_right(b, q+20*S)]
            gaps = list(np.diff(future)) + [q+20*S-future[-1]]
            stop = next((i for i, z in enumerate(gaps) if z >= 2*S), len(gaps))
            good = [abs(h-m)*4 <= m for h in gaps[:min(stop, len(future)-1)]]
            back = any(all(t) for t in zip(good, good[1:], good[2:]))
            y = 0 if back else 1 if stop < len(gaps) else 2
            prev = [v for p, v in past if p+120*S >= q]
            past.append((q, back))
            t = q-3*S
            ac = recent(a, t)
            if not ac or t-a[0] < 20*S:
                continue
            j, ma, flag = ac
            if not all(np.isfinite(v) for v in (za[j], za[j-8], zb[k], zb[k-9])):
                continue
            if reject(a, b, t):
                continue
            control = recent(a, t-30*S)
            ratio = np.log(end_gap/m)
            result.append((letter, ids[k], y, np.log(m/S), ratio, abs(ratio), (hi-lo)/m,
                           zb[k], zb[k]-zb[k-9], (1+sum(prev))/(2+len(prev)), za[j],
                           za[j]-za[j-8], (t-a[j])/S, np.log(ma/S), flag,
                           int(bool(control) and control[2])))
    return result, {'included': len(result)}


def solve(train, test):
    targets = (train[:, :1] == np.arange(3)).astype(float)
    def ridge(n):
        x, z = train[:, 1:n+1], test[:, 1:n+1]
        scale = np.where(x.std(0) > 0, x.std(0), 1)
        a = np.column_stack((np.ones(len(x)), (x-x.mean(0))/scale))
        penalty = np.sqrt(10)*np.eye(n+1)[1:]
        fit = np.linalg.lstsq(np.vstack([a, penalty]),
                              np.vstack([targets, np.zeros((n, 3))]), rcond=None)[0]
        p = (fit[0]+((z-x.mean(0))/scale)@fit[1:]).clip(.001)
        return p/p.sum(axis=1)[:, None]
    joint = ridge(11)
    def move(j):
        new = joint.copy()
        sel = test[:, j] == 1
        new[sel, 1:] *= .9
        new[sel, 0] = 1-new[sel, 1:].sum(1)
        return new
    return [targets.mean(0), ridge(7), joint, move(12), move(13), ridge(12)]


if __name__ == '__main__':
    code['run'](code['source']['load'](Path(sys.argv[1])), second, solve)
