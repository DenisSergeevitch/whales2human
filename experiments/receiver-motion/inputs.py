"""Data selection and exact pressure intervals. All geometry in mm, time ms.
Witness files store integer micrometers and emission pathlengths in nm.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from hashlib import sha256
from math import ceil,floor

import numpy as np
from scipy.io import loadmat
from read_free import read,S

HASHES = ['3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371',
          '277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8']


def raw(path):
    p = []
    for i,letter in enumerate('ab'):
        file = path/'S06'/f'sw15_090{letter}prh10.mat'
        assert sha256(file.read_bytes()).hexdigest()==HASHES[i]
        src = loadmat(file,variable_names=['fs','p'],squeeze_me=True)
        assert src['fs']==10 and src['p'].ndim==1 and np.isfinite(src['p']).all()
        p.append(src['p'])
    out = {}
    for start,pairs,*_ in read(path):
        assert (len(set(a[1] for a,b in pairs)),len(pairs))=={2092:(34,156),2173:(42,226)}[start]
        out[start] = tuple(tuple(F(row[side][0],S) for row in pairs) for side in (0,1))
    return out,p


@dataclass
class Track:
    t:tuple
    k0:int
    pressure:list  # exact mm
    low:list       # integer micrometers
    high:list

    @property
    def order(self):
        return sorted(range(len(self.t)),key=lambda i:self.t[i])

    def indices(self,t):
        k = floor(t/100)
        w = t/100-k
        i = k-self.k0
        return [(i,1-w),(i+1,w)] if w else [(i,F(1))]

    @property
    def used(self):
        return sorted({k for t in self.t for k,w in self.indices(t)})

    def interp(self,z,t):
        return sum(z[k]*w for k,w in self.indices(t))


@dataclass
class Problem:
    start:int
    stress:bool
    fixed:bool
    C:int
    V:int
    mu:F
    err:int
    b:F
    tracks:list

    def lag(self,i):
        return self.C*(self.tracks[1].t[i]-self.tracks[0].t[i]-self.b)


def problem(data,start,stress=False,fixed=False):
    times,p = data
    ts = times[start]
    C,V,mu,err = (1450,20,F(1),5000) if stress else (1500,10,F(1,2),1000)
    lags = [b-a for a,b in zip(*ts)]
    b = (min(lags)+max(lags))/2
    records = []
    for side,t in enumerate(ts):
        k0,k1 = floor((min(t)-mu)/100),ceil((max(t)+mu)/100)
        assert 30<k0<=k1<min(len(p[side]),(368510,324230)[side])
        pressure = [1000*F.from_float(float(x)) for x in p[side][k0:k1+1]]
        low = [max(1000,ceil((x-err)*1000)) for x in pressure]
        high = [floor((x+err)*1000) for x in pressure]
        if fixed:
            z = [max(1,round(x))*1000 for x in pressure]
            if not all(a<=v<=b0 for a,b0,v in zip(low,high,z)):
                raise ValueError('fixed pressure outside tube')
            low,high = z,z
        if any(a>b0 for a,b0 in zip(low,high)):
            raise ValueError('empty positive pressure tube')
        records.append(Track(t,k0,pressure,low,high))
    return Problem(start,stress,fixed,C,V,mu,err,b,records)


def envelope(track,step,chosen=None):
    """Exact vertical Lipschitz extension for all pressure knots (integer um)."""
    lo,hi = track.low.copy(),track.high.copy()
    if chosen:
        for i,z in chosen.items():
            if not lo[i]<=z<=hi[i]:
                raise ValueError('chosen depth outside tube')
            lo[i]=hi[i]=z
    for seq,inc in ((range(1,len(lo)),1),(range(len(lo)-2,-1,-1),-1)):
        for i in seq:
            lo[i] = max(lo[i],lo[i-inc]-step)
            hi[i] = min(hi[i],hi[i-inc]+step)
    if any(a>b for a,b in zip(lo,hi)):
        raise ValueError('vertical motion infeasible')
    return lo,hi


def extend(track,step,active):
    """Round float depths (m) at active knots to exact admissible integers (um)."""
    lo,hi = envelope(track,step)
    chosen = {}
    prev = None
    for i,target in sorted(active.items()):
        if prev is not None:
            span = (i-prev)*step
            lo[i] = max(lo[i],chosen[prev]-span)
            hi[i] = min(hi[i],chosen[prev]+span)
        if lo[i]>hi[i]:
            raise ValueError('failed extension')
        chosen[i] = min(hi[i],max(lo[i],round(target*1e6)))
        prev = i
    lo,hi = envelope(track,step,chosen)
    return [(a+b)//2 for a,b in zip(lo,hi)]
