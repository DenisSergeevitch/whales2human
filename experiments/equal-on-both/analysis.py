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


from itertools import pairwise


def marks(g):
    return {j for j,(x,y) in enumerate(pairwise(g)) if 48*(x+y) <= 100*x <= 52*(x+y)}


scores = []
example = None
for day,group in cells(paired(),2):
    left = [marks(a) for _,a,_ in group]
    right = [marks(b) for _,_,b in group]
    n = len(left)
    joint = sum(len(a & b) for a,b in zip(left,right))
    all_combinations = sum(len(a & b) for a in left for b in right)
    ca,cb = Counter(i for a in left for i in a),Counter(i for b in right for i in b)
    assert all_combinations == sum(ca[k]*cb[k] for k in ca)
    for i,(ids,a,b) in enumerate(group):
        if left[i]!=right[i] and example is None:
            example = ids
        exchanged = Fraction(sum(len(left[i] & t) for j,t in enumerate(right) if j!=i),n-1)
        scores.append((day,len(a)-1,len(left[i]),len(right[i]),len(left[i]&right[i]),
                       exchanged,int(bool(left[i] | right[i])),int(left[i]!=right[i])))

print("first disagreement (line numbers)",example)
print("pairs, positions, A, B, joint, expected, any, disagree, all equal, scores and gain (points)")
for label,rows in panels(scores):
    pos,a,b,hit,exp,any_marks,diff = map(sum,zip(*(z[1:] for z in rows)))
    rates = [round(float(200*z/(a+b)),5) for z in (hit,exp,hit-exp)] if a+b else ["undefined"]
    print(label,len(rows),pos,a,b,hit,round(float(exp),4),any_marks,diff,len(rows)-diff,*rates)
