"""Synthetic geometry and negative controls. Does not use any field data."""
from copy import deepcopy
from fractions import Fraction as F
from itertools import product
from math import sqrt
from random import Random

from inputs import envelope,extend,problem,Track
from verify import signed,certify
from linear import initial
from proposal import build


def synthetic():
    # Both receivers at radius 100 m. The source is 75 m deep. Deliberately
    # alternate opposite ray choices across tags, first two emissions just
    # 1 ms apart. Their received order is reversed on A.
    u = [10000,10001,10400,10800,11100,11500]
    rays = [[1,0,0,1,0,1],[0,1,1,0,1,0]]
    d = [F(round(sqrt(100000**2+(75000+sign*3000)**2)*10**6),1500*10**6)
         for sign in (-1,1)]
    times = tuple(tuple(F(t-100*side)+d[r] for t,r in zip(u,rr)) for side,rr in enumerate(rays))
    assert times[0][0]>times[0][1] and times[1][0]<times[1][1]
    pressure = [[3.]*200,[3.]*200]
    pressure[0][103] = 3.25
    pressure[1][107] = 2.7
    data = {2092:times},pressure
    p = problem(data,2092,False,True)
    assert p.b==-100
    w = dict(start=2092,stress=False,fixed=True,source_um=75000000,reference_um=125000000,
             ray=rays,radius_um=[[100000000]*len(u) for _ in range(2)],
             depth_adjust_um=[],emission_nm=[t*p.C*10**6 for t in u],near=True)
    return data,p,w


def bad(p,w):
    try:
        certify(p,w)
    except AssertionError:
        return
    raise AssertionError('accepted deliberately invalid geometry')


def test():
    assert [signed(a,F(9)) for a in (-3,0,2,3,4)]==[-1,-1,-1,0,1]
    data,p,w = synthetic()
    positions = []
    report = certify(p,w,positions=positions)
    assert len(positions)==12 and report['mixed']==6
    assert report['min_gap_ms']==1 and report['peak_mps']==[2.5,3.0]
    assert all(lo<hi and hi-lo<F(1,10**6) for i,k,lo,hi,r,z in positions)
    new = deepcopy(w)
    certify(p,new,generate=True)
    certify(p,new)
    for edit in ('radius','speed','ray','order','emission','near','pressure'):
        trial = deepcopy(w)
        pp = deepcopy(p)
        if edit=='radius':
            trial['radius_um'][0][0] = -1
        elif edit=='speed':
            trial['radius_um'][0][1] += 100000
        elif edit=='ray':
            trial['ray'][0][1] ^= 1
        elif edit=='order':
            trial['emission_nm'][1] = trial['emission_nm'][0]
        elif edit=='emission':
            trial['emission_nm'][1] += 2000*10**6
        elif edit=='near':
            trial['near'] = False
        elif edit=='pressure':
            # A fast excursion wholly between acoustical marks.
            pp.tracks[0].pressure[3] += 3000
        bad(pp,trial)
    free = problem(data,2092)
    trial = deepcopy(w)
    trial['fixed'] = False
    trial['depth_adjust_um'] = [[0]*len(t.pressure) for t in free.tracks]
    certify(free,trial)
    trial['depth_adjust_um'][1][2] = 1000001
    bad(free,trial)
    print('Mixed orientations, reversed receptions, sub-ms enclosures, interior pressure motion, eight rejection tests passed')
    pt = initial(p,vz=4,timeout=10,quiet=True)
    assert pt is not None
    candidate = build(p,pt,1000)
    certify(p,candidate,generate=True)
    certify(p,candidate)
    print('Synthetic mixed-integer search and exact acceptance passed')


def check_envelope():
    rng = Random(271828)
    for _ in range(400):
        n = rng.randint(2,5)
        low = [rng.randint(0,6) for _ in range(n)]
        high = [v+rng.randint(0,3) for v in low]
        tr = Track((),0,[],low,high)
        step = rng.randint(0,3)
        valid = [v for v in product(*(range(a,b+1) for a,b in zip(low,high)))
                 if all(abs(j-i)<=step for i,j in zip(v,v[1:]))]
        try:
            lo,hi = envelope(tr,step)
        except ValueError:
            assert not valid
            continue
        assert low and lo==[min(x) for x in zip(*valid)] and hi==[max(x) for x in zip(*valid)]
        chosen = {k:rng.random()/1e5 for k in range(n) if rng.random()<.5}
        assert tuple(extend(tr,step,chosen)) in valid
    print('400 synthetic pressure envelopes agree with exhaustive paths')


if __name__=='__main__':
    test()
    check_envelope()
