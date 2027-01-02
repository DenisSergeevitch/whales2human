"""Independent ratio-graph check and synthetic boundaries."""
from fractions import Fraction as F
from itertools import combinations,product
from math import lcm
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from fit import CASES,MS,best,panel
from paths import physical


def clique(x,y,model):
    c,v=model.sound,model.speed
    a=F(c-v,c+v)**2
    e=2*model.tolerance(x,y)
    den=lcm(*(t.denominator for t in (*x,*y,e)))
    A=[int(t*den) for t in x]
    B=[int(t*den) for t in y]
    shift=int(e*den)
    width=len(B)
    n=len(A)*width
    graph=[0]*n
    for i,k in combinations(range(len(A)),2):
        dx=A[k]-A[i]
        for j,h in combinations(range(width),2):
            dy=B[h]-B[j]
            if a.numerator*(max(dx,dy)-shift)<=a.denominator*(min(dx,dy)+shift):
                graph[i*width+j]|=1<<(k*width+h)

    high=0

    def visit(bits,depth):
        nonlocal high
        high=max(high,depth)
        while bits and depth+bits.bit_count()>high:
            first=bits&-bits
            k=first.bit_length()-1
            i,j=divmod(k,width)
            if depth+min(len(A)-i,width)<=high:
                return
            bits^=first
            if depth+min(len(A)-i,width-j)>high:
                visit(bits&graph[k],depth+1)

    visit((1<<n)-1,0)
    return high


def tiny():
    count=0
    for key in ('main','still','fast'):
        case=CASES[key]
        gap=MS/5
        c,v=case.sound,case.speed
        a=F(c-v,c+v)**2
        other=(gap+2*case.err)/a+2*case.err
        zero=F(0)
        for diff,expected in ((-MS/10,2),(0,2),(MS/100,1)):
            x=(zero,gap)
            y=(zero,other+diff)
            assert clique(x,y,case)==physical(x,y,best(x,y,case),case)==expected
            count+=1
        for gaps in product((MS/10,MS/3,MS*2),repeat=4):
            u,v,w,z=gaps
            x=(zero,u,u+v)
            y=(zero,w,w+z)
            size=clique(x,y,case)
            assert physical(x,y,best(x,y,case),case)==size
            count+=1
    print("OK synthetic short and boundary examples",count)


if __name__=='__main__':
    tiny()
    tested=0
    for short in (False,True):
        data,skip,stats=panel(*sys.argv[1:],short=short)
        for key,case in CASES.items():
            if short!=(key=='short'):
                continue
            for links in data.values():
                for x,y in links:
                    assert clique(x,y,case)==len(best(x,y,case))
                    tested+=1
    print("OK independent ratio graph cases",tested)
