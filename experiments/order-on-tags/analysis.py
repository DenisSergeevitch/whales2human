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


from itertools import combinations
from functools import cache


def cover(edges):
    # A cover must take at least one endpoint of the chosen edge.
    @cache
    def minimum(e):
        if not e:
            return 0
        return 1 + min(minimum(tuple(f for f in e if i not in f)) for i in e[0])
    n = minimum(tuple(sorted(edges)))
    # Independent search: exhaust vertex subsets in ascending size.
    touched = sorted(set().union(*edges))
    check = next(k for k in range(len(touched)+1)
                 if any(all(i in take or j in take for i,j in edges)
                        for take in combinations(touched,k)))
    assert n == check
    return n


def conflicts(x,y,margin):
    a,b = [v-u for u,v in zip(x,y)]
    return min(abs(a),abs(b))<=margin or a*b < 0


assert cover({(0,1),(0,2),(1,2)})==2
assert cover({(0,1),(0,2),(0,3)})==1
groups = defaultdict(list)
for day,tags,ids,a,b,t in paired():
    end = (t[0]+sum(a), t[1]+sum(b))
    groups[day,tags].append((ids,t,end))

for margin in [0,5_000_000]:
    counts = []
    print("minimum separation in ns",margin)
    for (day,tags),group in sorted(groups.items()):
        starts,ends = set(),set()
        for i,j in combinations(range(len(group)),2):
            if conflicts(group[i][1],group[j][1],margin):
                starts.add((i,j))
            if conflicts(group[i][2],group[j][2],margin):
                ends.add((i,j))
        edges = starts | ends
        counts.append((day,len(group),len(starts),len(ends),len(edges),cover(edges)))
        for i,j in sorted(edges):
            print("lines",*tags,group[i][0],group[j][0],"start and end conflict flags",
                  int((i,j) in starts),int((i,j) in ends))
    print("pairs, start conflicts, end conflicts, either, minimum removed, retained fraction")
    for name,rows in panels(counts):
        n,s,e,b,k = map(sum,zip(*(x[1:] for x in rows)))
        print(name,n,s,e,b,k,round((n-k)/n,6))
