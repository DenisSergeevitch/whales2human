"""Seek one moving source, accept only independently verified rational trajectories."""
from fractions import Fraction as F
from pathlib import Path
import sys
import numpy as np
from scipy.optimize import linprog

sys.path.insert(0,str(Path(__file__).resolve().parent))
from motion import panel, directed, CASES, C, V, LIMIT


def solve(block,case,cap):
    points=sorted(a.main[0] for a in block)
    xs,ys=zip(*points)
    xm,ym=(max(xs)+min(xs))/2,(max(ys)+min(ys))/2
    n=len(points)
    # Times scaled to metres. Four unknowns per row plus inter-clock
    # offset and slack. A and B are receiver positions at their arrivals.
    eye=np.eye(4*n+2)
    x,y,p,A=np.split(eye[:-2],4)
    shift,gap=eye[-2:]
    e=x-p
    S=A+p
    B=A+2*p+y-x
    lhs,rhs=[],[]

    def at_most(row,limit):
        lhs.append(row+gap)
        rhs.append(float(limit))

    for i,(a,b) in enumerate(points):
        for row,val,rad in ((x[i],a-xs[0],case.sigma+case.rho*abs(a-xm)),
                            (y[i]-shift,b-ys[0],case.sigma+case.rho*abs(b-ym))):
            at_most(row,C*(val+rad))
            at_most(-row,C*(rad-val))
        at_most(p[i],4)
        at_most(-p[i],-1)
        at_most(x[i]-y[i],-1)
        if cap:
            at_most(y[i]-x[i],C*LIMIT)
        if i:
            for t,q in ((x,A),(y,B),(e,S)):
                elapsed=t[i]-t[i-1]
                moved=q[i]-q[i-1]
                for sign in (-1,1):
                    at_most(sign*moved-float(V/C)*elapsed,0)

    out=linprog(-gap,A_ub=lhs,b_ub=rhs,bounds=[(None,None)]*(4*n+1)+[(0,None)],method="highs")
    if not out.success or out.x[-1]<1e-6:
        return None
    numbers=[F(round(float(z)*10**8),10**8) for z in out.x]
    offset=numbers[-2]
    x,y,p,A=[numbers[i*n:i*n+n] for i in range(4)]
    source=[]
    first=[]
    second=[]
    for i in range(n):
        source.append(((x[i]-p[i])/C,A[i]+p[i]))
        first.append((x[i]/C,A[i]))
        second.append((y[i]/C,A[i]+2*p[i]+y[i]-x[i]))
    h=ys[0]-xs[0]-offset/C
    data=[(a-xs[0],b-xs[0]-h) for a,b in points]
    return verify(data,case,source,first,second,cap)


def verify(data,case,source,first,second,cap):
    for traj in (source,first,second):
        for (t,a),(u,b) in zip(traj,traj[1:]):
            assert t<u and abs(a-b)<=V*(u-t)
    xs,ys=zip(*data)
    for clock,motion in ((xs,first),(ys,second)):
        centre=(max(clock)+min(clock))/2
        for t,(u,a) in zip(clock,motion):
            assert abs(t-u)<=case.sigma+case.rho*abs(t-centre)
    inside=True
    for (e,s),(x,a),(y,b) in zip(source,first,second):
        assert e<x<y and a<s<b and 1<=s-a<=4
        assert (x-e)*C==s-a and (y-e)*C==b-s
        assert (y-x)*C>=1
        inside=inside and y-x<=LIMIT
    assert inside or not cap
    return inside


if __name__=='__main__':
    rows,skip=panel(*sys.argv[1:],quiet=True)
    for name in ("main","peaks"):
        case=CASES[name]
        for cap in (False,True):
            forced=attain=bounded=0
            for block in rows.values():
                required=bool(list(directed(block,case)))
                found=solve(block,case,cap)
                assert not required or found is None
                forced+=required
                attain+=found is not None
                bounded+=found is True
            print(name,"with cap",cap,"change required, single verified, within 0.2 s",forced,attain,bounded)
