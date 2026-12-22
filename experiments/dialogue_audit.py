"""Post hoc diagnostics. See dialogue-unit-audit.md. Does not retune the forecast."""
from collections import defaultdict
from dataclasses import replace
from itertools import permutations, product
import json
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dialogue_unit as du


def feasible(count, returns):
    """Fixed totals per pair cell, return margins by each opening."""
    rt = returns.sum(axis=1)
    ct = returns.sum(axis=0)
    ranges = [range(max(0, rt[i]+ct[j]-rt.sum()), min(count[i,j], rt[i], ct[j])+1)
              for i, j in product(range(2), repeat=2)]
    for a, b, c, d in product(*ranges):
        x = np.array([[a,b,rt[0]-a-b],[c,d,rt[1]-c-d],
                      [ct[0]-a-c,ct[1]-b-d,rt[2]-ct[0]-ct[1]+a+b+c+d]])
        if (x >= 0).all() and (x <= count).all():
            yield x


def alternate_cycle(total, yes):
    """Any second table differs by moves along alternating simple cycles."""
    for k in (2, 3):
        for left in permutations(range(3), k):
            for right in permutations(range(3), k):
                if all(yes[i,j] > 0 and yes[h,j] < total[h,j]
                       for i,h,j in zip(left, left[1:]+left[:1], right)):
                    return True
    return False


def bounds(rows, pred):
    # g(y) = log2(Pjoint(y) / Pseparate(y)) is affine in binary y.
    p, q = pred['joint'], pred['separate']
    g0 = np.log2((1-p)/(1-q))
    delta = np.log2(p/q)-g0
    byday = defaultdict(lambda: np.zeros(6))
    groups = flexible = cases = movable = 0
    for ix in du.strata(rows):
        cells = defaultdict(list)
        m, y = np.zeros((3,3),int), np.zeros((3,3),int)
        for i in ix:
            r = rows[i]
            cells[r.a,r.b].append(i)
            m[r.a,r.b] += 1
            y[r.a,r.b] += r.y
        groups += 1
        obs = sum(g0[i]+delta[i]*rows[i].y for i in ix)
        summaries = []
        for new in feasible(m,y):
            fixed = obs
            low = high = float(sum(g0[ix]))
            for ab, js in cells.items():
                vals = sorted(delta[js])
                k = new[ab]
                fixed += (k-y[ab])*sum(vals)/len(vals)
                low += sum(vals[:k])
                high += sum(vals[len(vals)-k:])
            summaries.append((fixed, low, high))
        assert summaries and alternate_cycle(m,y) == (len(summaries)>1)
        flex = len(summaries)>1
        flexible += flex
        cases += len(ix)*flex
        movable += int(flex or any(0 < y[ab] < m[ab] for ab in cells))
        v = np.array(summaries)
        byday[rows[ix[0]].tag] += (len(ix), obs, v[:,0].min(), v[:,0].max(),
                                    v[:,1].min(), v[:,2].max())
    av = np.mean([v[1:]/v[0] for v in byday.values()], axis=0)
    assert abs(av[0]-du.score(rows,pred)['gain']) < 1e-10
    return dict(groups=groups, flexible=flexible, rows_in_flexible=cases,
                movable_including_within_cell=movable, observed=float(av[0]),
                cell_mean_interval=av[1:3].tolist(), exact_interval=av[3:].tolist())


def panels(rows, fn):
    return {k:fn(*du.predict(rows,du.DEV,days)) for k,days in
            [('development',du.DEV),('later',du.LATER)]}


def short(rows, pred):
    res = du.score(rows,pred)
    return {k:res[k] for k in ('n','first_returns','bits','gain','wins')}


def main(s01,s19):
    def get(**opts):
        groups, bad, _ = du.records(Path(s01), Path(s19), **opts)
        return du.select(groups,bad)[0]
    rows = get()
    xor = [replace(r, y=int((r.a==2)!=(r.b==2))) for r in rows]
    out = dict(full=panels(rows,bounds), disjoint=panels(du.disjoint(rows),bounds),
               planted=panels(xor,short), ignore_credit=panels(get(credit=False),short),
               zero_margin=panels(get(margin=0),short))
    print(json.dumps(out,sort_keys=True,allow_nan=False,indent=2))


if __name__ == '__main__':
    main(*sys.argv[1:])
