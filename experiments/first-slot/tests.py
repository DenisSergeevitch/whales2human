"""Exact corner checks of dependence and rate extrema on short examples."""
from itertools import product
from pathlib import Path
from random import Random
import math
import runpy
import numpy as np

first=runpy.run_path(str(Path(__file__).with_name('forecast.py')))['first']


def exercise(a,b,k):
    lo=first(a[None,:]/k,b[None,:]*k)[0]
    hi=first(a[None,:]*k,b[None,:]/k,'max')[0]
    options=[]
    for x,y in zip(a,b,strict=True):
        cells=[]
        for u,v in product([1/k,k],repeat=2):
            c=-math.expm1(-u*x)
            w=-math.expm1(-v*y)
            for z in [max(0,w+c-1),min(w,c)]:
                cells.append((c,1-c-w+z))
        options.append(cells)
    ratios=[]
    for slots in product(*options):
        q=1
        numerator=0
        for p,r in slots:
            numerator+=q*p
            q*=r
        ratios.append(numerator/(1-q))
    assert abs(min(ratios)-lo)<1e-11 and abs(max(ratios)-hi)<1e-11


def run():
    rng=Random(346211)
    for j in range(240):
        a,b=[np.array([rng.random()*3 for _ in range(1+j%4)]) for side in range(2)]
        if j%3==0 and j%4:
            a[0]=b[0]=0
        exercise(a,b,rng.uniform(1,5))
    for a,b in [([0],[2]),([2],[0]),([2],[2]),([0,1],[1,0]),([.001,3],[.001,3])]:
        exercise(np.array(a),np.array(b),1.)
    print('240 random and five boundary cases pass')


if __name__=='__main__':
    run()
