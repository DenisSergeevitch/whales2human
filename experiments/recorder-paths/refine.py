"""Post hoc sharper lower bound using all path constraints together."""
from collections import defaultdict
from functools import lru_cache
from itertools import combinations
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from trees import roots, components


def path(p, m, i, j):
    """The endpoints have the same root, and parent indices always decrease."""
    mask = 0
    while i != j:
        if i < j:
            i,j = j,i
        assert p[i] >= 0
        if m[i] != m[p[i]]:
            mask |= 1 << int(i)
        i = p[i]
    return mask


def reduce_paths(items):
    kept = []
    for value in sorted(set(items),key=int.bit_count):
        if not any((z & value) == z for z in kept):
            kept.append(value)
    return tuple(kept)


def bits(value):
    while value:
        edge = value & -value
        value -= edge
        yield edge


def cover(items):
    @lru_cache(None)
    def visit(todo):
        if not todo:
            return 0
        return 1 + min(visit(tuple(z for z in todo if not (edge & z)))
                       for edge in bits(todo[0]))
    return visit(reduce_paths(items))


def brute(edges, items):
    for k in range(len(edges)+1):
        for combo in combinations(edges,k):
            mask = sum(1 << int(e) for e in combo)
            if all(mask & z for z in items):
                return k
    raise AssertionError("uncovered path")


def refine_one(p,t,m,limit,check=False):
    root = roots(p)
    _,many,_,_,_,a,b = components(root,m)
    bad = limit[m[a],m[b]] > t[b] - t[a]
    paths = defaultdict(list)
    for i,j in zip(a[bad],b[bad]):
        paths[root[i]].append(path(p,m,i,j))
    minima = {k:cover(items) for k,items in paths.items()}
    if check:
        tested = 0
        for k in many:
            edges = np.flatnonzero((root==k) & (p>=0) & (m!=m[p]))
            if len(edges) <= 14:
                assert brute(edges, paths[k]) == minima.get(k,0)
                tested += 1
        print("checked by exhaustive subsets",tested,"of",len(many))
    return sum(minima.values())


def refine(name,t,m,parents,limit,scores,baseline=3):
    values = np.array([refine_one(p,t,m,limit,i==0) for i,p in enumerate(parents)])
    assert np.all((scores[:,baseline] <= values)&(values<=scores[:,1]))
    d = values - .1*scores[:,0]
    print("refined",name,"mean, p05, p95, MCSE, % mean links",
          *(round(float(x),4) for x in (values.mean(),*np.quantile(values,[.05,.95]),
            values.std(ddof=1)/np.sqrt(len(d)),100*values.sum()/scores[:,0].sum())))
    print("refined mean contrast - 2 SE",round(d.mean()-2*d.std(ddof=1)/np.sqrt(len(d)),4))
    return values
