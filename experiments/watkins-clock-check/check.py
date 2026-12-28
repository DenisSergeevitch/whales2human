"""Paired coda time audit. Integer 0.1 ms ticks and exact rational fits."""
from collections import defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from statistics import median
import csv
import sys


def read(name, digest):
    path = Path(sys.argv[1]) / name
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError('wrong input ' + name)
    with path.open(newline='') as f:
        for r in csv.DictReader(f):
            t = F(r['start_s'])*10000
            assert t.denominator == 1
            yield r,t


def sec(t):
    return round(float(t/10000),6)


def fit(points):
    slope = median((y2-y1)/(x2-x1) for (x1,y1),(x2,y2) in combinations(points,2) if x1 != x2)
    return slope, median(y-slope*x for x,y in points)


placed, kept, ref = defaultdict(dict), defaultdict(dict), defaultdict(dict)
for r,t in read('located.csv','bfea70415d036448cab3c0adf52f37cdda11e0cdd494a605a73a4f22eaa60422'):
    table, key = r['table'], r['coda']
    assert key not in placed[table]
    placed[table][key] = t
    kept[table][key] = int(r['start_kept'])
for r,t in read('w04-order-align-anchors.csv','a593577259ff9bb3ef9b51be6765ea1268400467696a5acf1a401c43053aa0b0'):
    assert r['coda'] not in ref[r['tape']]
    ref[r['tape']][r['coda']] = t

print('against #2095, table placed matched within_1s median_s worst_abs_residual_s')
for name, table in sorted(placed.items()):
    tape = name.split('_')[0]
    joined = [t-ref[tape][k] for k,t in table.items() if k in ref[tape]]
    if joined:
        mid = median(joined)
        residuals = [abs(v-mid) for v in joined]
        print(name, len(table), len(joined), sum(e<=10000 for e in residuals), sec(mid), sec(max(residuals)))
    else:
        print(name, len(table), 0, 'no comparison')

for tape in sorted({s[:5] for s in placed}):
    a, b = tape+'_12', tape+'_34'
    if a not in placed or b not in placed:
        continue
    ids = sorted(placed[a].keys() & placed[b].keys())
    points = {i:(placed[b][i],placed[a][i]-placed[b][i]) for i in ids}
    error = {}
    for i,(x,y) in points.items():
        rest = [p for k,p in points.items() if i != k]
        if len({p[0] for p in rest}) < 5:
            continue
        slope, intercept = fit(rest)
        error[i] = (y-median(v for u,v in rest), y-(intercept+slope*x))
    print(tape,'shared',len(ids),'scored',len(error),'abstain',len(ids)-len(error))
    if not error:
        print('unresolved raw offsets s',[(i,sec(y)) for i,(x,y) in points.items()])
        continue
    print('full slope ms/min',round(float(fit(list(points.values()))[0]*60000),4))
    print('maximum absolute residuals s',*[sec(max(map(abs,v))) for v in zip(*error.values())])
    for bound in (500,2500,10000):
        flags = [i for i,es in error.items() if min(map(abs,es))>bound]
        print('both errors above',sec(F(bound)), 's',len(flags))
    for i in flags:
        print('flag',i,'pair times',sec(placed[a][i]),sec(placed[b][i]),
              'residuals',*[sec(x) for x in error[i]],
              'anchor',sec(ref[tape][i]) if i in ref[tape] else 'none')
    for mode,keys in [('all',ids), ('unflagged',[k for k in ids if k not in flags])]:
        print(mode,len(keys),'kept 12,34,either',
              sum(kept[a][k] for k in keys),sum(kept[b][k] for k in keys),
              sum(kept[a][k] or kept[b][k] for k in keys))
