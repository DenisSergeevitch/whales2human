"""Exact checks for the receiver-motion construction. No optimization imported."""
from fractions import Fraction as F
from bisect import bisect_right
from math import sqrt,isqrt,ceil,floor
from pathlib import Path
import json
import sys

from inputs import raw,problem

NM=10**6  # nm per mm


def signed(a,d2):
    """Sign of a - sqrt(d2)."""
    if a<0:
        return -1
    return (a*a>d2)-(a*a<d2)


def rootbounds(d2):
    lo = isqrt(d2.numerator*NM*NM//d2.denominator)
    return F(lo,NM),F(lo+1,NM)


class PathModel:
    def __init__(self,p,w,side):
        self.tr = tr = p.tracks[side]
        self.s = F(w['source_um'],1000)
        self.b = p.b if side else F(0)
        self.C = p.C
        self.rays = w['ray'][side]
        assert len(self.rays)==len(tr.t) and set(self.rays)<={0,1}
        self.z = [F(max(1,round(z))) for z in tr.pressure] if p.fixed else [
            F(round(1000*z)+adj,1000) for z,adj in zip(tr.pressure,w['depth_adjust_um'][side],strict=True)]
        assert min(self.z)>=1
        self.pressure_error = max(abs(z-v) for z,v in zip(self.z,tr.pressure))
        assert self.pressure_error<=p.err
        knots = {}
        for t,r in zip(tr.t,w['radius_um'][side],strict=True):
            assert type(r)==int and r>0
            rr = F(r,1000)
            assert t not in knots or knots[t]==rr
            knots[t] = rr
        self.tk = sorted(knots)
        self.r = [knots[t] for t in self.tk]
        points = sorted(set(self.tk).union(F(100*(tr.k0+i)) for i in range(len(self.z))))
        assert points[0]<=min(tr.t)-p.mu and points[-1]>=max(tr.t)+p.mu
        self.v2 = F(0)
        prev = None
        for t in points:
            r,z = self.pos(t)
            if prev is not None:
                a,b,c = prev
                v2 = ((r-b)**2+(z-c)**2)/(t-a)**2
                assert v2<=p.V**2,('speed',side,float(t),sqrt(float(v2)))
                self.v2 = max(self.v2,v2)
            prev = t,r,z

    def pos(self,t):
        i = bisect_right(self.tk,t)
        if i==0 or i==len(self.tk):
            r = self.r[0 if i==0 else -1]
        else:
            f = (t-self.tk[i-1])/(self.tk[i]-self.tk[i-1])
            r = self.r[i-1]+f*(self.r[i]-self.r[i-1])
        return r,self.tr.interp(self.z,t)

    def terms(self,t,i):
        r,z = self.pos(t)
        h = 2*self.rays[i]-1
        return self.C*(t-self.b),r*r+(self.s+h*z)**2

    def compare(self,t,i,u):
        a,d2 = self.terms(t,i)
        return signed(a-u,d2)

    def inner(self,t,i):
        a,d2 = self.terms(t,i)
        l,h = rootbounds(d2)
        return a-h,a-l


def certify(p,w,generate=False,positions=None):
    assert (p.start,p.stress,p.fixed)==(w['start'],w['stress'],w['fixed'])
    assert type(w['source_um'])==type(w['reference_um'])==int
    assert 0<w['source_um']<w['reference_um']
    if p.fixed:
        assert not w['depth_adjust_um']
    else:
        assert len(w['depth_adjust_um'])==2
        assert all(type(v)==int for side in w['depth_adjust_um'] for v in side)
    tr = [PathModel(p,w,k) for k in (0,1)]
    n = len(p.tracks[0].t)
    if generate:
        chosen = set()
        emits = []
        for i in range(n):
            # At each endpoint take a rational bound facing into the interval.
            lo = max(a.inner(a.tr.t[i]-p.mu,i)[1] for a in tr)
            hi = min(a.inner(a.tr.t[i]+p.mu,i)[0] for a in tr)
            left = floor(lo*NM)+1
            right = ceil(hi*NM)-1
            assert left<=right,('no overlap',i,float(hi-lo))
            target = (left+right)//2
            while target in chosen:
                target += 1
            if target>right:
                target = left
                while target in chosen:
                    target += 1
            assert target<=right
            emits.append(target)
            chosen.add(target)
        w['emission_nm'] = emits
    emits = w['emission_nm']
    assert len(emits)==len(set(emits))==n and all(type(v)==int for v in emits)
    mindist,maxdist,maxerr = F(10**20),F(0),F(0)
    for i,emit in enumerate(emits):
        u = F(emit,NM)
        for k,a in enumerate(tr):
            t = a.tr.t[i]
            lo,hi = t-p.mu,t+p.mu
            assert a.compare(lo,i,u)<0<a.compare(hi,i,u),('bad emission',k,i)
            while hi-lo>=F(1,10**6):
                mid = (lo+hi)/2
                if a.compare(mid,i,u)<0:
                    lo = mid
                else:
                    hi = mid
            maxerr = max(maxerr,abs(lo-t),abs(hi-t))
            mindist = min(mindist,p.C*(lo-a.b)-u)
            maxdist = max(maxdist,p.C*(hi-a.b)-u)
            # Position at midpoint of the certified arrival enclosure.
            tm = (lo+hi)/2
            r,z = a.pos(tm)
            if positions is not None:
                positions.append((i,k,lo,hi,r,z))
    near = w['source_um']<=10**9 and maxdist<=2000000
    if generate:
        w['near'] = near
    assert w['near']==near and maxerr<=p.mu and mindist>0
    times = sorted(emits)
    gap = min(b-a for a,b in zip(times,times[1:]))/(NM*p.C)
    return dict(start=p.start,stress=p.stress,fixed=p.fixed,n=n,
                source_m=w['source_um']/1e6,reference_m=w['reference_um']/1e6,
                near=near,offset_ms=float(p.b),range_m=[float(mindist/1000),float(maxdist/1000)],
                pressure_knots=[len(a.z) for a in tr],
                peak_mps=[sqrt(float(a.v2)) for a in tr],error_ms=float(maxerr),
                depth_error_m=[float(a.pressure_error/1000) for a in tr],
                reflected=[sum(a.rays) for a in tr],mixed=sum(x!=y for x,y in zip(*(a.rays for a in tr))),
                min_gap_ms=gap)


if __name__=='__main__':
    data = raw(Path(sys.argv[1]))
    for filename in sys.argv[2:]:
        with open(filename) as f:
            witness = json.load(f)
        p = problem(data,witness['start'],witness['stress'],witness['fixed'])
        print(json.dumps(certify(p,witness),sort_keys=True),flush=True)
