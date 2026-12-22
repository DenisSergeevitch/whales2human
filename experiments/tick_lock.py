"""Measure third-click dispersion and the exact re-pairing reference in two archives."""
import argparse
from bisect import bisect_right
from collections import Counter, defaultdict
import csv
from datetime import date
from decimal import Decimal
from hashlib import sha256
from itertools import accumulate, combinations
from pathlib import Path
from random import Random
from statistics import fmean, quantiles

DIGESTS = {
    "S782M": "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
    "S02": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
}
NS_PER_MS = 1_000_000
NA = ("", "NA", "#N/A")


def read(source, path):
    if sha256(path.read_bytes()).hexdigest() != DIGESTS[source]:
        raise ValueError(f"Unexpected {source} source")
    counts = Counter()
    seen = set()
    rows = []
    with path.open(encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            counts["rows"] += 1
            if r["nclicks"] != "4":
                continue
            counts["four"] += 1
            if source == "S782M":
                d = date(int(r["year"]), int(r["month"]), int(r["day"]))
                unit, key, label = r["file"], r["codanum"], r["codatype"]
            else:
                try:
                    d = date.fromisoformat(r["date"])
                except ValueError:
                    counts["bad-date"] += 1
                    continue
                unit, key, label = r["grpvar"], (d, r["grpvar"], r["coda_number"]), r["coda_type"]
            if unit in NA or r["loc"] in NA:
                counts["bad-key"] += 1
                continue
            if key in seen:
                raise ValueError(f"Duplicate {source} row key")
            seen.add(key)
            fields = [r["ICI"+str(i)] for i in (1,2,3)]
            if any(x in NA or not Decimal(x).is_finite() or Decimal(x)<=0 for x in fields):
                counts["bad-gap"] += 1
                continue
            values = [Decimal(x)*10**9 for x in fields]
            assert all(v==int(v) for v in values)
            if label in NA:
                counts["no-type"] += 1
            rows.append((d,r["loc"],unit,label,tuple(map(int,values))))
    print(source,dict(counts),"eligible",len(rows))
    return rows


def stats(seq):
    columns = [[],[],[],[]]
    for (a,b,c),(u,v,w) in combinations(seq,2):
        for col,diff in zip(columns,(a-u,b-v,a+b-u-v,a+b+c-u-v-w)):
            col.append(abs(diff))
    first, second = columns[:2]
    second.sort()
    prefix = list(accumulate(second,initial=0))
    # For each |difference of first intervals|, sum max(x,y) over
    # all differences y of the second intervals, counting multiplicity.
    total = 0
    for x in first:
        k = bisect_right(second,x)
        total += k*x + prefix[-1]-prefix[k]
    n = len(first)
    return (*[sum(v)/(n*NS_PER_MS) for v in columns], total/(n*n*NS_PER_MS))


def mean(rows):
    return tuple(map(fmean,zip(*rows)))


def report(source, data, typed, out):
    pool = defaultdict(list)
    for d,loc,u,t,g in data:
        if not typed or t not in NA:
            pool[d,loc,u,t if typed else "*"].append(g)
    units = defaultdict(list)
    used = pairs = 0
    for key,seq in sorted(pool.items()):
        if len(seq)<2:
            continue
        values = stats(seq)
        out.writerow([source,*key,len(seq),*values])
        units[key[:3]].append(values)
        used += len(seq)
        pairs += len(seq)*(len(seq)-1)//2
    visits,years = defaultdict(list),defaultdict(list)
    for (day,region,u),v in units.items():
        visits[day,region].append(mean(v))
    for (day,region),v in visits.items():
        years[day.year].append(mean(v))
    print(source,"typed" if typed else "ignore types",
          "calls pairs cells units visits dates years",used,pairs,
          sum(map(len,units.values())),len(units),len(visits),len(set(d for d,r in visits)),len(years))
    vectors = []
    for y,v in sorted(years.items()):
        a,b,ab,abc,shuffled = mean(v)
        vectors.append((a,b,ab,abc,shuffled))
        if typed:
            print(y,len(v),*[round(x,6) for x in (a,b,ab,abc,shuffled)])
    a,b,ab,abc,shuffled = mean(vectors)
    print("second standalone-B third fourth permuted original-reference",a,b,ab,abc,shuffled,(a+abc)/2)
    rng = Random(37840)
    draws = [rng.choices(range(len(vectors)),k=len(vectors)) for _ in range(9999)]
    for label,j in [("second",0),("fourth",3),("permuted",4)]:
        gain = [r[j]-r[2] for r in vectors]
        ci = quantiles([fmean(gain[i] for i in sample) for sample in draws],n=40)
        omit = [(sum(gain)-v)/(len(gain)-1) for v in gain]
        print(label,"gain wins CI omit",fmean(gain),sum(x>1e-12 for x in gain),ci[0],ci[-1],min(omit),max(omit))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("med",type=Path)
    p.add_argument("pac",type=Path)
    p.add_argument("--details",type=Path,required=True)
    args = p.parse_args()
    with args.details.open("x",newline="") as f:
        out = csv.writer(f,delimiter="\t")
        out.writerow("source date region unit type n second B third fourth permuted".split())
        for source,path in zip(DIGESTS,(args.med,args.pac)):
            rows = read(source,path)
            for typed in [True,False]:
                report(source,rows,typed,out)


if __name__=="__main__":
    main()
