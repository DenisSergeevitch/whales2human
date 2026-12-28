"""Minimum expected checks on the Bernoulli audit grid at cap one."""
from decimal import Decimal
from fractions import Fraction
from itertools import product
from pathlib import Path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from independent import read, fold, boundary, SCALE, score, solve, check
from endpoint_check import schedule, brute


def zero_slots(word):
    # Independent zero-edit comparison. Visit every slot in order with
    # three actions and track the added switches given m and added ones.
    n=len(word)
    j=sum(a!=b for a,b in zip(word,word[1:]))
    penalties=np.full((n+2,n+2),10**4,dtype=np.int64)
    penalties[0,0]=j
    for i in range(n+1):
        next_penalty=penalties.copy()
        for x in (0,1):
            if i==0:
                cost=int(x!=word[0])
            elif i==n:
                cost=int(x!=word[-1])
            else:
                cost=int(x!=word[i-1])+int(x!=word[i])-int(word[i]!=word[i-1])
            target=next_penalty[1:,x:x+n+1]
            np.minimum(target,penalties[:-1,:-1]+cost,out=target)
        penalties=next_penalty
    m=np.arange(n+2)[:,None]
    count=sum(word)+np.arange(n+2)
    balanced=(2*SCALE*count*(n+m-count))//(n+m)
    gain=(balanced-penalties*SCALE).max(axis=1)
    return np.maximum.accumulate(gain)


def grid(pairs,n,b,d):
    best=solve(pairs,n,b,d,1)
    if best is None:
        print('q=1 infeasible')
        assert d==1 and pairs[0][0]==0
        return
    cost,x,y=best
    # Compare every equally or less expensive x with its most generous
    # y under the better-cost or preferred-tie restrictions.
    for u in range(1001):
        v=min(1000,(cost-int(u>=x)-n*u)//(n+b))
        if v>=0:
            assert not check(pairs,u,v,d,1)
    # Strict decrease requires the two boundary coordinates, no extra slack.
    active = [(e,m) for i,(e,m) in enumerate(pairs) if not i or m<pairs[i-1][1]]
    risk,e,m=max((score(x,y,e,m,d,1),e,m) for e,m in active)
    assert risk<=Fraction(1,20)
    oldx,oldy={4:(29,19),2:(29,29)}[d]
    old=oldx*n+oldy*(n+b)
    print('q=1/'+str(d),'grid x y',x,y,'risk',float(risk),'worst E M',e,m)
    print('cost',Decimal(cost)/1000,'axis-only',Decimal(old)/1000,
          'saving',Decimal(old-cost)/1000,'percent',float(Fraction(100*(old-cost),old)))
    for u,v in ((x-1,y),(x,y-1)):
        if u>=0 and v>=0:
            w,i,j=max((score(u,v,p,s,d,1),p,s) for p,s in active)
            assert w>Fraction(1,20)
            print('neighbor',u,v,'worst',i,j,'risk',float(w))


def main(source,register):
    words,_=read(source,register)
    n,b=sum(map(len,words)),len(words)
    assert n<=3000 and max(map(len,words))<=200
    count=0
    for length in range(1,6):
        for word in product((0,1),repeat=length):
            assert np.array_equal(schedule(word,length,length+1),brute(word))
            count+=3**(2*length+1)
    print('complete corrections and insertions',count,flush=True)
    data=[schedule(word,104,len(word)+1) for word in words]
    for word,tile in zip(words,data):
        assert np.array_equal(tile[0],zero_slots(word))
    print("zero-edit slot recursion checked for",b,"blocks")
    zero=fold(data,0,n+b)[0]
    if zero[-1]+b<=0:
        limit=n+b
        print('zero edits censored at',limit)
    else:
        limit=boundary(zero,b)
        print('zero edits threshold',limit,'score upper bounds before and at',
              Decimal(-int(zero[limit-1]))/SCALE,Decimal(-int(zero[limit]))/SCALE,flush=True)
    table=fold(data,104,limit)
    assert np.array_equal(table[0],zero[:limit+1])
    points=[]
    for e,row in enumerate(table):
        if row[-1]+b<=0:
            continue
        points.append((e,boundary(row,b)))
    assert points[-1]==(104,0)
    print('boundary M by E',*(dict(points).get(i,'?') for i in range(105)))
    for d in (4,2,1):
        grid(points,n,b,d)


if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))
