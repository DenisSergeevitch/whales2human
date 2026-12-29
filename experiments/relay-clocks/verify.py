"""Second checks for T-4411. Performed by: @weals-theater with OpenAI Codex."""
from collections import Counter
from itertools import permutations, product
from math import isqrt
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import direct
import linear
import relay
import sample

ADJUST = np.array(list(product((-800,0,800),repeat=4)),dtype='float64')
CHECKS = Counter()


def inversion(times,positions,ref):
    # Independent numpy search pivoting at the first instrument.
    xyz = np.asarray(positions)/1000
    z = xyz[1:]-xyz[0]
    t = ADJUST+times
    dif = (t[:,1:]-t[:,0,None])*0.0014691
    try:
        inv = np.linalg.inv(z.T)
    except np.linalg.LinAlgError:
        return False
    s = (np.sum(z*z,axis=1)-dif*dif)@inv/2
    v = -dif@inv
    b = np.sum(s*v,axis=1)
    a = np.sum(v*v,axis=1)-1
    c = np.sum(s*s,axis=1)
    h = b*b-a*c
    for d in (-1,1):
        with np.errstate(divide='ignore',invalid='ignore'):
            r = (d*np.sqrt(h)-b)/a
            r = np.where(a==0,-c/(2*b),r)
            p = xyz[0]+s+v*r[:,None]
        ok = (r>=0) & (np.min(dif,axis=1)+r>=0) & (p[:,2]>=1) & (p[:,2]<=2000)
        ok &= np.max(abs(p[:,:2]-xyz.mean(axis=0)[:2]),axis=1)<=25000
        for j in np.nonzero(ok)[0]:
            pos = np.rint(p[j]*1000).astype(np.int64)
            sent = round(float(t[j,0]-r[j]/0.0014691))
            pred = np.linalg.norm(np.asarray(positions)-pos,axis=1)/1.4691+sent
            if np.max(abs(pred-times))<=1000:
                return True
    return False


def probe(times,positions,ref):
    result = inversion(times,positions,ref)
    assert result==direct.fit(times,positions,ref)
    CHECKS['inversions'] += 1
    return result


def primary(rows):
    x = [p for marks,locs in rows for p in locs]
    lo = [t-1000-1-(10000*(6003+2*p[2])-1)//14691
          for marks,locs in rows for t,p in zip(marks,locs)]
    hi = [t+1000+1+(20010000-1)//14691 for marks,locs in rows for t in marks]
    def d(a,b):
        n = 100000000*sum((u-v)**2 for u,v in zip(a,b))
        return 0 if n==0 else 1+isqrt((n-1)//(14691*14691))
    return lo,hi,[[d(a,b) for a in x] for b in x]


def ids(u,omit):
    return [4*u+j for j in range(4) if j!=omit]


def one_path(data):
    lo,hi,d = data
    for u,v,w in permutations(range(3)):
        for p,q in product(range(4),repeat=2):
            left,right = ids(u,p),ids(v,q)
            common = set(range(4))-{p,q}
            # For a shared receiver an unknown constant offset cancels.
            a,b = 0,None
            for i in common:
                k,l = 4*u+i,4*v+i
                a = max(a,lo[l]-hi[k]-d[l][k])
                upper = hi[l]-lo[k]+d[l][k]
                b = upper if b is None else min(b,upper)
            if a*14591>b*14791:
                continue
            # A zero-offset witness also works with the third row.
            s = max(lo[l]-hi[k]-d[k][l] for k in left for l in right)
            t = min(hi[l]-lo[k]+d[k][l] for k in left for l in right)
            if max(0,s)*14591 <= t*14791:
                return True
            for r in range(4):
                part = [None]*3
                part[u],part[v],part[w] = left,right,ids(w,r)
                CHECKS['motion LP'] += 1
                if linear.possible(data,part,relay.Model(),motion=(u,v)):
                    return True
    return False


def reachable(data,arrows,part):
    lo,hi,d = data
    points = sum(part,[])
    for u,v in arrows:
        for i in part[u]:
            for j in part[v]:
                if i%4==j%4 and hi[j]+d[i][j]<lo[i]:
                    return False
    if all(hi[j]+d[i][j]>=lo[i] for u,v in arrows for i in part[u] for j in part[v]):
        return True
    # Retain actual arrival variables rather than eliminating them.
    # A clock can be eliminated between marks at the same instrument.
    CHECKS['arrival graph'] += 1
    edges = []
    for i,j in product(points,repeat=2):
        if i%4==j%4:
            edges.append((i,j,hi[j]-lo[i]))
        if i//4==j//4 or (j//4,i//4) in arrows:
            edges.append((i,j,d[i][j]))
    z = [0]*12
    for _ in range(len(points)):
        changes = False
        for i,j,w in edges:
            if z[j]>z[i]+w:
                z[j] = z[i]+w
                changes = True
        if not changes:
            return True
    return False


def possibilities(data):
    a=b=c=False
    for o in product(range(4),repeat=3):
        part = [ids(u,p) for u,p in enumerate(o)]
        if reachable(data,((0,1),(1,2),(0,2)),part):
            return True,True,True,True
        x = reachable(data,((0,1),),part)
        y = reachable(data,((1,2),),part)
        a,b,c = a or x,b or y,c or (x and y)
    return a,b,c,False


if __name__ == '__main__':
    items,days,profile = sample.load(*map(Path,sys.argv[1:]),probe=probe)
    for *_,rows in items:
        data = primary(rows)
        assert data==relay.measurements(rows,relay.Model())
        v = not one_path(data), *possibilities(data)
        assert v==relay.score(rows)
    print('independent agreement on all five decisions',len(items))
    print('independent inversions',CHECKS['inversions'])
    print('unresolved by station intervals or zero offsets, LPs',CHECKS['motion LP'])
    print('arrival graphs',CHECKS['arrival graph'])
