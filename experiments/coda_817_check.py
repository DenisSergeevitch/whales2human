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


def pairing(g):
    a,b,c,d = g
    z = [abs(a+b-c-d), abs(a+c-b-d), abs(a+d-b-c)]
    leaders = [i for i in range(3) if all(z[i]>=x for x in z)]
    return [1/len(leaders) if i in leaders else 0 for i in range(3)]+[1/3]


def verify(selected):
    out = [defaultdict(list) for _ in range(6)]
    for day,_,g in selected:
        a,b,c,d = g
        total = sum(g)
        u,v = a+b,c+d
        longer, shorter = sorted([(u,abs(a-b)),(v,abs(c-d))],reverse=True)
        def change(relative):
            def score(t):
                return Fraction(t[1],t[0] if relative else 1)
            return .5 if u==v else .5+.5*sign(score(shorter)-score(longer))
        out[0][day].append(pairing(g))
        out[1][day].append([change(True),.5])
        out[2][day].append([.5+.5*sign(d-c)*t for t in (sign(b-a),1,-1,sign(v-u),0)])
        span = b+c
        edge = Fraction(span,a+d)
        even = min(span,max(0,Fraction(total,2)-a))
        out[3][day].append([abs(b-y)/span for y in (edge*a,span/2,edge*d,even)])
        slope = sum((2*i-3)*z for i,z in enumerate(g))
        y = [Fraction(z)-Fraction(total,4)-Fraction(2*i-3,20)*slope for i,z in enumerate(g)]
        out[4][day].append(pairing(y))
        out[5][day].append([change(False),.5])
    return out


for zone,path in enumerate(sys.argv[1:4]):
    for label,limit in (("main",2000000),("all",None),("inclusive",2000001)):
        print("S0"+str(zone+1),label)
        show(verify(sample(Path(path),zone,limit,[5])))
