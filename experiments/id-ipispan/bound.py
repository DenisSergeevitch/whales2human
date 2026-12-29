"""Pack edge-disjoint forbidden paths and solve the edge hitting problem."""
import csv
from decimal import Decimal
from itertools import chain, combinations
import json
from pathlib import Path
import runpy
import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp

HERE = Path(__file__).resolve().parent
parent = HERE.parent/'recheck-company-identity-conflicts'
m = runpy.run_path(str(parent/'analyze.py'))


def solve(cost, matrix, lo, hi):
    n = len(cost)
    res = milp(cost, integrality=np.ones(n), bounds=Bounds(0,1),
               constraints=LinearConstraint(matrix,lo,hi), options={'mip_rel_gap':0})
    assert res.success and res.mip_gap == 0
    x = np.rint(res.x).astype(int)
    assert np.max(abs(res.x-x)) < 1e-7 and abs(cost@x-res.fun)<1e-7
    assert np.all(matrix@x>=lo) and np.all(matrix@x<=hi)
    return x


def certify(part, peak, limit):
    edges = sorted(part)
    nodes = sorted(set(chain.from_iterable(edges)))
    banned = [(x,y) for x,y in combinations(nodes,2) if abs(peak[x]-peak[y]) >= limit]
    if not banned:
        return np.zeros(5,int)
    paths = set()
    remaining = part
    while True:
        graph = m['graph'](remaining)
        size = len(paths)
        for a,b in banned:
            path = m['path'](graph,a,b)
            if path:
                x = a
                for e in path:
                    assert e in remaining and x in e
                    x = e[1] if x == e[0] else e[0]
                assert x==b and len(set(path))==len(path)
                paths.add(tuple(sorted(path)))
        if len(paths)==size:
            break
        matrix = np.array([[e in p for e in edges] for p in sorted(paths)],int)
        deleted = solve(np.ones(len(edges)),matrix,1,np.inf)
        remaining = {e for e,d in zip(edges,deleted) if not d}
    for kept in m['components'](remaining):
        vals = [peak[v] for v in chain.from_iterable(kept)]
        assert max(vals)-min(vals)<limit
    # Post-result check for the observed single-path components.
    if len(paths) == 1:
        assert len(next(iter(paths))) == len(part)
        for edge in part:
            for kept in m['components'](part-{edge}):
                vals = [peak[v] for v in chain.from_iterable(kept)]
                assert max(vals)-min(vals)<limit
    packed = solve(-np.ones(len(paths)),matrix.T,0,1)
    used = [e for p,take in zip(sorted(paths),packed) if take for e in p]
    assert len(set(used))==len(used) and packed.sum()<=deleted.sum()
    return np.array([1,len(banned),len(paths),packed.sum(),deleted.sum()])


def main():
    groups = sorted(set(m['GROUPS'])-{'2022'})
    m['load'](['2022'])  # complete the original hash manifest only
    raw,cases,_ = m['load'](groups)
    fixed = raw-set(chain.from_iterable(cases))
    assert len(raw)==407 and len(fixed)==365
    assert m['hashes']==json.loads((parent/'summary.json').read_text())['inputs']
    assert len(m['hashes'])==22
    peak = {}
    needed = set(chain.from_iterable(fixed))
    for g in groups:
        for r in m['rows'](f'who/{g}-peaks.csv'):
            key = g,r['recording'],r['whale']
            if key in needed:
                vals = (v.split('/')[0] for v in r['peaks'].split())
                peak[key] = Decimal(next(v for v in vals if 4.3<float(v)<9))
                assert float(peak[key])==m['peaks'][key]
    assert set(peak)==needed
    with (HERE/'bound.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow('limit_ms group edges violating_components endpoint_pairs paths packed minimum'.split())
        for limit in map(Decimal,('0.100','0.200')):
            total = np.zeros(5,int)
            for g in groups:
                subset = {e for e in fixed if e[0][0]==g}
                counts = sum((certify(p,peak,limit) for p in m['components'](subset)),np.zeros(5,int))
                total += counts
                out.writerow([limit,g,len(subset),*counts])
            out.writerow([limit,'all',len(fixed),*total])
            print(limit,total)


if __name__ == '__main__':
    main()
