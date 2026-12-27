"""Finite rows propose a policy. Integer separation and a mixture prove bounds."""
from fractions import Fraction as F
from functools import reduce
from math import gcd
from pathlib import Path
import json
import runpy
import sys

import numpy as np

lib=runpy.run_path(str(Path(__file__).with_name('paths.py')))
Game,field,weights=(lib[x] for x in ['Game','field','weights'])
GRID=720720000


def compact(v,denom):
    g=reduce(gcd,v,denom)
    return [denom//g]+[x//g for x in v]


def separate(game,w,policy,budget):
    q,*num=policy
    assert q>0 and len(w)==len(num) and all(0<=t<=q for t in num)
    for c in (0,1):
        coeff=[v*(p-c*q) for v,p in zip(w,num)]
        val,d=game.separate(coeff,budget)
        assert sum(u*x for u,x in zip(coeff,d))==val
        yield F(val,q*sum(w)),c,d


def upper(mixture,w):
    constant=0
    linear=[0]*len(w)
    total=0
    for weight,c,d in mixture:
        assert weight>0 and c in (0,1) and len(d)==len(w)
        total+=weight
        for i,(v,x) in enumerate(zip(w,d)):
            a=weight*v*x
            constant-=c*a
            linear[i]+=a
    return F(constant+sum(max(0,x) for x in linear),total*sum(w))


def encode(d):
    return ''.join('0+-'[x] for x in d)


def decode(s):
    return tuple({'0':0,'+':1,'-':-1}[x] for x in s)


def optimize(game,w,budget,progress=False):
    from scipy.optimize import linprog
    lower,bound=F(-2),F(2)
    rows={}
    for guess in ([1]+[x]*len(w) for x in (0,1)):
        for _,c,d in separate(game,w,guess,budget):
            rows[c,d]=None
    for iteration in range(1,2001):
        x=np.array([[v*j for v,j in zip(w,d)] for c,d in rows],dtype=float)
        b=-x.sum(axis=1)*np.array([c for c,d in rows])
        A=np.column_stack((-x,np.ones(len(x))))
        fit=linprog([0]*len(w)+[-1],A,b,bounds=[(0,1)]*len(w)+[(None,None)],
                    method='highs-ds',options={'primal_feasibility_tolerance':1e-8,
                                               'dual_feasibility_tolerance':1e-9})
        if not fit.success:
            raise ValueError(fit.message)
        vec=compact([min(GRID,max(0,round(float(v)*GRID))) for v in fit.x[:-1]],GRID)
        dual=[max(0,round(-float(v)*10**10)) for v in fit.ineqlin.marginals]
        _,*dual=compact(dual,sum(dual))
        mix=[(m,c,d) for m,(c,d) in zip(dual,rows) if m]
        h=upper(mix,w)
        if h<bound:
            bound=h
            distribution=mix
        cut=list(separate(game,w,vec,budget))
        l=min(r[0] for r in cut)
        if l>lower:
            lower=l
            strategy=vec
        if progress and iteration%50==0:
            print('step',iteration,len(rows),float(lower),float(bound),flush=True)
        assert bound>=lower
        if bound-lower<F(1,10**8):
            break
        size=len(rows)
        for val,c,d in cut:
            rows[c,d]=None
        if len(rows)==size:
            break
    return dict(policy=strategy,mixture=[[m,c,encode(d)] for m,c,d in distribution],
                lower=str(lower),upper=str(bound))


def conditions(game):
    def restrict(drop):
        selected=[r for r in game.pop if r[0] not in drop]
        return Game(selected)
    full=[0,1,2,3,4,6,8,12,16]
    yield 'equal',game,True,full
    yield 'pooled',game,False,full
    yield 'three',restrict({'sw078','sw133'}),True,full
    for d in sorted({r[0] for r in game.pop}):
        yield 'drop_'+d,restrict({d}),True,[0,4]


def generate(folder,reader,out,only=None):
    data={}
    g=field(folder,reader)
    for name,game,equal,budgets in conditions(g):
        if only and name!=only:
            continue
        w,_=weights(game.pop,equal)
        for budget in budgets:
            tag=f'{name}-{budget}'
            item=optimize(game,w,budget,True)
            data[tag]=item
            print(tag,item['lower'],item['upper'],'support',len(item['mixture']),flush=True)
            Path(out).write_text(json.dumps(data,sort_keys=True,separators=(',',':'))+'\n')


if __name__=='__main__':
    generate(*sys.argv[1:])
