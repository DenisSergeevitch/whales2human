"""Conservative angular slack on the original consecutive triples."""
import csv
from fractions import Fraction as F
from math import asin, cos, degrees, floor, radians, sin, isqrt, ceil
from pathlib import Path
import runpy
import sys

HERE = Path(__file__).resolve().parent
parent = runpy.run_path(str(HERE/'accel.py'))
axis, w = parent['axis'], parent['WIDTH']


def excess(u, v, points, cap):
    a,b,c = points
    d = [z-x for x,z in zip(a,c)]
    y = [z-x for x,z in zip(a,b)]
    norm = sum(t*t for t in d)
    proj = sum(t*s for t,s in zip(d,y))/norm if norm else F(0)
    fraction = min((u+w)/(u+v), max((u-w)/(u+v), proj))
    assert 0 < fraction < 1
    squared = sum((s-fraction*t)**2 for t,s in zip(d,y))
    budget = F(1,10**6) + cap*(u+w)*(v+w)/2
    # Round distance down and allowance up to picometres.
    scale = 10**12
    value = max(0, isqrt(int(squared*scale**2))-ceil(budget*scale))
    assert (value>0) == parent['fails'](u,v,points,cap)
    return value / scale


def bound(rows):
    x = max((value for _,_,value in rows), default=0)
    return floor(max(0, 2*degrees(asin(x/20))-1e-12)*10**6)/10**6


def analyze(root):
    _,_,heads,pitches,labels = axis['load'](root)
    sample,series = axis['M']['selected'](root)
    marks = [a for a,_ in sample.marks if a[1] in series]
    assert [a[1] for a in marks] == list(labels)
    order = sorted(range(len(marks)), key=lambda i: marks[i][0])
    t = [marks[i][0]/1000 for i in order]
    vectors = []
    for i in order:
        h,p = heads[i],pitches[i]
        vectors.append(tuple(F(round(5*x*10**9),10**9)
                             for x in (cos(p)*cos(h),cos(p)*sin(h),sin(p))))
    for cap in (4,12):
        triples = []
        for i in range(len(t)-2):
            u,v = t[i+1]-t[i],t[i+2]-t[i+1]
            assert min(u,v)>w
            groups = {labels[k] for k in order[i:i+3]}
            triples.append((i,groups,excess(u,v,vectors[i:i+3],cap)))
        for scope in ('all','within','crossing'):
            rows = [r for r in triples if scope=='all' or (scope=='within')==(len(r[1])==1)]
            omissions = [[r for r in rows if s not in r[1]] for s in series]
            for angle in (0,0.1,0.25,0.5,1,2,5):
                slack = 20*sin(radians(angle)/2)+1e-12
                failures = [(i,g) for i,g,x in rows if x>slack]
                count = [sum(x>slack for _,_,x in rest) for rest in omissions]
                free = disjoint = 0
                for i,_ in failures:
                    if i >= free:
                        free = i+3
                        disjoint += 1
                yield dict(cap=cap, scope=scope, degrees=angle, triples=len(rows),
                           violations=len(failures), series=len(set().union(*(g for _,g in failures))),
                           disjoint=disjoint, omit_min=min(count), omit_max=max(count),
                           necessary_deg=bound(rows), omit_min_deg=min(map(bound,omissions)),
                           omit_max_deg=max(map(bound,omissions)))


if __name__ == '__main__':
    rows = list(analyze(Path(sys.argv[1])))
    with (HERE/'accel.csv').open() as f:
        baseline = [r for r in csv.DictReader(f) if r['mode']=='proxy']
    for old, new in zip(baseline, (r for r in rows if not r['degrees']), strict=True):
        assert all(str(new[k])==old[k] for k in new.keys() & old.keys())
    with (HERE/'jitter.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
