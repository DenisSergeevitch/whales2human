"""Recompute T-1156 from raw row locators and challenge the April gain."""
from collections import defaultdict
import csv
from hashlib import sha256
from itertools import product
from math import isclose, log
from pathlib import Path
from statistics import mean, median
import sys

from scipy.io import loadmat

root = Path(sys.argv[1])
pins = {Path(name).name:h for h,name in (s.split() for s in
        Path(__file__).with_name('pair-range.sha256').read_text().splitlines())}


def verify(name):
    p = root/name
    assert sha256(p.read_bytes()).hexdigest()==pins[name]
    return p


with verify('dswp-2014-2016-retagged-maor-2025.csv').open() as f:
    calls = dict(enumerate(csv.DictReader(f),2))
depth = {}
for name in pins:
    if name.endswith('.mat'):
        data = loadmat(verify(name),variable_names=['p','fs'],squeeze_me=True)
        assert data['fs']==10
        depth['sw'+name[5:9]] = data['p']


def end(r):
    gaps = [float(r[f'ICI{k}']) for k in range(1,int(r['nClicks']))]
    return float(r['TsTo'])+sum(gaps),gaps


def movement(tag,start):
    p = depth[tag]
    steps = [abs(float(p[k+10])-float(p[k])) for k in range(start,start+80,10)]
    return (sum(steps[:4])+.1)/(sum(steps)+.2),sum(steps)


def recalc(r,shift):
    a,b = [calls[int(r[k])] for k in ('a','b')]
    t,g = end(a)
    u,h = end(b)
    assert a['Focal']=='1.0' and b['Focal']=='0.0'
    assert len(g)==len(h) and max(abs(x-y) for x,y in zip(g,h))<=.002000000001
    x,y = a['Tag'],b['Tag']
    i = int(10*(t+shift*(x=='sw091a')))
    j = int(10*(u+1+shift*(y=='sw091a')))
    p = .325+.25*movement(y,j-80)[0]+.10*movement(x,i-80)[0]
    target,total = movement(y,j)
    delta = .05*min(1,max(-1,log(h[-2])-log(h[-1])))
    if shift==0:
        for key,v in [('base',p),('added',p+delta),('target',target)]:
            assert isclose(float(r[key]),v,abs_tol=1e-12)
    return y,j,p-target,delta,total


def error(records,offset=0):
    return mean((v[2]+records[k-offset][3])**2 for k,v in enumerate(records))


with open(sys.argv[2]) as f:
    rows = list(csv.DictReader(f))
for day in sorted({r['day'] for r in rows}):
    subset = [r for r in rows if r['day']==day]
    g = [recalc(r,0) for r in subset]
    print(day,len(g),mean(v[2]**2 for v in g),error(g),'median travel',median(v[4] for v in g))
    if day!='15_091a':
        continue
    groups = defaultdict(list)
    for v in sorted(g):
        groups[v[0]].append(v)
    draws = [sum(error(h,k)*len(h) for h,k in zip(groups.values(),ks))/len(g)
             for ks in product(*(range(len(h)) for h in groups.values()))]
    print('rotations <= observed',sum(d<=error(g)+1e-14 for d in draws),len(draws))
    bouts = []
    for h in groups.values():
        for k,v in enumerate(h):
            if not k or v[1]-h[k-1][1]>1200:
                bouts.append([])
            bouts[-1].append(v)
    for omit in ([[v] for v in g],bouts):
        gains = [mean(v[2]**2-(v[2]+v[3])**2 for v in g if v not in skip) for skip in omit]
        print('deletions',len(gains),min(gains),max(gains),sum(v<=0 for v in gains))
    for h in bouts:
        print('bout',h[0][:2],len(h),mean(v[2]**2-(v[2]+v[3])**2 for v in g if v not in h))
    for shift in (-11.23,11.23):
        moved = [recalc(r,shift) for r in subset]
        print(shift,mean(v[2]**2 for v in moved),error(moved),
              'changed side',sum((r[2]+r[3]+float(row['target'])-.5) *
              (v[2]+v[3]+movement(v[0],v[1])[0]-.5)<0 for r,v,row in zip(g,moved,subset)))
