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


def cells(rows, minimum):
    grouped = defaultdict(list)
    for d,tags,ids,a,b,_ in rows:
        if len(a)==len(b):
            grouped[d,tags,len(a)+1].append((ids,a,b))
    sizes = [len(x) for x in grouped.values()]
    print("different lengths",len(rows)-sum(sizes),"too few competitors",
          sum(n for n in sizes if n<minimum))
    for key,pairs in sorted(grouped.items()):
        if len(pairs)>=minimum:
            print("cell",*key,len(pairs))
            yield key[0],pairs


def classify(x, pool, target):
    s = sum(x)
    def distance(y):
        t = sum(y)
        return sum(abs(Fraction(i,s)-Fraction(j,t)) for i,j in zip(x,y))
    distances = list(map(distance,pool))
    best = min(distances)
    winners = [j for j,d in enumerate(distances) if d==best]
    # Compare raw integer numerators by cross multiplication.
    numerators = [sum(abs(i*sum(y)-j*s) for i,j in zip(x,y)) for y in pool]
    k = winners[0]
    differences = [a*sum(pool[k])-numerators[k]*sum(y) for a,y in zip(numerators,pool)]
    assert min(differences)==0 and winners==[j for j,v in enumerate(differences) if v==0]
    return int(winners==[target]),int(len(winners)>1)


groups = list(cells(paired(),5))
for reverse in [False,True]:
    results, examples = [], {}
    for day,group in groups:
        ids, left, right = zip(*group)
        if reverse:
            left,right = right,left
        ordered = list(right)
        sorted_pool = list(map(sorted,right))
        for i,x in enumerate(left):
            a,ta = classify(x,ordered,i)
            b,tb = classify(sorted(x),sorted_pool,i)
            examples.setdefault((a,b),ids[i])
            results.append((day,a,b,ta,tb,a*(1-b),b*(1-a),Fraction(1,len(group))))
    print("B searches A" if reverse else "A searches B", "examples (ordered, sorted)",examples)
    print("n, two hit counts, two tie counts, order only, sorted only, chance hits, gain (points)")
    for name,subset in panels(results):
        a,b,t,u,x,y,c = map(sum,zip(*(z[1:] for z in subset)))
        print(name,len(subset),a,b,t,u,x,y,round(float(c),4),round(100*(a-b)/len(subset),5))
