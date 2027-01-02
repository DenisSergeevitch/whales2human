"""Print paired dawn comparisons. Python 3.10+, standard library."""
import csv
from collections import Counter, defaultdict
from datetime import date, timedelta
from fractions import Fraction as F
from hashlib import sha256
from math import comb, sqrt
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "twilight/pieces"
FILES = {
    "dep02_s3.csv": "742026c248cb4e24d245d3f71bfa3e4603b8b40e4ba658cfabd34b32f70826f7",
    "dep02_s9_2.csv": "8d06a38ab48dd587e1c354c40a7a9c157ed618161f794d43701010c00588f253",
}
START, END = date(2018,11,6), date(2019,5,6)
SLOTS = list(map(F, "-2.1 -1.5 -0.60 -0.45 -0.30 -0.15 0.75 1.35".split()))


def read(name, digest):
    data = (ROOT/name).read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
    if sha256(data).hexdigest() != digest:
        raise ValueError(name)
    rows = list(csv.DictReader(data.decode().splitlines()))
    days = defaultdict(list)
    for r in rows:
        day = date.fromisoformat(r["date"])
        if START <= day <= END:
            days[day].append(r)
    good = {}
    for d, group in days.items():
        group.sort(key=lambda r: F(r["offset_h"]))
        if ([F(r["offset_h"]) for r in group] == SLOTS
                and all(F(r["sec"]) > 0 for r in group)):
            good[d] = group
    print(name, "rows, in span, complete dates", len(rows), sum(map(len,days.values())),len(good))
    return good


def stat(group, mode):
    values = []
    for row in group:
        count = F(row["sperm"])
        if mode == "noise":
            values.append(F(row["noise"]))
        elif mode == "crowd":
            values.append(int(count > 4*F(row["sec"])))
        else:
            values.append(int(count >= 3))
    before, mid, after = sum(values[:2]), sum(values[2:6]), sum(values[6:])
    if mode == "before":
        return F(2*before-mid,4)
    if mode == "after":
        return F(2*after-mid,4)
    if mode == "all":
        return F(sum(values),8)
    return F(before+after-mid,4)


def decision(w,n):
    tail = F(sum(comb(n,k) for k in range(w,n+1)),2**n)
    return tail, tail <= F(1,20) and w-1 > n-w


def sensitivity(n,p):
    return sum(comb(n,w)*p**w*(1-p)**(n-w)
               for w in range(n+1) if decision(w,n)[1])


def summarize(mode="dip", size=4, shift=0, detail=False):
    x,y = [{d:stat(site[d],mode) for d in common} for site in sites]
    scores = defaultdict(F)
    paired = []
    ties = 0
    for a in sorted(common):
        block, pos = divmod((a-START).days-shift,size)
        b = a+timedelta(days=1)
        if pos%2 or b not in common:
            continue
        change = (x[a]-x[b])*(y[a]-y[b])
        scores[block] += change
        paired.extend([a,b])
        ties += change==0
        if detail:
            print(a,b,block,*(int(4*v) for v in (x[a],x[b],y[a],y[b])),
                  int(16*change), sep=",")
    votes = Counter((s>0)-(s<0) for s in scores.values())
    w,l = votes[1],votes[-1]
    n = w+l
    tail,passed = decision(w,n)
    same = sum(x[a]*y[a] for a in paired)
    print(mode,size,shift,"pairs, tied pairs, W L T, tail, pass",
          len(paired)//2,ties,w,l,votes[0],round(float(tail),6),passed)
    if detail:
        print("means",*[float(sum(u[a] for a in paired)/len(paired)) for u in (x,y)])
        print("matched, swapped",float(same/len(paired)),float((same-sum(scores.values()))/len(paired)))
        print("excluded",*[START+timedelta(days=i) for i in range((END-START).days+1)
                          if START+timedelta(days=i) not in paired])
        z,p = 1.96,w/n
        width = z*sqrt(n*p*(1-p)+z*z/4)
        print("Wilson",*[(w+z*z/2+s*width)/(n+z*z) for s in (-1,1)])
        print("null, recovery",*[float(sensitivity(n,q)) for q in (F(1,2),F(3,4))])
        print("delete-one win margins",sorted({w-l-sign for sign in votes}))


if __name__ == "__main__":
    sites = [read(k,v) for k,v in FILES.items()]
    common = set(sites[0]) & set(sites[1])
    print("common complete dates",len(common))
    print("first,second,block,S3a,S3b,S9a,S9b,product")
    summarize(detail=True)
    for shift in range(1,4):
        summarize(shift=shift)
    summarize(size=8)
    for mode in ("before","after","all","noise","crowd"):
        summarize(mode)
