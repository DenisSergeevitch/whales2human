"""Check the grouped binary search against every assignment on small populations."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from random import Random
import runpy

here=Path(__file__).parent
solver=runpy.run_path(str(here/'binary.py'))
brute=runpy.run_path(str(here/'tests.py'))['brute']
Game=solver['api']['Game']
E=solver['E']


def direct(pop,w,fix):
    # Independent tag embeddings of anonymous partitions in each block.
    options=[]
    for _,x,y,s in pop:
        table=brute(x,y,s)
        base=min(table.values())
        options.append([(d,c-base) for d,c in table.items() if c-base<=E])
    history=[]
    for rows in product(*options):
        extra=sum(cost for d,cost in rows)
        if extra<=E:
            d=sum((t for t,cost in rows),())
            history.append((extra,tuple(a*b for a,b in zip(w,d))))
    result=[-sum(w)]*(E+1)
    for p in product(*[(0,1) if i not in fix else (fix[i],) for i in range(len(w))]):
        worst=[sum(w)]*(E+1)
        for cost,v in history:
            gain=sum(a*b for a,b in zip(p,v))-max(0,sum(v))
            worst[cost]=min(worst[cost],gain)
        for e in range(E+1):
            result[e]=max(result[e],min(worst[:e+1]))
    return [F(v,sum(w)) for v in result]


def main():
    rng=Random(34459)
    for rep in range(112):
        pop=[]
        for j,n in enumerate(rng.choice([(3,4),(4,4),(3,3,3),(6,3)])):
            a,b=[tuple(rng.randrange(3) for i in range(n)) for _ in range(2)]
            signs={i:1 for i in range(2,n) if rng.randrange(4)>0 or i==2}
            if rep%4==0 and n==6:
                signs={2:1,5:-1}
            pop.append((str(j%2),a,b,signs))
        game=Game(pop)
        w,_=solver['weights'](pop,rep%2==0)
        fix={rng.randrange(len(w)):rng.randrange(2)} if rep%3==0 else {}
        expected=direct(pop,w,fix)
        for rev in [False,True]:
            ans=solver['combine_all'](game,w,fix,rev)
            assert expected==[val for val,code in ans],rep
    print('112 grouped instances, two orders, budgets 0 to 4 agree with exhaustive search')


if __name__=='__main__':
    main()
