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


def verify(selected):
    p,q,r,s = [defaultdict(list) for _ in range(4)]
    by_count = defaultdict(lambda: [[], []])
    for day,_,t in selected:
        a,b,c,d,e,f = t[:6]
        jump = 5*abs(c-d) >= min(c,d)
        by_count[day,len(t)][int(jump)].append(abs(log(f)-log(e))-abs(log(a)-log(b)))
        if jump:
            direction = sign(d-c)
            p[day].append(tuple((1+direction*y)/2 for y in (sign(b-a),1,-1,sign(c-b),0)))
            pred = c-(d-c)
            q[day].append([abs(e-x)/10**6 for x in (max(pred,15*10**6),c,d,(c+d)/2)])
            side = lambda z: sign(Fraction(z,c)-Fraction(d,z))
            r[day].append([(1+side(f)*side(x))/2 for x in (d,c,e)])
    for (day,_),(stable,step) in by_count.items():
        if stable and step:
            s[day].append([mean(step),0,mean(stable)])
    return p,q,r,s


for zone,path in enumerate(sys.argv[1:4]):
    for label,limit,sizes in (("main",2000000,range(7,11)),("all",None,range(7,11)),
                              ("inclusive",2000001,range(7,11)),("seven",2000000,[7]),
                              ("longer",2000000,range(8,11))):
        print("S0"+str(zone+1),label)
        show(verify(sample(Path(path),zone,limit,sizes)))
