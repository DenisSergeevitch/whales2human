"""Compare two continuation estimates, optionally with the historical #231 case list."""
import csv
import sys
from math import isfinite


def records(path,width):
    rows = {}
    with open(path,encoding="utf-8",newline="") as stream:
        for r in csv.reader(stream,delimiter="\t"):
            key = r[0],int(r[1])
            if len(r)!=width or key in rows:
                raise ValueError(("fields or duplicate",key))
            rows[key] = r
    if not rows:
        raise ValueError("No decisions")
    return rows


def check(left,right,old=None):
    a,b = records(left,13),records(right,13)
    if a.keys()!=b.keys():
        raise ValueError(("unmatched",sorted(a.keys()^b.keys())[:3]))
    gap = 0
    for key,x in a.items():
        y = b[key]
        if x[:8]!=y[:8] or x[12]!=y[12]:
            raise ValueError(("case",key,x,y))
        for i in range(8,12):
            v,w = float(x[i]),float(y[i])
            if not (isfinite(v) and isfinite(w) and 0<=v<=1 and 0<=w<=1 and abs(v-w)<=1e-7):
                raise ValueError(("probability",key,i,v,w))
            gap = max(gap,abs(v-w))
    print("Agreed",len(a),"decisions. Maximum absolute probability difference",gap)
    if old:
        z = records(old,15)
        if a.keys()!=z.keys():
            raise ValueError("Changed sample relative to #231")
        for key,x in a.items():
            prev = z[key]
            if prev[:5]!=x[:5] or (prev[8]!="NA")!=bool(int(x[5])) or int(x[6])!=-int(prev[9]):
                raise ValueError(("changed decision",key))
        print("Matched #231 eligibility, positions, availability flags and phase directions.")


if __name__ == "__main__":
    check(*sys.argv[1:])
