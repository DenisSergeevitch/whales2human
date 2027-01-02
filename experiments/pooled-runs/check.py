"""Direct finite paths and word probabilities, independently of the lag formula."""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from math import lcm
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from model import model,span,bounds,excess,audit

STATES = range(3)


def direct(pi,m,p,q,b,theta):
    assert sum(pi) == 1 and min(pi)>0
    assert all(sum(row)==1 and min(row)>=0 for row in m)
    assert tuple(sum(pi[i]*m[i][j] for i in STATES) for j in STATES) == pi
    assert sum(pi[1:]) == q/(p+q) and pi[1] == b*sum(pi[1:])
    v = sum(pi[i]*m[i][j] for i,j in product(STATES,repeat=2) if i!=j)
    cross = pi[1]*m[1][2]+pi[2]*m[2][1]
    assert cross == theta*(pi[1]+pi[2])*(1-p)
    triples = {}
    for middle,name in (((0,),"BAB"),((1,2),"BBB")):
        top = bottom = F(0)
        for i,k,j in product((1,2),middle,(1,2)):
            w = pi[i]*m[i][k]*m[k][j]
            top += w*(i==j)
            bottom += w
        triples[name] = top/bottom
    return v,triples


def enumerate_paths(pi,m,p,q):
    """Accumulate integer-scaled change counts and conditional permutation means."""
    s = lcm(*(u.denominator for u in pi))
    t = lcm(*(u.denominator for row in m for u in row))
    trans = tuple(tuple(int(t*u) for u in row) for row in m)
    words = [[0]*(2**n) for n in range(9)]
    hits = [0]*9
    diff = [0]*9
    sizes = [0,0,0]

    def grow(n,i,w,bits,switches,squares):
        squares += 2*sizes[i]+1
        sizes[i] += 1
        words[n][bits] += w
        hits[n] += 1
        diff[n] += w*(n*switches-n*n+squares)
        if n<8:
            for j in STATES:
                grow(n+1,j,w*trans[i][j],bits*2+(j!=0),switches+(i!=j),squares)
        sizes[i] -= 1

    for i in STATES:
        grow(1,i,int(s*pi[i]),int(i!=0),0,0)
    binary = (p/(p+q),q/(p+q))
    clock = ((1-q,q),(p,1-p))
    output = {}
    for n in range(1,9):
        denom = s*t**(n-1)
        assert hits[n] == 3**n and sum(words[n]) == denom
        if n>=3:
            output[n] = F(diff[n],n*denom)
        for number,bits in enumerate(product((0,1),repeat=n)):
            w = binary[bits[0]]
            for i,j in zip(bits,bits[1:]):
                w *= clock[i][j]
            assert words[n][number] == denom*w
    return output


def test(params,d,stats):
    p,q,b,theta = params
    m = model(*params,d)
    rate,triples = direct(m.stationary,m.transition,*params)
    assert rate == m.change
    assert triples == {"BAB":m.same_bab,"BBB":m.same_bbb}
    assert all(audit(*params,name,w)==m.third for name,w in triples.items())
    observed = enumerate_paths(m.stationary,m.transition,p,q)
    direction = 2*q*b*(1-b)-(1-p)*theta
    for n,value in observed.items():
        assert excess(m,n) == value
        (lo,left),(hi,right) = bounds(*params,n)
        assert lo<=value<=hi
        if lo!=hi:
            assert direction*(right.third-left.third)>0
        else:
            assert not direction or right.third==left.third
    stats["cases"] += 1
    stats["zero transitions"] += min(map(min,m.transition))==0
    stats["equal outside shares"] += b==F(1,2)
    stats["no BB changes"] += not theta
    stats["repeated roots"] += m.second==m.third
    stats["binary words"] += 510
    stats["true paths at n=3 to 8"] += sum(3**n for n in range(3,9))
    stats["verified excesses"] += len(observed)
    return m,observed


def example():
    p,q,b,theta = params = (F(1,4),F(5,6),F(3,4),F(1,3))
    print("example p q b theta",*params)
    for d in (F(-7,64),F(-1,64)):
        m,values = test(params,d,Counter())
        assert min(map(min,m.transition)) > 0
        assert m.change == F(15,26) and abs(m.third) == F(1,16)
        assert all(m.third*h > 0 for h in values.values())
        print("d",d,"true shares",*m.stationary,"true rate",m.change)
        for row in m.transition:
            print(" ",*row)
        print(" lambda mu BAB BBB",m.second,m.third,m.same_bab,m.same_bbb)
        print(" H3, H8",values[3],values[8])
    for n in (3,8,100):
        (lo,left),(hi,right) = bounds(*params,n)
        print("sharp endpoints n",n,"mu",left.third,right.third,"H %.10f %.10f"%(lo,hi))
    for offset in (F(1,10000),F(-1,10000)):
        changed = (p,q,b,theta+offset)
        row = [test(changed,d,Counter())[0] for d in (F(-7,64),F(-1,64))]
        assert all(excess(row[0],n)<0<excess(row[1],n) for n in range(3,9))
        earlier = [excess(u,100) for u in row]
        late = [excess(u,200) for u in row]
        print("perturbation",offset,"H3..H8 still opposite, H100 %.8f %.8f"%tuple(earlier))
        print(" H200 %.8f %.8f"%tuple(late))
        assert all(t*offset>0 for t in late)


def grid():
    values = tuple(F(i,4) for i in range(5))
    stats = Counter()
    for p,q,b in product(values[1:-1],repeat=3):
        for u,v in product(values,repeat=2):
            theta = b*u+(1-b)*v
            x,y = (1-p)*u,(1-p)*v
            d = b*x-(1-b)*y
            if not 0<=b+d/p<=1:
                stats["invalid entry probabilities"] += 1
                continue
            test((p,q,b,theta),d,stats)
    assert stats["cases"]+stats["invalid entry probabilities"]==675
    assert min(stats.values())>0
    for key,val in sorted(stats.items()):
        print(key,val)
    print("all word, audit and path comparisons exact")


if __name__ == "__main__":
    example()
    grid()
