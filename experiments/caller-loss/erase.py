"""One unavailable coda. Never write the judgments or input keys."""
import csv
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
import runpy
import sys

HERE = Path(__file__).resolve().parent
F = runpy.run_path(str(HERE.parent/'caller-checks'/'families.py'))
READER = HERE.parent/'turn-consensus'/'windows.py'


def audit(ends, patterns):
    edges = F['edges'](ends)[2]
    nodes = sorted({i for e in edges for i in e})
    outcomes = {p: F['outcome'](p, ends, edges) for p in patterns}
    changed = set()
    counts = Counter(windows=len(ends), codas=len(nodes))
    for node in nodes:
        keep = sum(1 << i for i,e in enumerate(edges) if node not in e)
        buckets = defaultdict(set)
        for bits, target in outcomes.items():
            buckets[bits & keep].add(target)
        worst = 0
        for targets in buckets.values():
            for a,b in combinations(targets,2):
                flips = {j for j,x,y in zip(ends,a,b,strict=True) if x != y}
                assert all(j-2 <= node <= j for j in flips)
                changed.update(flips)
                worst = max(worst,len(flips))
        counts['damage'+str(worst)] += 1
        counts['vulnerable'] += int(worst>0)
    counts['union'] = len(changed)
    return counts


def report(folder):
    totals = defaultdict(Counter)
    floor = 0
    for date,_,a,b,ends in F['blocks'](folder,READER):
        price, options = F['costs'](a,b,ends,2)
        floor += price
        if not ends:
            continue
        for extra in range(3):
            for group, patterns in F['panels'](ends,options,extra):
                totals[extra,date] += audit(group,patterns)
    assert floor == 63
    dates = sorted({d for _,d in totals})
    for extra in range(3):
        pool = sum((totals[extra,d] for d in dates),Counter())
        assert pool['windows'] == 116
        for day in dates:
            totals[extra,'omit-'+day] = pool-totals[extra,day]
        totals[extra,'all'] = pool
    cols = 'windows codas vulnerable union damage0 damage1 damage2 damage3'.split()
    with (HERE/'erase.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow(['extra','scope',*cols,'maximum'])
        for (extra,scope),counts in sorted(totals.items()):
            worst = max(k for k in range(4) if counts['damage'+str(k)])
            out.writerow([extra,scope,*(counts[k] for k in cols),worst])


if __name__ == '__main__':
    report(sys.argv[1])
