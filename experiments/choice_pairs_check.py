"""Positional CSV parser, integer clocks, QR fits and exact tie check."""
import argparse
import csv
from collections import Counter, defaultdict
from datetime import date
from hashlib import sha256
from math import log, sqrt
from fractions import Fraction
from math import lcm
from pathlib import Path
from statistics import pstdev, median

import numpy as np


DIGESTS = (
    "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
    "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
    "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d",
)
NAMES = ("S01", "S02", "S782M", "S03")


def parse(path, j, pacific_dates, floor):
    assert sha256(path.read_bytes()).hexdigest() == DIGESTS[j]
    raw = []
    with path.open(encoding="utf-8-sig") as f:
        table = csv.reader(f)
        next(table)
        for i, r in enumerate(table, 2):
            try:
                if j == 0:
                    day = date(*reversed(list(map(int, r[1].replace("-", "/").split("/")))))
                elif j == 1:
                    day = date.fromisoformat(r[6])
                    pacific_dates.add(day)
                elif j == 2:
                    day = date(*map(int, r[15:18]))
                else:
                    day = date(int(r[12][:4]), int(r[12][4:6]), int(r[12][6:]))
                    if day in pacific_dates:
                        continue
                if j < 3 and int(r[(2, 10, 4)[j]]) < 6:
                    continue
                first = (4, 12, 6, 13)[j]
                g = list(map(Fraction, r[first:first+5]))
            except ValueError:
                continue
            if min(g) > 0 and (not floor or min(g) >= Fraction(1,100)):
                raw.append((day, i, g))

    return raw


def encode(rows,rule):
    data = []
    for day,line,g in rows:
        scale = 6*lcm(*(v.denominator for v in g))
        a,b,c,d,e = (int(v*scale) for v in g)
        s = a+b+c
        l,m,h = sorted((a,b,c))
        # Absolute mark positions instead of predicted gaps.
        j,k,u,v,w = (
            (b,b+c,c,2*c,-abs(log(a)-log(c))),
            ((3*c-b)//2,(7*c-3*b)//2,c,2*c,float(a<b<c or a>b>c)),
            (s//3,2*s//3,a,a+c,-abs(3*b-s)/(3*s)),
            ((l+m)//2,l+m,m,2*m,(h-m)/s)
        )[rule]
        if (j,k)==(u,v) or not (0<j<k and 0<u<v):
            continue
        x = [1.,log(a/scale),log(b/scale),log(c/scale),log(s/scale),
             abs(j-u)/s,abs(k-v)/s,(j-u)/s,(k-v)/s,int(j>u)-int(j<u),
             int(k>v)-int(k<v),abs(j-c)/s,abs(k-2*c)/s,abs(u-c)/s,abs(v-2*c)/s,w]
        win = abs(j-d)+abs(k-d-e)<abs(u-d)+abs(v-d-e)
        data.append((day,line,x,int(win),(Fraction(d,c),Fraction(e,c)),
                     tuple(Fraction(z,c) for z in (j,k,u,v))))
    count = Counter(r[0] for r in data)
    return list(zip(*(r for r in data if count[r[0]]>1)))


def benchmark(days,ratios,queries):
    group = defaultdict(list)
    for day,r in zip(days,ratios):
        group[day].append(r)
    clocks = []
    for row in group.values():
        a,b = map(median,zip(*row))
        clocks.append((a,a+b))
    # Double precision filter. Re-evaluate close comparisons in rationals.
    z,t = np.array(clocks,dtype=float).T
    out = []
    for j,k,u,v in queries:
        diff = (abs(z-float(j))-abs(z-float(u)))+(abs(t-float(k))-abs(t-float(v)))
        near = abs(diff)<1e-10*(1+z+t+float(j+k+u+v))
        wins = int(np.sum((diff<0)&~near))
        for idx in np.flatnonzero(near):
            a,b = clocks[idx]
            wins += abs(a-j)+abs(b-k)<abs(a-u)+abs(b-v)
        out.append(wins/len(clocks))
    return out


def fit(x,t,z):
    scale = np.array([pstdev(col) for col in x.T])
    scale[scale<1e-12]=1
    scale[0]=0
    q,r = np.linalg.qr(np.vstack([x,np.diag(sqrt(10)*scale)]))
    beta = np.linalg.solve(r,q[:len(t),:].T@t)
    return np.clip(z@beta,0,1)



def check(train,test,stream,src,dst):
    dates,_,x,t,bank,_ = train
    days,lines,z,y,_,queries = test
    x,t,z = map(np.asarray,(x,t,z))
    ix = defaultdict(list)
    for i,d in enumerate(days):
        ix[d].append(i)
    moved = z.copy()
    for seq in ix.values():
        for pos,i in enumerate(seq):
            moved[i,-1] = z[seq[(pos+len(seq)//2)%len(seq)],-1]
    small = [0,1,2,3,4,5,6,-1]
    preds = np.column_stack((fit(x[:,:7],t,z[:,:7]),fit(x[:,small],t,z[:,small]),
                             fit(x[:,:-1],t,z[:,:-1]),fit(x,t,z),fit(x,t,moved),
                             benchmark(dates,bank,queries),np.full(len(y),sum(t)/len(t))))
    maxerr = 0
    for i,line in enumerate(lines):
        row = next(stream)
        assert row[:4]==[src,dst,str(line),str(y[i])]
        delta = np.max(abs(preds[i]-np.array(row[4:],dtype=float)))
        assert delta < 1e-10,(src,dst,line,delta)
        maxerr = max(maxerr,delta)
    print(src,dst,len(y),maxerr)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs",nargs=4,type=Path)
    parser.add_argument("output",type=Path)
    parser.add_argument("--floor",action="store_true")
    args = parser.parse_args()
    pac = set()
    raw = [parse(p,i,pac,args.floor) for i,p in enumerate(args.inputs)]
    with args.output.open() as f:
        reader = csv.reader(f,delimiter="\t")
        for k in range(4):
            cohorts = [encode(rows,k) for rows in raw]
            for i in range(2):
                for j in range(4):
                    if i!=j:
                        check(cohorts[i],cohorts[j],reader,NAMES[i],NAMES[j])
        assert next(reader,None) is None
