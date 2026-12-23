"""Post hoc single-call, median and vote comparison on identical day bundles."""
import sys
from collections import defaultdict
from itertools import groupby
from math import comb
from pathlib import Path
from statistics import median

sys.path.insert(0, str(Path(__file__).resolve().parent))
from id_selective import center, distance, features, match, select, unique


def upper(n, errors):
    lo, hi = 0., 1.
    for _ in range(60):
        p = (lo + hi) / 2
        cdf = sum(comb(n, i)*p**i*(1-p)**(n-i) for i in range(errors+1))
        if cdf > .05:
            lo = p
        else:
            hi = p
    return hi


def score_at(rows, quota):
    hits = total = 0.
    for _, tied in groupby(sorted(rows), key=lambda r:r[0]):
        group = list(tied)
        mass = sum(r[1] for r in group)
        fraction = min(1., (quota-total)/mass)
        hits += fraction * sum(weight*right for _, weight, right in group)
        total += fraction * mass
        if total >= quota:
            break
    return hits / total if total else None


def compare(days, omit=None):
    results = {'single':[], 'median':[], 'vote':[]}
    library = defaultdict(lambda:defaultdict(dict))
    trials = 0
    for date in sorted(days):
        if date == omit:
            continue
        for (u,k,w),xs in days[date].items():
            hist = {i:v for i,v in library[u,k].items() if sum(map(len,v.values()))>=3}
            if len(hist)<2 or len(xs)<3:
                continue
            trials += 1
            refs = {i:center([center([features(g) for g in calls], median)
                              for calls in v.values()],median) for i,v in hist.items()}
            x = [features(g) for g in xs]
            for label, queries in [('single', x),('median',[center(x,median)])]:
                for q in queries:
                    rank = sorted((distance(q,y),i) for i,y in refs.items())
                    d = rank[0][0]
                    if unique(rank) is not None and d <= .10 and 3*d <= 2*rank[1][0]:
                        results[label].append((d,1/len(queries),rank[0][1]==w))
            r = match(xs,hist)
            if r['candidate'] is not None:
                results['vote'].append((r['distance'],1,r['candidate']==w))
        for (u,k,w),xs in days[date].items():
            library[u,k][w][date] = xs
    masses = {k:sum(item[1] for item in rows) for k,rows in results.items()}
    quota = min(masses.values())
    print(omit,trials,quota)
    for k, rows in results.items():
        print(k,masses[k],score_at(rows,masses[k]),score_at(rows,quota))


if __name__ == '__main__':
    days = select(Path(sys.argv[1]))
    print('upper 0/6 and 2/6', upper(6,0), upper(6,2))
    print('method, decision mass, precision, matched precision')
    compare(days)
    for date in sorted(days):
        compare(days,date)
