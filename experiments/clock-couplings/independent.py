"""Independent reconstruction for T-3895 from the public clock table and clall."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
from statistics import median
import sys

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view
from scipy.optimize import linprog
from scipy.sparse import coo_matrix

EDGES = [('14_119','a','b',1870.17), ('15_061','b','c',3833.84),
         ('15_078','a','b',1224.22), ('15_078','b','c',1242.62),
         ('15_078','a','c',2466.84), ('15_078','c2','d',586.55),
         ('15_090','a','b',1449.72), ('15_091','a','b',2011.47),
         ('18_140','a','b',2093.46), ('19_241','a','b',4230.11),
         ('21_215','a','b',13570.05)]
S = [x*10 for x in range(-119, 120) if abs(x) >= 12]


def times(path):
    with path.open('rb') as stream:
        h = sha256()
        for block in iter(lambda: stream.read(1 << 20), b''):
            h.update(block)
    assert h.hexdigest() == '266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2'
    keep = {b'"sw'+(day+suffix[0]).encode()+b'"': set()
            for day, a, b, _ in EDGES for suffix in (a,b)}
    with path.open('rb') as stream:
        next(stream)
        for line in stream:
            _, t, tag, _ = line.split()
            if tag in keep:
                keep[tag].add(float(t))
    ans = {}
    for tag, tt in keep.items():
        name = tag.decode()[3:-1]
        ts = np.array(sorted(tt))
        near = np.where(np.diff(ts) <= .2)[0]
        ans[name] = np.delete(ts, np.r_[near, near+1])
    key = '15_078c'
    ans[key], ans[key+'2'] = np.split(ans[key], [ans[key].searchsorted(16346.25, side='right')])
    return ans


def veto(ts):
    banned = defaultdict(set)
    for day, one, two, dt in EDGES:
        for a,b,off in [(day+one, day+two, dt), (day+two, day+one, -dt)]:
            x, y = ts[a], ts[b]+off
            dx, dy = (sliding_window_view(np.diff(t), 4) for t in (x,y))
            j = y.searchsorted(x[:-4])[:, None] + np.arange(-9, 10)
            loc, col = np.nonzero((j >= 0) & (j < len(dy)) &
                                  (abs(y[j.clip(0, len(y)-1)]-x[:-4,None]) < 2.5))
            good = np.max(abs(dx[loc] - dy[j[loc, col]]), axis=1) < .002
            marked = x[(loc[good,None]+np.arange(5)).ravel()]
            banned[a].update(marked)
            banned[b].update(marked-off)
    return banned


def windows(t, bad):
    end = np.arange(0, t[-1]+5, 5)
    values = [[] for _ in end]
    for when, gap in zip(t[1:], np.diff(t)):
        if .25 < gap < 1.5:
            k = int(when//5)+1
            for bucket in values[k:k+2]:
                bucket.append(np.log(gap))
    level = np.array([median(w) if len(w) >= 8 else np.nan for w in values])
    change = np.r_[np.nan, np.nan, np.clip(level[2:]-level[:-2], -.2, .2)]
    for x in bad:
        i, j = np.searchsorted(end, x-30, 'right'), np.searchsorted(end, x+30)
        level[i:j] = change[i:j] = np.nan
    return level, change


def zscores(x, y, offset, lag):
    def corr(s):
        # Directly apply nearest grid index, including half-integer ties.
        k = np.rint(np.arange(len(x)) - ((offset+s+.7)+lag)/5).astype(int)
        legal = (k >= 0) & (k < len(y))
        i, j = x[legal], y[k[legal]]
        mask = np.isfinite(i+j)
        assert mask.sum() > 50
        a, b = (v[mask]-v[mask].mean() for v in (i,j))
        return (a@b) / (np.linalg.norm(a)*np.linalg.norm(b))
    v = np.array([corr(s) for s in S+[0]])
    assert np.all(np.isfinite(v)) and v[:-1].std() > 0
    return (v-v[:-1].mean()) / v[:-1].std()


def triangle_bounds(ab, bc, ac):
    # Solve in the unrestricted dual: three lists of prices.
    n = len(S)
    index = {s:i for i,s in enumerate(S)}
    left, right, total = np.array([(i,j,index[x+y]) for i,x in enumerate(S)
                                   for j,y in enumerate(S) if x+y in index]).T
    cost = (ab[left]+bc[right]+ac[total])**2
    rows = np.arange(len(cost)).repeat(3)
    cols = np.c_[left, n+right, 2*n+total].ravel()
    mat = coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(len(cost),3*n)).tocsr()
    vals = []
    for side in [1, -1]:
        out = linprog(-np.ones(3*n), A_ub=mat, b_ub=side*cost,
                      bounds=(None,None), method='highs-ipm',
                      options={'primal_feasibility_tolerance':1e-9,
                               'dual_feasibility_tolerance':1e-9})
        assert out.success, out.message
        mass = -out.ineqlin.marginals / n
        assert mass.min() >= -1e-9 and abs(mat.T @ mass - 1/n).max() < 1e-7
        assert max(mat @ out.x-side*cost) < 1e-6
        assert abs(out.fun/n+side*mass@cost) < 1e-6
        vals.append(mass@cost)
    return np.array(vals)


def audit(view, k):
    standard, reciprocal = defaultdict(list), defaultdict(list)
    for day, a, b, dt in EDGES:
        x, y = view[day+a][k], view[day+b][k]
        f, r = zscores(x, y, dt, k*10), zscores(y, x, -dt, k*10)
        standard[day].append((f+r)/2)
        reciprocal[day].append((f[:-1]+r[:-1][::-1])/2)
    base = np.array([np.mean(rows, axis=0) for rows in standard.values()])
    z = base.mean(axis=0)
    print(['level','change'][k], 'true %.10f' % z[-1], 'rank', 1+(z[:-1]>=z[-1]).sum(),
          'published SD %.10f' % z[:-1].std(), flush=True)
    per_day = base[:,:-1].var(axis=1)
    terms = []
    for day, rows in reciprocal.items():
        if len(rows)==1:
            terms.append(np.repeat(np.var(rows[0]),2))
        else:
            full = triangle_bounds(*rows[:3])
            terms.append((full+np.var(rows[3]))/16)
    for omitted in [None, *standard]:
        sel = np.array([date != omitted for date in standard])
        ref = np.sqrt(per_day[sel].sum())/sel.sum()
        ends = np.sqrt(np.array(terms)[sel].sum(axis=0))/sel.sum()
        print(omitted or 'all', 'same, low, high, ratios', *(f'{x:.9f}' for x in [ref,*ends,*(ends/ref)]), flush=True)


if __name__ == '__main__':
    t = times(Path(sys.argv[1]))
    bad = veto(t)
    w = {name:windows(x, bad[name]) for name,x in t.items()}
    for kind in range(2):
        audit(w, kind)
