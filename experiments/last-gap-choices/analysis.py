import csv
from collections import defaultdict, Counter
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import sys

CSV = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
PAIRS = "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"
DATES = {"sw078":"2015-03-19","sw090":"2015-03-31","sw091":"2015-04-01",
         "sw119":"2014-04-29","sw133":"2016-05-12"}


def table(path, pin):
    raw = Path(path).read_bytes()
    if sha256(raw).hexdigest() != pin:
        raise ValueError("Unexpected input")
    return list(csv.DictReader(raw.decode().splitlines()))


def ticks(s):
    x = Decimal(s)*10**9
    assert int(x) == x
    return int(x)


def paired():
    events = dict(enumerate(table(sys.argv[1],CSV),2))
    source = Path(__file__).resolve().parents[2]/"tools"/"coda-pairs.csv"
    links = [r for r in table(source,PAIRS) if r["table"]=="dialogues"]
    counts = Counter(int(r[k]) for r in links for k in ["line","other_line"])
    omitted, kept = Counter(), []
    for r in links:
        ids = int(r["line"]), int(r["other_line"])
        if max(counts[i] for i in ids)>1 or int(r["part"]):
            omitted["outside two single views"] += 1
            continue
        ids = tuple(sorted(ids,key=lambda i:events[i]["REC"][:6]))
        tags = tuple(events[i]["REC"][:6] for i in ids)
        assert tags[0] < tags[1] and tags[0][:5] == tags[1][:5]
        if set(ids) & {52,129,3514}:
            omitted["flagged line"] += 1
            continue
        g = tuple(tuple(ticks(events[i][f"ICI{k}"])
                        for k in range(1,int(events[i]["nClicks"]))) for i in ids)
        if any(len(v)<2 or min(v)<15_000_000 for v in g):
            omitted["count or short gap"] += 1
            continue
        start = tuple(ticks(events[i]["TsTo"]) for i in ids)
        kept.append((DATES[tags[0][:5]],tags,ids,*g,start))
    print("dialogue rows",len(events),"links",len(links),"linked lines",len(counts),
          "excluded links",dict(omitted),"kept pairs",len(kept))
    print("pairs before study restrictions",sorted(Counter(r[0] for r in kept).items()))
    return kept


def panels(rows):
    yield "all",rows
    for day in sorted({x[0] for x in rows}):
        yield day,[x for x in rows if x[0]==day]
        yield "omit "+day,[x for x in rows if x[0]!=day]
    yield "omit adjacent",[x for x in rows if x[0] not in ("2015-03-31","2015-04-01")]


from math import log, isclose
from statistics import mean,median


def ratio(g):
    return log(g[-1]/median(g[:-1]))


def bound(rows):
    by_date = defaultdict(list)
    for d,x,a,b in rows:
        by_date[d].append((x,a,b))
    centred = []
    date_min, date_max = [], []
    for values in by_date.values():
        centre = mean(x for x,a,b in values)
        z = [(x-centre,a,b) for x,a,b in values]
        centred.extend(z)
        sums = [sum(r[0]*r[i] for r in z) for i in [1,2]]
        date_min.append(min(sums))
        date_max.append(max(sums))
    denom = sum(x*x for x,_,_ in centred)
    if denom==0:
        return ["undefined"]
    def fit(which):
        # Recompute coefficients after choosing one view per pair.
        residual = []
        for values in by_date.values():
            m = mean(x for x,_,_ in values)
            xy = [(x,which(x-m,a,b)) for x,a,b in values]
            y0 = mean(y for x,y in xy)
            residual.extend((x-m,y-y0) for x,y in xy)
        return sum(x*y for x,y in residual)/sum(x*x for x,y in residual)
    first = fit(lambda x,a,b:a)
    second = fit(lambda x,a,b:b)
    low = fit(lambda x,a,b:min(a,b) if x>=0 else max(a,b))
    high = fit(lambda x,a,b:max(a,b) if x>=0 else min(a,b))
    radius = sum(abs(x*(a-b)) for x,a,b in centred)/(2*denom)
    mid = (first+second)/2
    assert isclose(mid-radius,low,abs_tol=1e-10) and isclose(mid+radius,high,abs_tol=1e-10)
    return [round(v,6) for v in (first,second,low,high,sum(date_min)/denom,sum(date_max)/denom)]


data = paired()
sample = [(d,log(len(a)),ratio(a),ratio(b)) for d,_,_,a,b,_ in data
          if 3<=len(a)<=9 and len(a)==len(b)]
print("count exclusions",len(data)-len(sample))
print("n, lengths, A, B, min, max, date min, date max")
for name,z in panels(sample):
    print(name,len(z),len(set(x for d,x,a,b in z)),*bound(z))
