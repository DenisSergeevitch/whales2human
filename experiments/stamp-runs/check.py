"""Backward deadline check and small exhaustive schedules. Reader shared."""
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations,permutations,product
from math import inf
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from runs import frontier, blocks, menus, read, independent_pairs
from capacity import place, forced_triple


def backwards(rows,w):
    # Upper endpoint of the first start in an already ordered suffix.
    # It is strict. It suffices to keep the largest one for each cost.
    n = len(rows)
    initial = tuple(range(n))
    options = {initial:{(0,0):inf}}
    for _ in rows:
        previous = defaultdict(dict)
        for rem, states in options.items():
            target = previous[rem[:-1]]
            for (d,c), t in states.items():
                target[d+1,c] = max(target.get((d+1,c),-inf),t)
            for j in reversed(rem):
                r,p = rows[j]
                if r+w <= rows[rem[-1]][0]:
                    break
                target = previous[tuple(i for i in rem if i != j)]
                for (d,c), t in states.items():
                    for z in range(2 if t != inf else 1):
                        u = min(r+w, t if z else t-p)
                        if r < u:
                            target[d,c+z] = max(target.get((d,c+z),-inf),u)
        options = previous
    scores = [inf]*(n+1)
    for d,c in options[()]:
        scores[d] = min(scores[d],c)
    return scores[:scores.index(0)+1]


def reverse_capacity(rows,w,k):
    @lru_cache(None)
    def max_length(active,caps):
        if not active:
            return 0
        best = 0
        for i in reversed(active):
            r,p = rows[i]
            if r+w <= rows[active[-1]][0]:
                break
            left = tuple(j for j in active if i!=j)
            for j,b in enumerate(caps):
                if j and b == caps[j-1]:
                    continue
                end = min(b-p, r+w)
                if r < end:
                    next_caps = tuple(sorted(caps[:j]+caps[j+1:]+(end,)))
                    best = max(best,1+max_length(left,next_caps))
                    if best == len(active):
                        return best
        return max(best,max_length(active[:-1],caps))
    return len(rows)-max_length(tuple(range(len(rows))), (inf,)*k)


def exhaust(rows,w):
    # All subsets, orders and change positions. For a fixed choice
    # fit starts by cumulative waits from every earlier release.
    n = len(rows)
    out = []
    for m in range(n,0,-1):
        best = n
        for order in permutations(rows,m):
            for cut in product([0,1],repeat=m-1):
                if sum(cut)>=best:
                    continue
                offsets = [0]
                for (r,p),z in zip(order,cut):
                    offsets.append(offsets[-1]+(0 if z else p))
                if all(max(order[j][0]-offsets[j] for j in range(i+1))
                       < order[i][0]+w-offsets[i] for i in range(m)):
                    best = sum(cut)
        out.append(best)
        if best==0:
            return out


def trial():
    tests = [
        ([(0,3),(0,3),(0,3)],5,[1,0]), # every pair fits
        ([(0,2),(0,3)],2,[1,0]),      # open right boundary
        ([(0,2),(2,5)],2,[0]),        # touching spans
        ([(0,12),(5,1)],7,[0]),       # later stamp first
        ([(0,12),(5,2)],7,[1,0]),     # strict reverse boundary
        ([(0,0),(0,7)],1,[0]),
    ]
    for rows,w,expected in tests:
        assert frontier(rows,w)==backwards(rows,w)==exhaust(rows,w)==expected
    n = 0
    for spans in product([0,2,4], repeat=4):
        for stamps in [(0,0,0,0),(0,0,3,3),(0,3,6,9),(0,0,3,6)]:
            for w in (3,4):
                rows=list(zip(stamps,spans))
                cost=exhaust(rows,w)
                assert cost==backwards(rows,w)==frontier(rows,w)
                assert place(rows,w,1)==len(cost)-1
                for k in [2,3]:
                    assert place(rows,w,k)==reverse_capacity(rows,w,k)
                n+=1
    print("boundaries, exhaustive examples",len(tests),n)


def compare(name,groups,w,shrink):
    lengths = Counter()
    sample = checked = total = 0
    merged = [0]
    extra = set()
    extra_switches = 0
    for day,calls in groups.items():
        for rows in blocks(calls,w,shrink):
            checked += 1
            total += len(rows)
            expected = backwards(rows,w)
            assert expected == frontier(rows,w)
            if len(rows)<=5:
                assert expected == exhaust(rows,w)
                sample += 1
            if len(expected)>1:
                new = [inf]*(len(merged)+len(expected)-1)
                for j in range(len(new)):
                    new[j] = min(merged[j-k]+v for k,v in enumerate(expected)
                                 if 0<=j-k<len(merged))
                merged = new
                pairs = [exhaust([a,b],w)[0] for a,b in combinations(rows,2)]
                assert independent_pairs(rows,w)==(not any(pairs))
                if not any(pairs):
                    extra.add(day)
                    extra_switches += expected[0]
            for k in range(1,len(rows)+1):
                d = reverse_capacity(rows,w,k)
                assert d == place(rows,w,k)
                if k==1:
                    assert d==len(expected)-1
                if k==2 and d>0:
                    assert forced_triple(rows,w) == any(
                        reverse_capacity(t,w,2)>0 for t in combinations(rows,3))
                lengths[k] += d
                if not d:
                    break
    print(name,"checked, exhaustive, extra dates and changes",checked,sample,len(extra),extra_switches)
    print("deletions for 1+ lines",sorted(lengths.items()),
          "budgets",[merged[min(d,len(merged)-1)] for d in [0,1,total//100,total//20]])


if __name__ == '__main__':
    trial()
    for data in menus(*read(*sys.argv[1:])):
        compare(*data)
