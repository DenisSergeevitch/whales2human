"""Separate construction of pair matches and an order check on their union."""
import csv
from collections import Counter
from fractions import Fraction as F
from itertools import product, combinations
from math import lcm
from pathlib import Path
import sys


def triples(raw, register):
    # After compare.py verifies file hashes, join triangles directly.
    def rows(p):
        return list(csv.DictReader(Path(p).read_text(encoding='utf-8-sig').splitlines()))
    R = dict(enumerate(rows(raw), 2))
    edges = Counter()
    nbr = Counter()
    for r in rows(register):
        if r['table']!='S19A':
            continue
        u, v = sorted((int(r['line']),int(r['other_line'])))
        if int(r['part'])==0:
            edges[u,v] += 1
        nbr.update((u,v))
    tied = Counter((r['Tag'], F(r['TsTo'])) for r in R.values())
    pos = Counter(r['Tag'] for r in R.values() if F(r['Focal'] or -1)==1)
    cut, = [tag for tag, n in pos.items() if n==50]
    assert Counter(F(r['Focal']) for r in R.values() if r['Tag']==cut
                   and F(r['TsTo'])>=30625)=={1:25,0:34}
    def get(i):
        r=R[i]
        if tied[r['Tag'],F(r['TsTo'])]!=1 or (r['Tag']==cut and F(r['TsTo'])>=30625):
            return None
        k = F(r['nClicks'] or 0)
        if k.denominator!=1 or not 3<=k<=41:
            return None
        stamps = [F(0)]
        for j in range(1,int(k)):
            length=F(r['ICI'+str(j)] or '0')
            if length < F(3,200):
                return None
            stamps.append(stamps[-1]+length)
        return tuple(stamps)
    for a,b in edges:
        for u,c in edges:
            if u!=b or not all(edges[i,j]==1 for i,j in ((a,b),(b,c),(a,c))):
                continue
            keys=(a,b,c)
            if not all(nbr[i]==2 for i in keys) or len({R[i]['Tag'] for i in keys})!=3:
                continue
            block=tuple(get(i) for i in sorted(keys,key=lambda i:R[i]['Tag']))
            if all(block):
                yield block


def matches(x,y,tol):
    # Iterate all pairs of masks. Compare elapsed times without dividing.
    scale=lcm(tol.denominator, *(f.denominator for f in x+y))
    a,b=([int(z*scale) for z in t] for t in (x,y))
    # v/c = .003. Thus k=6000/1000009.
    maxerr=int(4*tol*scale)*1000009
    for k in range(min(len(x),len(y))+1):
        for I in combinations(range(len(x)),k):
            for J in combinations(range(len(y)),k):
                P=tuple(zip(I,J))
                for (i,j),(u,v) in combinations(P,2):
                    dx,dy=a[u]-a[i],b[v]-b[j]
                    if abs(dx-dy)*1000009>6000*(dx+dy)+maxerr:
                        break
                else:
                    yield P


def joint(x,y,z,sig):
    # Alignments AB, AC, BC define columns iff they are transitive and
    # contracting their common pulses leaves the three orders acyclic.
    n,m,l=len(x),len(y),len(z)
    X=list(matches(x,y,sig))
    Y=list(matches(x,z,sig))
    Z=list(matches(y,z,sig))
    tables=set()
    for AB,AC,BC in product(X,Y,Z):
        A = dict((j,i) for i,j in AB)
        B = dict((k,i) for i,k in AC)
        C = dict((k,j) for j,k in BC)
        if any((j in A or k in B) and A.get(j)!=B.get(k) for j,k in BC):
            continue
        if any(i==p and C.get(k)!=j for i,j in AB for p,k in AC):
            continue
        U=list(range(n))
        V=[A.get(j,n+j) for j in range(m)]
        W=[V[C[k]] if k in C else B.get(k,n+m+k) for k in range(l)]
        triples=sum(k in B for k in C)
        a,b,c=len(AB)-triples,len(AC)-triples,len(BC)-triples
        t=(n-a-b-triples,m-a-c-triples,a,l-b-c-triples,b,c,triples)
        if t in tables:
            continue
        edges={(i,j) for d in (U,V,W) for i,j in zip(d,d[1:])}
        while edges:
            unblocked={i for i,j in edges}-{j for i,j in edges}
            if not unblocked:
                break
            edges={(i,j) for i,j in edges if i not in unblocked}
        else:
            assert sum(t)==len(set(U+V+W)) and min(t)>=0
            tables.add(t)
    return tables, sum(max(map(len,d)) for d in (X,Y,Z))


def brute(t, first=None):
    """Enumerate every total until no smaller error is possible."""
    lists = [{(s,j) for s,k in enumerate(t,1) if s & bit for j in range(k)}
             for bit in (1,2,4)]
    cells=[(x,y) for i,x in enumerate(lists) if first is None or i==first
           for y in lists if x is not y]
    if not any(x&y for x,y in cells):
        return F(0),None
    # Each nonzero overlap changes sign by N=a*b/h. Past the
    # maximum such N positive errors grow, zero-overlap errors fall.
    # Continue through their crossing as well.
    N=max(sum(t),1+max(map(len,lists)))
    best=(F(2),0)
    while True:
        vals=[F(len(x&y),len(x))-F(len(y-x),N-len(x)) for x,y in cells]
        loss=max(map(abs,vals))
        best=min(best,(loss,N))
        if loss==max(vals):
            return best
        N+=1


if __name__=='__main__':
    T=list(triples(*sys.argv[1:]))
    print('triangles',len(T))
    for s in (F(1,2000),F(1,400)):
        panels=[joint(*t,s) for t in T]
        def val(t):
            return t[2]+t[4]+t[5]+3*t[6]
        M=sum(max(map(val,z)) for z,_ in panels)
        print('sigma ms',s*1000,'separate',sum(b for _,b in panels),'joint',M,
              'union',sum(min(map(sum,z)) for z,_ in panels))
        for loss in (0,1):
            possibilities={tuple(map(sum,zip(*out))) for out in product(
                *[[t for t in z if val(t)>=max(map(val,z))-loss] for z,_ in panels])
                if sum(map(val,out))>=M-loss}
            print('slack',loss,'tables',len(possibilities),'best',min(map(brute,possibilities)))
