"""Independent anonymous partitions and exhaustive short lists of queries."""
from itertools import combinations, combinations_with_replacement, permutations
from pathlib import Path
from random import Random
import runpy

check=runpy.run_path(str(Path(__file__).with_name('design.py')))
costs,evaluate=check['costs'],check['evaluate']


def partitions(n,p=(0,)):
    if len(p)==n:
        yield p
    else:
        for j in range(max(p)+2):
            yield from partitions(n,p+(j,))


def relabel(view,z):
    # Assign each observed symbol injectively into the latent names.
    names=sorted(set(view))
    idx=list(map(names.index,view))
    n=max(len(names),1+max(z))
    return min(sum(t[i]!=v for i,v in zip(idx,z)) for t in permutations(range(n),len(names)))


def exhaustive(pairs,rows,dist):
    # No pruning of the search over multisets except the feasible upper limit.
    if not rows:
        return 0
    for size in range(dist,len(pairs)*dist+1):
        for q in combinations_with_replacement(pairs,size):
            if all(sum(i in row for i in q)>=dist for row in rows):
                return size
    raise ValueError('no cover')


def test(a,b,s,full):
    direct=sorted({(i,j) for j in s for i in (j-2,j-1)})
    first={(j-2,j-1) for j in s}
    pairs=sorted(set(direct)|first)
    costs_by_answer={}
    for z in partitions(len(a)):
        answer=tuple(z[i]==z[j] for i,j in pairs)
        price=relabel(a,z)+relabel(b,z)
        costs_by_answer[answer]=min(price,costs_by_answer.get(answer,10**6))
    floor=min(costs_by_answer.values())
    minimum,options=costs(a,b,s,4)
    back,other=costs(b,a,s,4)
    assert floor==minimum==back
    known={}
    for E in range(5):
        observed,lists=evaluate(s,options,E)
        swapped,_=evaluate(s,other,E)
        assert observed==swapped
        p=[z for z,n in costs_by_answer.items() if n<=floor+E]
        d={x:tuple(x[pairs.index((j-2,j))]-x[pairs.index((j-1,j))] for j in s) for x in p}
        rows={frozenset(edge for edge,u,v in zip(pairs,x,y) if u!=v)
              for x,y in combinations(p,2) if d[x]!=d[y]}
        assert observed[0]==sum(len({x[pairs.index(t)] for x in p})>1 for t in direct)
        assert observed[1]==int(any(not (row & first) for row in rows))
        for index,(permitted,dist) in enumerate([(direct,1),(pairs,1),(direct,3),(pairs,3)]):
            q=lists[index]
            assert len(q)==observed[2+index] and set(q)<=set(permitted)
            assert all(sum(i in row for i in q)>=dist for row in rows)
            if full or dist==1:
                k=tuple(permitted),frozenset(rows),dist
                if k not in known:
                    known[k]=exhaustive(permitted,rows,dist)
                assert len(q)==known[k],(a,b,s,E,dist)


def main():
    rng=Random(344951)
    for j in range(120):
        n=3+j%4
        a,b=(tuple(rng.randrange(3) for _ in range(n)) for _ in range(2))
        ends=sorted(rng.sample(range(2,n),1 if j<64 else min(n-2,2+(j%3))))
        test(a,b,ends,j<64)
    print('120 blocks, lengths 3 to 6, five budgets, both tag orders')
    print('all list distances and no-error minima checked, 64 exhaustive error-correcting cases')
    for a,b in [((0,0,0),(1,1,1)),((0,0,1,1),(1,2,1,2)),((1,2,1),(2,1,1))]:
        test(a,b,[2],True)
    print('three planted examples including ties passed')


if __name__=='__main__':
    main()
