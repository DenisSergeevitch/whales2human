"""Check pooled adjacent violators against all grouped partitions."""
from itertools import product
from math import fsum,log
from pathlib import Path
from random import Random
import runpy


api=runpy.run_path(str(Path(__file__).with_name('profile.py')))
rng=Random(3500)


def best(groups):
    value=-float('inf')
    for splits in product([False,True],repeat=len(groups)-1):
        blocks=[]
        hits=size=0
        for (k,n),end in zip(groups,splits+(True,)):
            hits+=k
            size+=n
            if end:
                blocks.append((hits,size))
                hits=size=0
        if any(a*m>n*b for (a,n),(b,m) in zip(blocks,blocks[1:])):
            continue
        score=0.
        for k,n in blocks:
            q=k/n
            if q>0:
                score+=k*log(q)
            if q<1:
                score+=(n-k)*log(1-q)
        value=max(value,score)
    return value


def run():
    for j in range(200):
        groups=[]
        for i in range(rng.randint(1,9)):
            n=rng.randint(1,8)
            groups.append((rng.randint(0,n),n))
        assert abs(best(groups)-api['isotonic'](groups))<1e-8
        # A common input value reduces to one pooled bin.
        x=rng.uniform(-14,14)
        pairs=[(x,y) for k,n in groups for y in [1]*k+[0]*(n-k)]
        assert abs(api['shifted'](pairs)-api['saturated'](
            sum(y for x,y in pairs),len(pairs)))<1e-8
    print('200 isotonic optima against all partitions and 200 common-shift checks')
    for t in range(201):
        p=t/200
        for z in (0,1):
            assert abs(api['replay']['step'](z,p)-log((2-z)/(2-p)))<1e-12
        q=p/(2-p)
        assert abs(1-fsum([(1-p)*2/(2-p),q]))<1e-12
    print('402 score checks, including both support boundaries')


if __name__=='__main__':
    run()
