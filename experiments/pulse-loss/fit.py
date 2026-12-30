"""Exact interval dynamic program over monotone pulse pairings."""
from collections import Counter
from fractions import Fraction as F
from math import lcm
from pathlib import Path
import sys
from typing import NamedTuple
sys.path.insert(0,str(Path(__file__).resolve().parent))
from lists import panel, MS


class Model(NamedTuple):
    err:F=MS/2
    speed:F=F(9,2)
    sound:int=1500
    clock:F=F(0)

    def tolerance(self,x,y):
        return self.err+self.clock*max(x[-1]-x[0],y[-1]-y[0])

    def slope(self):
        c,v=self.sound,self.speed
        assert 0<=v<c
        return 2*c*v/(c*c+v*v)


CASES={'main':Model(),'exact':Model(F(0)),'one':Model(MS),'peaks':Model(5*MS/2),
       'five':Model(5*MS),'still':Model(speed=F(0)),'fast':Model(speed=F(9)),
       'joint':Model(5*MS/2,F(9),1450,MS),'short':Model()}


def scale(x,y,model):
    """Integer units. w is half-width of a single allowable lag interval."""
    error=model.tolerance(x,y)
    slope=model.slope()
    mult=lcm(*(z.denominator for z in (*x,*y,error)))
    a=[int(z*mult) for z in x]
    b=[int(z*mult) for z in y]
    w=int(2*error*mult)*slope.denominator
    return a,b,slope.numerator,slope.denominator,w


def best(x,y,model):
    a,b,p,q,w=scale(x,y,model)
    assert all(v>u for seq in (a,b) for u,v in zip(seq,seq[1:]))
    frontier=[]
    answer=()
    for i,u in enumerate(a):
        next_row=[]
        for j,v in enumerate(b):
            d=q*(v-u)
            m=p*(v+u)
            low,high=d-w,d+w
            candidates=[(low,high,())]
            for k,prev,states in frontier:
                if k>=j:
                    continue
                gap=m-prev
                for lo,hi,path in states:
                    L,H=max(low,lo-gap),min(high,hi+gap)
                    if L<=H:
                        candidates.append((L,H,path))
            keep=[]
            for lo,hi,path in sorted(candidates,key=lambda t:(-len(t[2]),t[0],-t[1])):
                if any(x<=lo and y>=hi for x,y,old in keep):
                    continue
                path=path+((i,j),)
                keep.append((lo,hi,path))
                if len(path)>len(answer):
                    answer=path
            next_row.append((j,m,keep))
        frontier.extend(next_row)
    return answer


def report(data,skip,model):
    rows=[]
    for group,links in data.items():
        for x,y in links:
            k=len(best(x,y,model))
            base=abs(len(x)-len(y))
            extra=2*(min(len(x),len(y))-k)
            rows.append((group,len(x)+len(y),k,base,extra))
    def counts(table):
        return (len(table),sum(z[1] for z in table),sum(z[2] for z in table),
                sum(z[3] for z in table),sum(z[3]+z[4] for z in table),
                sum(z[4] for z in table),sum(z[4]>0 for z in table),
                len({z[0] for z in table if z[4]>0}))
    print("all",counts(rows),"equal",counts([z for z in rows if not z[3]]))
    print("without skips",counts([z for z in rows if z[0] not in skip]))
    leave=[counts([z for z in rows if z[0]!=g]) for g in data]
    for k in (4,5,6):
        low,high=min(z[k] for z in leave),max(z[k] for z in leave)
        print((low,high),end=' ')
    print("erasures to absorb excess",sorted(Counter(z[4] for z in rows if z[4]).items()))


if __name__=='__main__':
    print("links, marks, maximum matches, length gap, minimum absent, excess, affected links and groups")
    print("omission ranges for minimum absent, excess and affected links, then histogram of false budgets")
    for short in (False,True):
        data,skip,stats=panel(*sys.argv[1:],short=short)
        print("allow short gaps",short,"groups",len(data),"removed",sorted(stats.items()))
        for key,model in CASES.items():
            if short==(key=='short'):
                print(key)
                report(data,skip,model)
