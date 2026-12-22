"""Independent S02 grouping with rational probabilities of no detection."""
from collections import Counter, defaultdict
import csv
from datetime import datetime
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from math import prod
from pathlib import Path
from statistics import mean
import sys


def chance(h, n):
    k = min(20, n)
    if n-h < k:
        return Fraction(1)
    return 1-prod(Fraction(n-h-j,n-j) for j in range(k))


def cohort(path):
    if sha256(path.read_bytes()).hexdigest() != "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf":
        raise ValueError(path)
    calendar = defaultdict(lambda: defaultdict(list))
    with path.open(encoding="utf-8-sig") as f:
        reader = csv.reader(f)
        next(reader)
        for r in reader:
            try:
                day = datetime.strptime(r[6], "%Y-%m-%d").date()
            except ValueError:
                continue
            if not r[0] or r[0]=="#N/A" or int(r[10])<3 or min(map(Fraction,r[12:14]))<=0:
                continue
            calendar[r[0]][day.year].append((r[2],r[4],day))
    return calendar


def screen(units):
    strata = defaultdict(list)
    for clan, years in units.items():
        calendar = sorted(years)
        for start,end in zip(calendar,calendar[1:]):
            records = defaultdict(list)
            for label, area, day in years[start]:
                if label and label!="#N/A":
                    records[label].append((area, day))
            later = Counter(r[0] for r in years[end])
            for label,v in records.items():
                n = len(v)
                if n<3:
                    continue
                places, dates = map(set,zip(*v))
                rate = (int(later[label] > 0), chance(later[label],later.total()))
                band = 5 if n<=5 else 10 if n<=10 else 20 if n<=20 else 21
                for exact, key in ((True,n),(False,band)):
                    strata[exact,clan,start,end,key].append((label,places,n,len(dates),rate))
    return strata


def contrast(strata, exact):
    scored = []
    for key, types in strata.items():
        if key[0] != exact:
            continue
        single = [t[-1] for t in types if len(t[1])==1]
        broad = [t[-1] for t in types if len(t[1])>=2]
        if single and broad:
            scored.append([mean(x[j] for x in broad)-mean(x[j] for x in single) for j in (0,1)])
    print("screen exact",exact,"strata and effects",len(scored),*[float(mean(v)) for v in zip(*scored)])


def pairs(strata, units):
    matched = {}
    for (exact,clan,start,end,band),rows in strata.items():
        if exact:
            continue
        for a,b in combinations(rows,2):
            s,w = sorted((a,b),key=lambda u:len(u[1]))
            if len(s[1])!=1 or len(w[1])<2 or abs(s[3]-w[3])>1:
                continue
            if not Fraction(2,3) <= Fraction(w[2],s[2]) <= Fraction(3,2):
                continue
            labels = [t for t,p,d in units[clan][end] if p not in w[1] and p not in s[1]]
            if len(labels)<20:
                continue
            x,y = (chance(labels.count(t[0]),len(labels)) for t in (w,s))
            matched[clan,start,end,w[0],s[0]] = (w[2],s[2],w[3],s[3],len(labels),
                                                x,y,w[-1][1],s[-1][1])
    return matched


def verify(path, all_pairs):
    expected = all_pairs.copy()
    with path.open(newline="") as f:
        reader = csv.reader(f,delimiter="\t")
        next(reader)
        for row in reader:
            key = (row[0],int(row[1]),int(row[2]),row[3],row[4])
            saved = expected.pop(key)
            if tuple(map(int,row[5:10])) != saved[:5] or len(row)!=14:
                raise ValueError(key)
            if not all(abs(float(x)-float(y))<1e-13 for x,y in zip(row[10:],saved[5:])):
                raise ValueError(key)
    if expected:
        raise ValueError("missing pairs")
    print("pairs verified",len(all_pairs))


def main():
    units = cohort(Path(sys.argv[1]))
    strata = screen(units)
    contrast(strata,False)
    contrast(strata,True)
    all_pairs = pairs(strata,units)
    verify(Path(sys.argv[2]), all_pairs)
    print("same follow-up size",sum(len(units[k[0]][k[2]])==v[4] for k,v in all_pairs.items()))
    for flag in ("primary","exact counts","exact days"):
        aggregates = defaultdict(list)
        for k,v in all_pairs.items():
            if flag=="exact counts" and v[0]!=v[1] or flag=="exact days" and v[2]!=v[3]:
                continue
            aggregates[k[:2]].append(v[5]-v[6])
        if aggregates:
            val = mean(mean(x) for x in aggregates.values())
            print(flag, sum(map(len,aggregates.values())),len(aggregates),float(val))


if __name__ == "__main__":
    main()
