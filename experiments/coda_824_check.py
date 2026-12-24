"""Independent reader using integer doses of 1 ns and CSV column positions."""
import csv
import hashlib
import sys
from collections import defaultdict
from datetime import date
from fractions import Fraction
from math import log
from pathlib import Path
from statistics import mean

PINS = (
    "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
    "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d",
)


def sample(p, zone, limit, sizes):
    if hashlib.sha256(p.read_bytes()).hexdigest() != PINS[zone]:
        raise ValueError(p)
    seen = defaultdict(list)
    with p.open(encoding='utf-8-sig') as f:
        records = csv.reader(f)
        h = next(records)
        ix = h.index("ICI1")
        for line,r in enumerate(records,2):
            if zone == 0:
                day = date(*reversed(list(map(int,r[1].replace('-','/').split('/')))))
                if day.year > 2012:
                    continue
                length = int(r[2])
            elif zone == 1:
                try:
                    day = date.fromisoformat(r[h.index("date")])
                except ValueError:
                    continue
                if str(day.year) != r[h.index("year")]:
                    continue
                length = int(r[h.index("nclicks")])
            else:
                day = date.fromisoformat(r[h.index("date")])
                length = 26-next(j for j,s in enumerate(reversed(r[ix:ix+25])) if float(s or 0))
            if length not in sizes:
                continue
            t = tuple(round(float(s or '0')*10**9) for s in r[ix:ix+length-1])
            if any(x < 15000000 for x in t):
                continue
            bag = seen[day,length]
            if limit and any(all(-limit < v-w < limit for v,w in zip(t,u)) for u in bag):
                continue
            bag.append(t)
            yield day, line, t


def average(rows):
    return tuple(map(mean,zip(*rows)))


def show(panel):
    for n,b in enumerate(panel,1):
        v = average([average(rows) for rows in b.values()])
        print("H"+str(n),"n",sum(map(len,b.values())),"dates",len(b),"means",
              *(f"{float(x):.6f}" for x in v))


def sign(x):
    return (x>0)-(x<0)

from statistics import median


def independent(t,pool):
    def keys(v):
        x,y=log(v[0]),log(v[-1])
        return x,y,x+y,y-x
    a,b,s,r=keys(t)
    scores=[(abs(a-x)+abs(b-y),abs(s-z),abs(r-u)) for x,y,z,u in map(keys,pool)]
    # Exact rational re-ranking of floating contenders handles all nearest ties.
    def distance(p,j):
        A,B=Fraction(t[0],p[0]),Fraction(t[4],p[4])
        fold=lambda z:max(z,1/z)
        return (fold(A)*fold(B),fold(A*B),fold(A/B))[j]
    ix=[]
    for j,v in enumerate(zip(*scores)):
        floor=min(v)
        ix.append(min([i for i,w in enumerate(v) if w<=floor+1e-10],
                      key=lambda i:distance(pool[i],j)))
    def stats(x):
        return (log(sum(x[1:4]))-(log(x[0])+log(x[4]))/2,
                sign(x[3]-x[1]), int(x[1]<x[2]>x[3]),
                log(max(x[1:4]))-log(min(x[1:4])))
    import math
    x,y,z,w=zip(*map(stats,pool))
    u,v,p,m=stats(t)
    low=mean(z)
    def credit(value):
        return (0.5 if not value or not v else int(value==v))
    return ([abs(x[i]-u) for i in ix]+[abs(log(median(map(math.exp,x)))-u),abs(log(3)-u)],
            [credit(y[i]) for i in ix]+[credit(sign(mean(y))),credit(sign(r)),0.5],
            [float((p-(z[i]+low)/2)**2) for i in ix]+[float((p-low)**2)],
            [abs(w[i]-m) for i in ix]+[abs(median(w)-m),abs(m-abs(r))])


for zone,path in enumerate(sys.argv[1:4]):
    for limit,bar in [(2000001,0),(2000000,0),(0,0),(2000001,5000000)]:
        panel=[defaultdict(list) for _ in range(4)]
        groups=defaultdict(dict)
        for d,i,t in sample(Path(path),zone,limit,{6}):
            groups[d][i]=t
        for d,calls in groups.items():
            for i,g in calls.items():
                options=[v for j,v in calls.items() if j!=i and
                         (not bar or any(abs(a-b)>bar for a,b in zip(g,v)))]
                if len(options)>=4:
                    for section,values in zip(panel,independent(g,options)):
                        section[d].append(values)
        show(panel)
