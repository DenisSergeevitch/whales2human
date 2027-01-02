"""Re-check LP candidates by exact support functions of concave hulls."""
from fractions import Fraction as Q
from functools import lru_cache
from itertools import pairwise
from math import ceil
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent.resolve()))
from panel_refine import parts

def gradient(A,B):
    return (B[1]-A[1])/(B[0]-A[0])

@lru_cache(None)
def hulls(n,r):
    pair,single=[],[]
    u=(1+r)**2/2
    for b in range(n//2+1):
        # h(b+m,n+m) = 2(n-b)-2(n-b)^2/(n+m).
        # Continuous maximizer under cost u is m=2(n-b)/(1+r)-n.
        d=int(2*(n-b)/(1+r)-n)
        candidates=sorted(m for m in {0,1,d,d+1,n-2*b} if 0<=m<=n-2*b)
        y=max(Q(2*(n-b)*(b+m),n+m)-u*m-(b==0<m) for m in candidates)
        for hull,x in [(pair,Q(2*b*(n-b),n)),(single,Q(b))]:
            point=(x,y)
            while len(hull)>1 and gradient(hull[-2],hull[-1])<=gradient(hull[-1],point):
                hull.pop()
            hull.append(point)
    return pair,single

def support(points, x, max_slope):
    # Supporting line over the hull at x, constrained to nonnegative slope <= cap.
    slope = next((gradient(a,b) for a,b in pairwise(points) if x<=b[0]),Q(0))
    slope=min(Q(max_slope),max(Q(0),slope))
    return slope,max(j-slope*c for c,j in points)

def certify(r,q,M):
    H,F=M*(1+r)**2/2,Q(0)
    for n,d,S,h in parts:
        C=Q((n-1)*(n-2),n)
        b=Q(n-d,2)
        pair,single=hulls(n,r)
        t,k=support(pair,C-q*(C-h),1)
        v,l=support(single,n-q*(n-b),2)
        opts=((k+t*C,S+t*(C-h)), (l+v*n,S+v*(n-b)))
        a,z=min(opts,key=lambda p:p[0]-q*p[1])
        H+=a
        F+=z
    return H,F

grid=[]
for i in range(101):
    r=Q(i,100)
    H,F=certify(r,Q(1),0)
    grid.append((2*(F-H)/(1+r)**2,r))
last,r=max(grid)
print("exact budget boundary",r,last,float(last),ceil(last)-1)
for M,r,guess,cost in [(144,Q(47,100),Q("0.9705655030901069"),101),
                       (210,Q(42,100),Q("0.9997789351005788"),13550)]:
    H,F=certify(r,guess,M)
    q=H/F
    h,f=certify(r,q,M)
    assert h-q*f==0
    assert 20*q**cost<=1<20*q**(cost-1)
    print("r",r,"M",M,"exact",q,float(q),"cost",cost)
    if M==144:
        for i in range(101):
            h,f=certify(Q(i,100),q,M)
            assert h-q*f>=0
        print("all ratio certificates passed")
