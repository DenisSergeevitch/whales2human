"""Check the timing contest by independent reading, integer marks and unscaled QR."""
import argparse
import csv
from collections import Counter, defaultdict
from datetime import date
from hashlib import sha256
from math import log, sqrt
from fractions import Fraction
from math import lcm
from pathlib import Path
from statistics import pstdev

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
            if g[0]!=g[1] and min(g) > 0 and (not floor or min(g) >= Fraction(1,100)):
                raw.append((day, i, g))
    counts = Counter(k for k, *_ in raw)
    days, lines, x = zip(*(v for v in raw if counts[v[0]] > 1))
    return days, lines, encode(x)


def encode(rows):
    x,t,scale,cuts = [],[],[],[]
    for gaps in rows:
        clock = lcm(*(v.denominator for v in gaps))
        a,b,c,d,e = (int(v*clock) for v in gaps)
        t.append(int(abs(d+e-a-b)<abs(d+e-2*a)))
        boundary = Fraction(3*a+b,2*(b+c))
        sign = 1 if b>a else -1
        q = log(boundary)
        x.append([1.,log(a/clock),log(b/clock),log(c/clock),log((a+b+c)/clock),
                  0.,abs(b-a)/(a+b+c),sign,q,sign*q,abs(log(a*a/(b*c)))/2])
        scale.append(Fraction(d+e,b+c))
        cuts.append((boundary,sign))
    return np.array(x),np.array(t),scale,cuts


def empirical(values,queries):
    # Sweep through distinct exact fractions once, including all ties at once.
    freq = Counter(values)
    below,above = {},{}
    used = 0
    for v in sorted(set(values).union(q for q,s in queries)):
        below[v] = used
        used += freq[v]
        above[v] = len(values)-used
    return np.array([(above[q] if s>0 else below[q])/used for q,s in queries])


def fit(x,t,z):
    scale = np.array([pstdev(col) for col in x.T])
    scale[scale<1e-12]=1
    scale[0]=0
    q,r = np.linalg.qr(np.vstack([x,np.diag(sqrt(10)*scale)]))
    beta = np.linalg.solve(r,q[:len(t),:].T@t)
    return np.clip(z@beta,0,1)


def check(src,dst,train,test,stream):
    _,_,(x,t,bank,_) = train
    days,lines,(z,y,_,queries) = test
    order = defaultdict(list)
    for i,d in enumerate(days):
        order[d].append(i)
    w = z.copy()
    for block in order.values():
        for i,v in enumerate(block):
            w[v,-1] = z[block[(i+len(block)//2)%len(block)],-1]
    preds = []
    for cols in (list(range(7)),[*range(7),10],list(range(10)),list(range(11))):
        preds.append(fit(x[:,cols],t,z[:,cols]))
    preds.extend([fit(x,t,w),empirical(bank,queries)])
    actual = np.array(preds).T
    ref = []
    for line,truth in zip(lines,y):
        a,b,n,j,*values = next(stream)
        assert (a,b,int(n),float(j))==(src,dst,line,truth)
        ref.append([float(v) for v in values])
    np.testing.assert_allclose(actual,ref,atol=1e-10,rtol=0)
    losses = (actual-y[:,None])**2
    print(src,dst,len(y),np.max(abs(actual-ref)),
          *np.mean([losses[group].mean(0) for group in order.values()],axis=0))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("inputs",type=Path,nargs=4)
    p.add_argument("summary",type=Path)
    p.add_argument("--floor",action="store_true")
    args=p.parse_args()
    dates=set()
    data=[parse(path,j,dates,args.floor) for j,path in enumerate(args.inputs)]
    with args.summary.open() as f:
        tab=csv.reader(f,delimiter="\t")
        for s in range(2):
            for j in range(4):
                if j!=s:
                    check(NAMES[s],NAMES[j],data[s],data[j],tab)
        assert next(tab,None) is None
