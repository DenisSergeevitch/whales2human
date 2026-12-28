"""Exact conditional agreement and overlap of two equal-size panels."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
from math import comb
from pathlib import Path
import csv
import runpy
import sys

HERE = Path(__file__).resolve().parent


def conditional(rows, quarter):
    strata = defaultdict(list)
    for r in rows:
        strata[r['g'], r['q'] if quarter else None].append(r)
    hist = Counter({0:1})
    for cell in strata.values():
        a = {i for i,r in enumerate(cell) if r['a']}
        b = sum(r['b'] for r in cell)
        n = len(cell)
        local = Counter(n-len(a.symmetric_difference(s)) for s in combinations(range(n), b))
        assert sum(local.values()) == comb(n,b)
        assert sum(k*v for k,v in local.items()) * n == (
            len(a)*b+(n-len(a))*(n-b)) * sum(local.values())
        merged = Counter()
        for k,v in hist.items():
            for j,u in local.items():
                merged[k+j] += v*u
        hist = merged
    total = sum(hist.values())
    agree = sum(r['a'] == r['b'] for r in rows)
    assert hist[agree]
    numerator = sum(v for k,v in hist.items() if k >= agree)
    return [len(rows), len(strata), agree, total, min(hist), max(hist),
            f'{sum(k*v for k,v in hist.items())/total:.6f}', numerator, f'{numerator/total:.6f}']


def main(root, helper):
    m = runpy.run_path(str(helper))
    levels = defaultdict(list)
    digest = sha256()
    for g,day,_,bout in m['groups'](root):
        rows = m['score'](bout)
        stable = {r['index'] for r in rows if r['a2'] and r['b2']}
        order = sorted(rows,key=lambda r:(-min(r['amargin'],r['bmargin']),r['index']))
        margin = {r['index'] for r in order[:len(stable)]}
        for r in rows:
            i = r['index']
            record = [g,i,r['a'],r['b'],r['a2'],r['b2']]
            digest.update((','.join(str(int(v)) for v in record)+'\n').encode())
            for key in [('all','all'),('day',day),('group',g)]:
                levels[key].append(dict(r,g=g,stable=i in stable,margin=i in margin))
    assert digest.hexdigest() == '54cb5789c6c3cfc9204e73d74273750edcf8a416398d201cb8f745c1c5f2b91d'
    with (HERE/'id-rankshift.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow('scope id panel strata n cells observed allocations min max expected at_least fraction'.split())
        for key,rows in levels.items():
            for panel,sample in [('all',rows),('stable',[r for r in rows if r['stable']])]:
                for q in (False,True):
                    out.writerow([*key,panel,'quarter' if q else 'group',
                                  *(conditional(sample,q) if sample else [0,0]+['']*7)])
    with (HERE/'id-rankshift-overlap.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow('scope id shared errors_shared stable_only errors_stable_only margin_only errors_margin_only'.split())
        for key,rows in levels.items():
            counts = []
            for flags in [(True,True),(True,False),(False,True)]:
                sample = [r for r in rows if (r['stable'],r['margin']) == flags]
                counts.extend([len(sample),sum(r['a']!=r['b'] for r in sample)])
            out.writerow([*key,*counts])


if __name__ == '__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]) if len(sys.argv)>2 else HERE/'id_ranktransfer.py')
