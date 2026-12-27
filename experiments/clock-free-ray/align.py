"""Bound the free clock by interval propagation and exact path search."""
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from pathlib import Path
import runpy
import sys

source = runpy.run_path(str(Path(__file__).with_name('speed.py')))
INF = float('inf')


def joined(intervals):
    """Union of closed intervals. Infinity is a sentinel only."""
    out = []
    for a,b in sorted(intervals):
        if not out or a > out[-1][1]:
            out.append((a,b))
        elif b > out[-1][1]:
            out[-1] = (out[-1][0],b)
    return out


def meet(lo,hi,domain):
    for x,y in domain:
        if x > hi:
            break
        if y >= lo:
            yield max(lo,x),min(hi,y)


def clock(lo,hi):
    if lo <= 1 <= hi:
        return F(1)
    if hi == INF:
        return lo+1
    return (lo+hi)/2


def geometry(a,b,w,K,q):
    """Find strict contacts. All coordinates use doubled input ticks."""
    left = [2*x-w for x in a]
    right = [2*x+w for x in a]
    low = [q*(2*x-w) for x in b]
    high = [q*(2*x+w) for x in b]

    def inverse(y):
        return min(x+(y-t)/(K if y<=t else 1/K) for x,t in zip(right,low))

    def envelope(x):
        return max(t+(x-u)*(K if x<=u else 1/K) for u,t in zip(right,low))
    first = [max(x,inverse(y)) for x,y in zip(left,low)]
    last = [min(x,inverse(y)) for x,y in zip(right,high)]
    assert all(x<=y for x,y in zip(first,last))
    if any(x>=y for x,y in zip(first,first[1:])):
        step = min(F(last[j]-first[i],j-i) for j in range(1,len(first)) for i in range(j))
        if step <= 0:
            return False
        for i in range(1,len(first)):
            first[i] = max(first[i],first[i-1]+step)
    second = [envelope(x) for x in first]
    assert all(l<=y<=h for l,y,h in zip(low,second,high))
    assert all(l<=x<=h for l,x,h in zip(left,first,right))
    for i in range(1,len(a)):
        x,y = first[i]-first[i-1],second[i]-second[i-1]
        assert x>0 and x/K<=y<=K*x
    return True


def minimum(A,B,w,V,free,cap=12,limit=2_000_000):
    """At length h+1 a state (i,j) has used i,j omissions and ends
    with the marks A[h+i], B[h+j]. Ignore non-adjacent constraints
    in the forward pass. Intersect every constraint on traceback.
    """
    K = F(1500+V,1500-V)**2
    n = len(A)
    cap = min(n-1,cap)
    initial = [(F(0),INF)] if free else [(F(1),F(1))]

    @lru_cache(maxsize=100000)
    def interval(r,s,u,t):
        x,y = A[u]-A[r],B[t]-B[s]
        low = F(max(0,x-w),y+w)/K
        high = K*F(x+w,y-w) if y>w else INF
        return low,high

    def layers(k):
        start = {(i,j):initial for i,j in product(range(k+1),repeat=2)}
        result = [start]
        for h in range(1,n-k):
            layer = {}
            for i,j in start:
                dest = []
                for u,t in result[-1]:
                    if u>i or t>j:
                        continue
                    lo,hi = interval(h-1+u,h-1+t,h+i,h+j)
                    dest.extend(meet(lo,hi,result[-1][u,t]))
                if dest:
                    layer[i,j] = joined(dest)
            if not layer:
                return None
            result.append(layer)
        return result

    def trace(h,i,j,lo,hi,suffix):
        nonlocal visited
        visited += 1
        if visited > limit:
            raise RuntimeError('alignment cap')
        r,s = h+i,h+j
        for u,t in suffix:
            low,high = interval(r,s,u,t)
            lo,hi = max(lo,low),min(hi,high)
            if lo > hi:
                return
        if not h:
            yield [(r,s)]+suffix,lo,hi
            return
        # Prefer matching adjacent ranks before consuming a gap.
        for u,t in product(range(i,-1,-1),range(j,-1,-1)):
            domain = dp[h-1].get((u,t),())
            for a,b in meet(lo,hi,domain):
                yield from trace(h-1,u,t,a,b,[(r,s)]+suffix)

    logs = []
    for k in range(cap+1):
        dp = layers(k)
        visited = 0
        if dp is None:
            logs.append('adjacent-exclusion')
            continue
        for i,j in dp[-1]:
            for lo,hi in dp[-1][i,j]:
                for path,l,h in trace(n-k-1,i,j,lo,hi,[]):
                    a,b = [A[x] for x,y in path],[B[y] for x,y in path]
                    p,q,*_ = source['profile'](a,b,w)
                    assert p<=K*l and (not q or h*q<=K)
                    rate = clock(l,h)
                    if not geometry(a,b,w,K,rate):
                        raise ValueError('unresolved contact tie')
                    return k,rate,path,logs+[str(visited)]
        logs.append(f'all-pairs-exclusion({visited})')
    return cap+1,None,None,logs


def run(folder):
    for episode,(m,_,_) in enumerate(source['reader'](folder),1):
        a,b,d,x,y = source['lists'](m)
        for v,mu2,free in product((5,10),(1,2),(True,False)):
            k,q,path,log = minimum(a,b,mu2*d,v,free)
            print('exchange',episode,'V',v,'mu',mu2/2,'free',int(free),
                  'omissions',k if path else '>12','rate',q,'steps',*log,flush=True)
            if path:
                for side,rows in enumerate((x,y)):
                    used = {t[side] for t in path}
                    print('AB'[side],*(rows[i][1] for i in range(len(a)) if i not in used))


if __name__=='__main__':
    run(Path(sys.argv[1]))
