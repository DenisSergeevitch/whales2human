"""After the primary score, let the first recorded match be an impostor."""
import csv
import json
import sys
from datetime import timedelta
from pathlib import Path

import numpy as np
from scipy.optimize import linear_sum_assignment

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import gain
from tracks import FILES, issue, match, read, verify


def solve(cost):
    r, c = linear_sum_assignment(cost)
    assert len(r) == len(cost)
    return cost[r, c].sum(), c


def first_minimum(cost):
    """Lexicographically first optimal column vector for exact integer costs."""
    remaining = solve(cost)[0]
    work = cost.copy()
    result = []
    for i, row in enumerate(work):
        for j in np.flatnonzero(np.isfinite(row)):
            col = work[i+1:, j].copy()
            work[i+1:, j] = np.inf
            try:
                tail = solve(work[i+1:])[0]
            except ValueError:  # taking j would strand a later row
                tail = np.inf
            if row[j] + tail == remaining:
                result.append(j)
                remaining = tail
                break
            work[i+1:, j] = col
        else:
            raise AssertionError('No optimal continuation')
    return np.array(result)


def graph():
    edges, first = {}, {}
    for name in FILES:
        files = read(name)
        for i in issue(name, files)[0]:
            _, y = match(i, files)
            if y is None:
                continue
            first[i.key] = (name, y.line)
            limit = abs(i.b.best[0] - y.best[0])
            for t, group in files.items():
                if timedelta(seconds=720) < t-i.t < timedelta(seconds=5400):
                    for w in group:
                        if w.best and (d := abs(i.b.best[0] - w.best[0])) <= limit:
                            edges[i.key, (name, w.line)] = (gain(i,w), int(1000*d),
                                                           int((t-i.t).total_seconds()))
    return edges, first


def run(out):
    verify()
    edges, first = graph()
    b = sorted(first)
    ys = sorted({v for _,v in edges})
    n = len(b)
    assert n == 165 and len(set(first.values())) == n
    ix = np.arange(n)
    given = np.array([ys.index(first[u]) for u in b])
    g, dist, lag = np.full((3,n,len(ys)),np.inf)
    for (u,v), metrics in edges.items():
        g[b.index(u),ys.index(v)], dist[b.index(u),ys.index(v)], lag[b.index(u),ys.index(v)] = metrics
    # One microsecond must dominate all possible changes in the sum of lags.
    priority = dist*(5400*n+1) + lag
    assert np.max(priority[np.isfinite(priority)])*n < 2**53
    closest = first_minimum(priority)
    worst = solve(g)[1]
    best = solve(np.where(np.isfinite(g), -g, np.inf))[1]
    fits = dict(original=given, nearest=closest, low=worst, high=best)
    single = np.sum(np.isfinite(g),axis=1)==1
    result = dict(single=int(sum(single)), edges=len(edges),
                  single_gain=round(g[ix,given][single].mean(),8) if single.any() else None)
    if g[ix,best].sum() > 0:
        delta = np.where(np.isfinite(g), g-g[ix,given,None], -np.inf)
        order = np.argsort(-delta.max(axis=1),kind='stable')
        k = int(np.argmax(np.cumsum(delta.max(axis=1)[order]) + g[ix,given].sum() > 0))+1
        # Try the best independent switches that leave distinct targets.
        witness = given.copy()
        for i in order:
            available = ~np.isin(np.arange(len(ys)),witness)
            j = np.argmax(np.where(available,delta[i],-np.inf))
            if available[j] and delta[i,j] > 0:
                witness[i] = j
            if g[ix,witness].sum() > 0:
                break
        if g[ix,witness].sum() <= 0 or sum(best!=given) < sum(witness!=given):
            witness = best
        result['switch_count_bounds'] = [k,int(sum(witness!=given))]
        fits['witness'] = witness
    for label, choice in fits.items():
        assert len(set(choice)) == n and np.isfinite(g[ix,choice]).all()
        result[label] = dict(changed=int(sum(choice!=given)),
                             gain=round(g[ix,choice].mean(),8),
                             mismatch_us=int(dist[ix,choice].sum())/n,
                             delay_s=int(lag[ix,choice].sum())/n)
    with (out/'assignments.csv').open('x',newline='') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow(['deployment','B','choices',*fits])
        for i,key in enumerate(b):
            w.writerow([*key,np.isfinite(g[i]).sum(),*(ys[x[i]][1] for x in fits.values())])
    with (out/'relink.json').open('x') as f:
        print(json.dumps(result,indent=2,allow_nan=False),file=f)
    print(result)


if __name__ == '__main__':
    run(Path(sys.argv[1]))
