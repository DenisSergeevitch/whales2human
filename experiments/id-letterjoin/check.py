"""Recount both diagonal and crossed assignments with exact date weights."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import groupby, product
from math import isfinite
from pathlib import Path
from runpy import run_path
from statistics import mean
import sys

HERE = Path(__file__).resolve().parent


def pairs(records):
    ordered = sorted((day,len(s),g[0]+g[1],key,s) for day,key,s,g in records
                     if len(s)>=5 and all(isfinite(x) and x>=.015 for x in g[:4]))
    print('eligible',len(ordered))
    used = set()
    for (day,_),items in groupby(ordered,key=lambda r:r[:2]):
        prev = None
        for row in items:
            if prev is None or row[2]>1.10*prev[2]:
                prev = row
                continue
            assert prev[3] not in used and row[3] not in used
            used.update([prev[3],row[3]])
            yield day, (prev[4],row[4])
            prev = None


def recount(records):
    counts = defaultdict(Counter)
    for day,strings in pairs(records):
        for i,j in product(range(2),repeat=2):
            s,t = strings[i],strings[j]
            majority = sorted(s[:3])[1]
            counts[day]['n'] += int(i==j)
            counts[day]['both',i!=j] += majority not in t[3:5]
            counts[day]['edge',i!=j] += s[2]!=t[3]
    print('dates pairs',len(counts),sum(c['n'] for c in counts.values())//2)
    for rule in ('both','edge'):
        print(rule,'date pairs intact swapped')
        for d,c in sorted(counts.items()):
            print(d,c['n']//2,c[rule,False],c[rule,True])
        total = [sum(c[rule,b] for c in counts.values()) for b in (False,True)]
        f,s = [[Fraction(c[rule,b],c['n']) for c in counts.values()] for b in (False,True)]
        change = [a-b for a,b in zip(s,f)]
        omit = [(sum(change)-v)/(len(change)-1) for v in change]
        precision = mean(s)/(mean(s)+19*mean(f))
        print(rule,'intact swapped equal_fpr sensitivity difference omit_min omit_max precision')
        print(*total,*(f'{float(v):.9f}' for v in (mean(f),mean(s),mean(change),min(omit),max(omit),precision)))


if __name__ == '__main__':
    source = run_path(str(HERE.parent/'spectrum-export/audit.py'))
    for name,panel in zip(('Dominica','Galapagos'),source['data'](Path(sys.argv[1])),strict=True):
        print(name)
        recount(panel)
