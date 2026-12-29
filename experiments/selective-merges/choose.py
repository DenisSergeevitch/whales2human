"""An adversary picks the most similar endings in a finite pool."""
from importlib.util import module_from_spec,spec_from_file_location
from itertools import combinations
from pathlib import Path
from collections import Counter
import sys


spec = spec_from_file_location('catalog',Path(__file__).with_name('catalog.py'))
c = module_from_spec(spec)
spec.loader.exec_module(c)


def tests():
    # All undirected zero/one edge labelings through five vertices.
    samples = 0
    for m in range(2,6):
        edges = list(combinations(range(m),2))
        for mask in range(1<<len(edges)):
            d = [[c.inf]*m for i in range(m)]
            for j,(u,v) in enumerate(edges):
                d[u][v] = d[v][u] = 1+((mask>>j)&1)
            for k in range(2,m+1):
                best = min(c.score(d,s) for s in combinations(range(m),k))
                assert best==c.free_opt(d,k)
                samples += 1
    print('exhaustive graph and subset-size checks',samples)


def compare(reference,targets,tag):
    k = len(targets)
    z = c.score(c.distance(targets,False),range(k))
    relaxed = c.free_opt(c.distance(reference,True),k)
    constrained = c.free_opt(c.distance(reference,False,True),k,reference)
    # A shortage even without conflict constraints certifies that
    # per-date quotas cannot hold.
    missing = Counter(r.day for r in targets)-Counter(r.day for r in reference)
    assert sum(missing.values())>0
    print(tag,k,len(reference),'observed',c.fmt(z),'free',c.fmt(relaxed),
          'can match',relaxed<=z,'no reuse',c.fmt(constrained),
          'can match',constrained<=z,'date supply deficit >=',sum(missing.values()))
    return z


def main():
    tests()
    for name,rows,base,p,q in c.inputs(sys.argv[1:]):
        sharp = [r for r in base if r.sharp() and not r.material()]
        less = [r for r in sharp if r.day!=c.AFFECTED]
        print(name,'sharp reached / sharp / mild reached / mild',len(sharp),
              sum(r.sharp() for r in base),sum(not r.sharp() and not r.material() for r in base),
              sum(not r.sharp() for r in base))
        for tag,group in [('original-pool',p),('pre-filter',q)]:
            v = compare(group,sharp,tag+' all')
            w = compare(group,less,tag+' target-cut')
            compare([r for r in group if r.day!=c.AFFECTED],less,tag+' both-cut')
            if name=='original':
                assert round(c.log(v)/2,3)==.085 and round(c.log(w)/2,3)==.097


if __name__=='__main__':
    main()
