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


from itertools import combinations, accumulate


def fits(a,b):
    x,y = list(accumulate(a,initial=0)), list(accumulate(b,initial=0))
    spans = [(x[j]-x[i],y[j]-y[i]) for i,j in combinations(range(len(x)),2)]
    limit = 1_000_000
    low = max(Fraction(t-limit,s) for s,t in spans)
    high = min(Fraction(t+limit,s) for s,t in spans)
    def check(lo,hi):
        l,h = max(low,lo),min(high,hi)
        if l<=h:
            residual = [v-l*u for u,v in zip(x,y)]
            assert max(residual)-min(residual) <= limit
        return int(l<=h)
    shift = check(1,1)
    assert shift == (max(v-u for u,v in zip(x,y))-min(v-u for u,v in zip(x,y))<=limit)
    return shift,check(Fraction(98,100),Fraction(102,100)),check(low,high)


assert fits([100000000]*4,[101000000]*4)==(0,1,1)
assert fits([100000000]*4,[104000000]*4)==(0,0,1)
data = paired()
result, examples = [], {}
for day,tags,ids,a,b,_ in data:
    if len(a)==len(b) and len(a)>=4:
        values = fits(a,b)
        examples.setdefault(values,ids)
        result.append((day,*values))
print("count exclusions",len(data)-len(result),"example lines",examples)
print("n, shift, stretch, unrestricted, rescued, original failures, rescued share")
for name,rows in panels(result):
    x,y,z = map(sum,zip(*(row[1:] for row in rows)))
    print(name,len(rows),x,y,z,y-x,len(rows)-x,
          round((y-x)/(len(rows)-x),6) if x<len(rows) else "undefined")
