"""Conservative chord remainder test for prescribed emission offsets."""
from fractions import Fraction as F
from pathlib import Path
from math import cos, sin
import csv
import runpy
import sys

HERE = Path(__file__).resolve().parent
axis = runpy.run_path(str(HERE/'axis.py'))
WIDTH = F(1,1000)+F(5,1495)-F(5,1505)


def fails(u, v, points, cap):
    # Exact rational comparisons using nanometre-rounded vectors.
    a,b,c = points
    d = [z-x for x,z in zip(a,c)]
    y = [z-x for x,z in zip(a,b)]
    norm = sum(t*t for t in d)
    proj = sum(t*s for t,s in zip(d,y))/norm if norm else F(0)
    fraction = min((u+WIDTH)/(u+v), max((u-WIDTH)/(u+v), proj))
    squared = sum((s-fraction*t)**2 for t,s in zip(d,y))
    return squared > (F(1,10**6)+cap*(u+WIDTH)*(v+WIDTH)/2)**2


def main(root):
    _,_,heads,pitches,labels = axis['load'](root)
    sample,positive = axis['M']['selected'](root)
    marks = [a for a,_ in sample.marks if a[1] in positive]
    assert [a[1] for a in marks] == list(labels)
    order = sorted(range(len(marks)), key=lambda i: marks[i][0])
    times = [marks[i][0]/1000 for i in order]
    groups = [labels[i] for i in order]
    vectors = []
    for i in order:
        h,p = heads[i], pitches[i]
        vectors.append(tuple(F(round(v*5*10**9),10**9)
                             for v in (cos(p)*cos(h),cos(p)*sin(h),sin(p))))
    rows = []
    for mode, points in [('proxy',vectors), ('fixed',[(F(5),F(0),F(0))]*len(times))]:
        for cap in (4,12):
            for scope in ('all','within','crossing'):
                total = abstain = disjoint = 0
                next_free = 0
                failures = []
                for i in range(len(times)-2):
                    tags = set(groups[i:i+3])
                    if scope != 'all' and (scope=='within') != (len(tags)==1):
                        continue
                    total += 1
                    u,v = times[i+1]-times[i], times[i+2]-times[i+1]
                    if min(u,v) <= WIDTH:
                        abstain += 1
                    elif fails(u,v,points[i:i+3],cap):
                        failures.append(tags)
                        if i >= next_free:
                            next_free = i+3
                            disjoint += 1
                omitted = [sum(k not in s for s in failures) for k in positive]
                rows.append([mode,cap,scope,total,abstain,len(failures),
                             len(set().union(*failures)),disjoint,min(omitted),max(omitted)])
    with (HERE/'accel.csv').open('w', newline='') as h:
        out = csv.writer(h, lineterminator='\n')
        out.writerow('mode cap scope triples abstain violations series disjoint omit_min omit_max'.split())
        out.writerows(rows)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
