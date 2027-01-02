"""One fixed alternative to the original dialogue copy selection."""
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import combinations
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score


def roster(rows, excluded):
    times = defaultdict(lambda: defaultdict(list))
    for line, row in enumerate(rows,2):
        if line not in excluded:
            times[row["REC"]][int(row["Whale"])].append(Decimal(row["TsTo"]))
    pairs, hits = set(), set()
    for rec, groups in times.items():
        for a,b in combinations(sorted(groups),2):
            key = rec,a,b
            pairs.add(key)
            if any(abs(x-y)<Decimal("0.1") for x in groups[a] for y in groups[b]):
                hits.add(key)
    return {key[0] for key in pairs},pairs,hits


events = score.read(sys.argv[1],"1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2")
links = score.read(sys.argv[2],"61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b")
edges = [(int(r["line"]),int(r["other_line"]),int(r["part"]),int(r["click_twice"] or 0))
         for r in links if r["table"]=="dialogues"]
degree = Counter(i for a,b,_,_ in edges for i in [a,b])
old = {flag or max(a,b) for a,b,part,flag in edges}
new = old.copy()
for a,b,part,flag in edges:
    if degree[a]==degree[b]==1 and not part and not flag:
        new.remove(max(a,b))
        new.add(min(a,b))
assert len(old)==len(new)==457
print("links reversed",len(edges),len(old-new))
before,after = roster(events,old),roster(events,new)
for name,left,right in zip(["eligible REC","pairs","hits"],before,after):
    print(name,"old new lost gained",len(left),len(right),len(left-right),len(right-left))
shared = before[1] & after[1]
print("shared pairs",len(shared))
for x,y in [(0,0),(0,1),(1,0),(1,1)]:
    print("hit before after count",x,y,sum((k in before[2])==x and (k in after[2])==y for k in shared))
for seconds in [2,1]:
    score.screen("reversed_"+str(seconds),events,new,seconds)
