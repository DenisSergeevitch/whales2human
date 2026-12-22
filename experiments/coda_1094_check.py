"""T-1094. Independent reader and exact rational grid windows."""
import csv
import hashlib
import sys
from collections import defaultdict
from datetime import date
from fractions import Fraction
from pathlib import Path
from statistics import mean

PINS = (
    "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
)


def sample(p, zone, limit):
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
                if not 2005<=day.year<=2012:
                    continue
                length = int(r[2])
            else:
                try:
                    day = date.fromisoformat(r[h.index("date")])
                except ValueError:
                    continue
                if str(day.year) != r[h.index("year")]:
                    continue
                length = int(r[h.index("nclicks")])
            if length!=5:
                continue
            t = tuple(round(float(s or '0')*10**9) for s in r[ix:ix+length-1])
            if any(x < 15000000 for x in t):
                continue
            bag = seen[day,length]
            if limit and any(all(-limit < v-w < limit for v,w in zip(t,u)) for u in bag):
                continue
            bag.append(t)
            yield day, line, t


def nearest(x):
    q,r = divmod(x,1_000_000)
    return q+int(r>=500_000)


def outcomes(lo,hi):
    result = []
    for c in (Fraction(2,3),Fraction(61,100),Fraction(73,100)):
        pos = hi*c
        left = pos-1
        right = pos+1
        actual = int(left<=lo<=right)
        near = sum(left<=other<=right for offset in range(3,9)
                   for other in (lo-offset,lo+offset))
        local = Fraction(near,12)
        result.extend([actual,local,actual-local])
    return result


def fmt(v):
    return ' '.join(f'{float(x):.8f}' for x in v)


def average(v):
    return tuple(map(mean,zip(*v)))


def replay(zone,path,variant):
    byday = defaultdict(list)
    limit = 2_000_000 if variant=='main' else 0
    for d,line,vec in sample(path,zone,limit):
        a,b = nearest(vec[0]),nearest(vec[2])
        if a>=100 or b>=100:
            byday[d].append(outcomes(min(a,b),max(a,b)))
    latest = sorted(byday,reverse=True)
    n = len(latest)//2
    for name,days in (('early',latest[n:]),('late',latest[:n])):
        x = [average(byday[d]) for d in days]
        print('S0'+str(zone+1),variant,name,'rows',sum(len(byday[d]) for d in days),
              'dates',len(days),'range',min(days),max(days),'means',fmt(average(x)))
        print('raw hits',*[sum(t[i] for d in days for t in byday[d]) for i in (0,3,6)])
        vals = [(v[2],v[2]-v[5],v[2]-v[8]) for v in x]
        omit = [average(vals[:i]+vals[i+1:]) for i in range(len(vals))]
        print('leads',fmt(average(vals)),'omit min',fmt(map(min,zip(*omit))),
              'max',fmt(map(max,zip(*omit))))
        if name=='late':
            test = all(min(row)>0 for row in [*omit,average(vals)])
            print('decision','inadequate' if len(days)<10 else 'pass' if test else 'fail')


for zone in range(2):
    for variant in ('main','all'):
        replay(zone,Path(sys.argv[zone+1]),variant)
