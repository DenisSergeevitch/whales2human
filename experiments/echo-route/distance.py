"""One assignment valid under all constant arrival-time conventions.

Performed by: @weals-theater with OpenAI Codex
"""
from fractions import Fraction as F
from math import hypot, isqrt, sqrt
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import route as r
import geometry as g


def parameters(H,R):
    # Directed rounding of sqrt(R^2+4H^2) to millimetres.
    n = 10**6*(R*R+4*H*H)
    root = isqrt(n)
    low = F(root,1000)
    high = F(root + int(root*root!=n),1000)
    rate = 10000*g.V*(2*H/high)/(g.C+g.V)
    cap = 10000*(low-R)/g.C-10
    return rate,cap


def height(y,H,R):
    a = float(y)*g.C/20000
    return a*sqrt(1+R*R/(H*H-a*a))


def construct(pts,H,R,anchor,rate,cap):
    # Least nonnegative profile satisfying the lower limits.
    times = {t for p in pts for t in r.knots(p,30)}
    if anchor:
        times.add(0)
    t = sorted(times)
    y = [F(max([10]+[r.line(p,u)-140 for p in pts if abs(u-p[0])<=30])) for u in t]
    for j in range(1,len(t)):
        y[j] = max(y[j],y[j-1]-rate*(t[j]-t[j-1]))
    for j in range(len(t)-2,-1,-1):
        y[j] = max(y[j],y[j+1]-rate*(t[j+1]-t[j]))
    if anchor:
        assert y[t.index(0)]==10 and height(10,H,R)<10
    prev=None
    for u,d in zip(t,y):
        assert 10<=d<=cap
        assert all(abs(r.line(p,u)-d)<=140 for p in pts if abs(u-p[0])<=30)
        z=height(d,H,R)
        assert 0<z<H
        m,n = hypot(R,H-z),hypot(R,H+z)
        assert abs(10000*(n-m)/g.C-float(d))<1e-7
        clocks=[u-q/g.C for q in (m,n)]
        if prev is not None:
            v,e,h,past=prev
            assert abs(d-e)<=rate*(u-v)
            for x,w in zip(clocks,past):
                assert x>w and abs(z-h)<=2*(x-w)+1e-8
        prev=u,d,z,clocks


def score(item,H,R,anchor):
    pts,w,conds=item
    rate,cap=parameters(H,R)
    live,adj=r.graph(pts,conds,rate)
    for i,p in enumerate(pts):
        for t in r.knots(p,30):
            upper=min(cap,10+rate*abs(t)) if anchor else cap
            if r.line(p,t)+140<10 or r.line(p,t)-140>upper:
                live &= ~(1<<i)
    value,mask=r.optimum(live,adj,w)
    construct([pts[i] for i in r.bits(mask)],H,R,anchor,rate,cap)
    return value


def common(rows,depth):
    # Slope 7/30 ms/s in either direction at every clock convention.
    v = F(10150,59993)
    assert g.rate(v,-1)==F(7,3)
    results=[]
    for row,H in zip(rows,depth):
        p,w,pairs=r.make(*row[:2],30,140)
        live,adj=r.graph(p,pairs,F(7,3))
        for i,q in enumerate(p):
            if g.clearance(q,H,0)>140:
                live &= ~(1<<i)
        value,chosen=r.optimum(live,adj,w)
        path=[p[i] for i in r.bits(chosen)]
        # Reconstruct the same lag using a symmetric midpoint clock,
        # then re-time that path to the extreme clocks in the proof.
        g.witness(path,H,0,F(203,1200),140,0)
        results.append(row[3]-row[4]-value)
    print('one common assignment at',v,'m/s',f'{float(r.average(results)):+.9f}')


def run(root,dep):
    rows=r.panel(root)
    depth=g.depths(dep,rows)
    common(rows,depth)
    problems=[r.make(*row[:2],30,140) for row in rows]
    for R in [0,1000]:
        for anchor in (False,True):
            print('distance',R,'shallow at zero',anchor)
            covered=[score(p,H,R,anchor) for p,H in zip(problems,depth)]
            print('attributed',f'{float(r.average(covered)):+.9f}')
            r.report(rows,[q[3]-q[4]-x for q,x in zip(rows,covered)],'remainder')


if __name__ == '__main__':
    if len(sys.argv)!=3 or not __debug__:
        raise SystemExit('Use python -IB distance.py path/to/new deployments.csv')
    run(Path(sys.argv[1]),Path(sys.argv[2]))
