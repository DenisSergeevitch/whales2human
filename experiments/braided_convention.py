"""Timing sensitivity for the fixed T-395 April 1 recording, in ms."""
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, pairwise
from pathlib import Path
import runpy
import sys
from types import SimpleNamespace


def reader():
    p = Path(__file__).with_name('braided_retiming.py')
    pin = 'ab3ac4658707bc964e112744dc9146f3e00302c4162f0e0d9629277eac66ddd6'
    if not __debug__ or p.is_symlink() or sha256(p.read_bytes()).hexdigest()!=pin:
        raise ValueError('Check reader')
    return SimpleNamespace(**runpy.run_path(str(p)))


r = reader()


def recording(root):
    rows = list(r.load(root,r.S01))
    a,b = [[t for t in rows if t.tag==tag] for tag in ('sw091a','sw091b')]
    links = r.links(a,b,True)
    rec, = {(x.rec,y.rec) for x,y in links if x.i==2720 and y.i==2790}
    calls = [(x,y) for x,y in links if (x.rec,y.rec)==rec]
    calls.sort(key=lambda t:t[0].times[0])
    pairs = []
    for i,j in combinations(range(len(calls)),2):
        x,y = calls[i][0],calls[j][0]
        dt = y.times[0]-x.times[0]
        if dt>10000:
            continue
        if dt<=1500 and len(x.times)==len(y.times) and all(
                abs(u-v)<2 for u,v in zip(x.gaps(),y.gaps())):
            continue
        pairs.append((i,j))
    assert len(calls)==15 and len(pairs)==45
    assert all({x.role,y.role}=={'1','2'} for x,y in calls)
    assert sum(calls[i][0].role!=calls[j][0].role for i,j in pairs)==25
    _,by = r.events(list(r.load(root,r.S19)))
    views = [[r.match(t,by) for t in link] for link in calls]
    print('recording',len(calls),len(pairs),'linked views',sum(t is not None for xy in views for t in xy))
    return calls,pairs,views


def applies(k,t,key):
    return {'A': k==0 and t.role!='1', 'B': k==1 and t.role!='1',
            'both': t.role!='1', 'wearer': t.role=='1', 'recorder': k==0}[key]


def onset(xy,delta,key):
    u,v = [t.times[0]-delta*applies(k,t,key) for k,t in enumerate(xy)]
    return u,v-u


def counts(calls,pairs,points):
    # All preselected comparisons, exact and rounded in 0.1 ms units.
    result = Counter()
    for i,j in pairs:
        if i not in points or j not in points:
            continue
        u,a = points[i]
        v,b = points[j]
        contrast = abs(a-b)
        limit = F(6,1000)*abs(v-u)
        change = calls[i][0].role!=calls[j][0].role
        result['N'] += 1
        result['different'] += change
        result['D' if change else 'S'] += contrast>2
        result['roundedD' if change else 'roundedS'] += round(10*contrast)>20
        result['moving'] += contrast>2+limit
        result['roundedMotion'] += round(10*contrast)-round(10*limit)>20
    return tuple(result[k] for k in ('N','different','D','S','roundedD','roundedS','moving','roundedMotion'))


def roots(a,b):
    # Roots for a linear contrast on z in [0,1] at each rounding half-step.
    if a==b:
        return set()
    lo,hi = sorted([a*10,b*10])
    return {(F(k,2)-10*a)/(10*(b-a)) for k in range(2*int(lo)-4,2*int(hi)+5)
            if k%2 and lo<=F(k,2)<=hi}


def cuts(left,right,pairs):
    z = {F(0),F(1)}
    for i,j in pairs:
        def diff(points):
            u,v = points[i]
            w,y = points[j]
            return v-y,F(6,1000)*(w-u)
        a,b = diff(left)
        c,d = diff(right)
        assert b>0 and d>0
        z |= roots(a,c) | roots(b,d)
        for sign in (-1,1):
            for level in [0,1]:
                x = sign*a-2-level*b
                y = sign*c-2-level*d
                if x*y<0:
                    z.add(x/(x-y))
    return sorted(z | {(x+y)/2 for x,y in pairwise(sorted(z))})


def span(calls,which,key,rate,band):
    # Pairwise error is affine or the maximum of two affine functions
    # because the order on A is fixed on this interval.
    low,high = band
    for i,j in combinations(sorted(which),2):
        def parts(delta):
            u,v = onset(calls[i],delta,key)
            w,y = onset(calls[j],delta,key)
            assert w>u
            return v-y,2+F(rate,1000)*(w-u)
        x,m = parts(band[0])
        y,n = parts(band[1])
        for sign in (-1,1):
            p,q = sign*x-m,sign*y-n
            if min(p,q)>0:
                return None
            if max(p,q)>0:
                cut = band[0]+(band[1]-band[0])*p/(p-q)
                if p>0:
                    low = max(low,cut)
                else:
                    high = min(high,cut)
    return (low,high) if low<=high else None


def show(calls,pairs):
    used = {u for p in pairs for u in p}
    witness = [i for i,(x,y) in enumerate(calls) if x.i in [2720,2721]]
    assert len(used)==14 and len(witness)==2 and tuple(witness) in pairs
    print('columns N different D S roundedD roundedS moving roundedMotion')
    print('raw',counts(calls,pairs,{i:onset(xy,0,'both') for i,xy in enumerate(calls)}))
    for key in ['A','B','both','wearer','recorder']:
        def points(d):
            return {i:onset(xy,d,key) for i,xy in enumerate(calls)}
        tested = [r.BAND[0]+z*(r.BAND[1]-r.BAND[0]) for z in cuts(
            points(r.BAND[0]),points(r.BAND[1]),pairs)]
        t = [counts(calls,pairs,points(d)) for d in tested]
        print(key,'counts min max',tuple(map(min,zip(*t))),tuple(map(max,zip(*t))))
        for label,idx in [('all',range(15)),('paired',used),('without witness',used-set(witness))]:
            for v in [0,6]:
                limits = span(calls,idx,key,v,r.BAND)
                errs = [r.error([points(d)[i] for i in idx],v) for d in r.BAND]
                print(key,label,v,'fit interval',limits,'worst error',float(max(errs)))
        x,y = [calls[i] for i in witness]
        margin = [[float(y[k].times[0]-x[k].times[1]+d*(
            applies(k,x[k],key)-applies(k,y[k],key))) for k in range(2)] for d in r.BAND]
        print(key,'margins at endpoints',margin)


def measured(calls,pairs,views):
    for strict in (True,False):
        for kind in ('median','first'):
            for key in ['A','B','both']:
                points = {}
                unsupported = []
                for i,(xy,ipis) in enumerate(zip(calls,views,strict=True)):
                    if None in ipis or any(t.center() is None for t in ipis) or (
                            strict and abs(ipis[0].center()-ipis[1].center())>F(1,10)):
                        unsupported.append(xy[0].i)
                        continue
                    shifts = [t.center() if kind=='median' else t.ipi[0] for t in ipis]
                    if None in shifts:
                        unsupported.append(xy[0].i)
                        continue
                    u,v = [t.times[0]-shifts[k]*applies(k,t,key) for k,t in enumerate(xy)]
                    points[i] = u,v-u
                print('observed',strict,kind,key,len(points),counts(calls,pairs,points),
                      'error0,6',*[round(float(r.error(list(points.values()),v)),8) for v in (0,6)],
                      'missing',unsupported)


if __name__=='__main__':
    data, roster, ipi = recording(Path(sys.argv[1]))
    show(data,roster)
    measured(data,roster,ipi)
