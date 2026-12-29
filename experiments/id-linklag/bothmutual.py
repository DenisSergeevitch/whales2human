"""One-step reciprocal decisions with every surviving S01 row as competitor."""
from bisect import bisect_left, bisect_right
from collections import defaultdict
from decimal import Decimal as D
from itertools import accumulate, combinations, product
from pathlib import Path
import runpy
import sys

N = runpy.run_path(str(Path(__file__).with_name("near.py")))


def triples(rows, tag, loss):
    for k,r in rows.items():
        if r.tag == tag:
            marks = list(accumulate(r.gaps, initial=N["elapsed"](r)))
            del marks[min(len(marks),loss)-1]
            for triple in combinations(marks,3):
                yield triple,k


def graph(left,right,clock):
    t0,offset,ppm = map(D,clock)
    adj = defaultdict(set)
    starts = [v[0] for v,k in right]
    for x,i in left:
        pred = x[0]-offset-ppm*(x[0]-t0)/1000000
        lo = bisect_left(starts,pred-D(".100"))
        hi = bisect_right(starts,pred+D(".100"))
        for y,j in right[lo:hi]:
            lag = [a-b for a,b in zip(x,y)]
            if max(lag)-min(lag)<=D(".001"):
                adj[i].add(j)
                adj[j].add(i)
    return adj


def pick(adj,q,partner,mutual,hide):
    # Removing a whole partner node changes q's choices. All remaining
    # candidates are on the partner side, so none lose a reverse neighbour.
    choices = adj[q]-{partner} if hide else adj[q]
    if len(choices) != 1:
        return None
    candidate, = choices
    if mutual and adj[candidate]!={q}:
        return None
    return candidate


def main(path):
    rows,refs = N["catalog"](path)
    results = defaultdict(list)
    for day,clock in N["clock"].items():
        pool = [r for r in refs if rows[r[0]].tag==day+"a"]
        table = {(s,k):sorted(triples(rows,day+s,k)) for s in "ab" for k in range(1,6)}
        for i,j in product(range(1,6),repeat=2):
            adj = graph(table["a",i],table["b",j],clock)
            for a,b in pool:
                for side,q,p in [("A",a,b),("B",b,a)]:
                    for mutual in (False,True):
                        decision = pick(adj,q,p,mutual,False)
                        absent = pick(adj,q,p,mutual,True)
                        if mutual and len(adj[q]-{p})==1:
                            reduced = {k:v-{p} for k,v in adj.items() if k != p}
                            assert absent == pick(reduced,q,p,True,False)
                        record = (q,decision==p,decision not in (p,None),absent is not None)
                        for group in (day,"all"):
                            results[group,side,"same" if i==j else "different",
                                    "mutual" if mutual else "row"].append(record)
    print("day side loss method trials correct wrong abstain always_correct hidden affected")
    for key,records in sorted(results.items()):
        q,c,w,h = zip(*records)
        assert len(set(q))*(5 if key[2]=="same" else 20)==len(q)
        always = set(q)-{i for i,ok in zip(q,c) if not ok}
        affected = {i for i,bad in zip(q,h) if bad}
        print(*key,len(q),sum(c),sum(w),len(q)-sum(c)-sum(w),len(always),sum(h),len(affected))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
