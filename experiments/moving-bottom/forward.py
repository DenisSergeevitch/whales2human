"""Synthetic controls for T-3794, with known direct and echo onset indices."""
import csv
from collections import Counter
from pathlib import Path
from math import hypot
import sys
from dataclasses import replace

import numpy as np
from scipy.ndimage import gaussian_filter1d, median_filter

sys.path.insert(0,str(Path(__file__).resolve().parent))
from score import C, M, EPS, limits, panel, witness

RATE = 200000
NFFT = 16384
FR = np.fft.rfftfreq(NFFT, 1/RATE)
KEEP = (FR > 1200) & (FR < 10000)
LAG = np.arange(1., 20.5+1e-9, .02)
BASIS = np.hanning(KEEP.sum())[:,None] * np.exp(2j*np.pi*FR[KEEP,None]*LAG/1000)
WINDOW = np.ones(4800)
WINDOW[:160] = .5 - .5*np.cos(np.pi*np.arange(160)/160)
WINDOW[-300:] = .5 + .5*np.cos(np.pi*np.arange(300)/300)
U = np.pi*6000*np.arange(-100,101)/RATE
PULSE = (1-2*U**2)*np.exp(-U**2)


def readout(cuts):
    """Independent implementation of the primary T-3412 spacing score."""
    assert len(cuts) >= 10
    spectrum = np.fft.rfft((cuts-cuts.mean(1,keepdims=True))*WINDOW, NFFT)
    power = np.log(abs(spectrum[:,KEEP])**2+1e-18)
    z = (power-power.mean(1,keepdims=True)) @ BASIS
    z /= (np.mean(abs(z)**2,axis=1,keepdims=True)**.5+1e-18)
    z /= np.maximum(1.,abs(z)/2)
    h = abs(z.sum(0))**2 / len(z)
    smoothed = gaussian_filter1d(h/np.maximum(1.,median_filter(h,201)),4.)
    inside = (LAG>=2.2) & (LAG<=10)
    idx = np.argmax(np.where(inside,smoothed,-1))
    peak = LAG[idx]
    rivals = inside.copy()
    for m, width in enumerate([.35,.45,.55],1):
        rivals &= abs(LAG - m*peak)>width
    q = smoothed[idx]/max(3.,np.max(smoothed[rivals]))
    return round(float(peak),3), round(float(q),3)


def track(t, candidate):
    _, sign, r0, z0, r1, z1 = candidate
    n, k = t.n, t.n//4+1
    f = np.clip((np.arange(n)-(k-1))/(n-2*k+1),0.,1.)
    r = r0+(r1-r0)*f
    w = M*(t.med + sign*t.drift*(f-.5))
    z = w*np.sqrt(.25+r**2/(4*t.H**2-w**2))
    assert abs(z[0]-z0)+abs(z[-1]-z1) <= EPS
    D, E, _, _ = paths(t,r,z)
    span = t.sec - (D[-1]-D[0])/C
    emit = np.linspace(0.,span,n)
    assert np.all(np.hypot(np.diff(r),np.diff(z)) <= 10*np.diff(emit))
    delay = (E-D)/M
    assert abs(np.median(delay)-t.med) <= EPS
    assert abs(np.ptp(median_filter(delay,5))-t.drift) <= EPS
    assert abs(np.ptp(emit+D/C)-t.sec) <= EPS
    return emit,r,z,w


def paths(t,r,z):
    return tuple(np.hypot(r,t.H+off+directed_z)
                 for off in (0.,2*t.h) for directed_z in (-z,z))


def depth_extrema(t,r,w):
    lo,hi = min(w),max(w)
    zlo = lo*np.sqrt(.25+min(r)**2/(4*t.H**2-lo**2))
    zhi = hi*np.sqrt(.25+max(r)**2/(4*t.H**2-hi**2))
    return zlo,zhi


def other(t,r,w,raw):
    checks = []
    for part, sl in enumerate((slice(None,t.n//2),slice(t.n//2,None)),1):
        # Echo first is unchosen if the observed pair is D1/E2.
        name = ('e' if (part==1)==t.direct_first else 'd')+str(part)
        if not raw[name+'_ipi_ms'] or float(raw[name+'_q'] or 0)<2:
            continue
        goal = float(raw[name+'_ipi_ms'])
        radii = (min(r[sl]),max(r[sl]))
        ds = depth_extrema(t,r[sl],w[sl])
        j = int(name[0]=='e')
        values = []
        for a in radii:
            for b in ds:
                lengths = paths(t,a,b)
                values.append((lengths[j+2]-lengths[j])/M)
        ok = min(values)-.25 <= goal <= max(values)+.25
        checks.append((name,goal,min(values),max(values),ok))
    return checks


def signals(t, motion, scenario):
    emit,r,z,_ = motion
    if scenario == 'fixed':
        r,z = np.full_like(r,r[0]), np.full_like(z,z[0])
    D,E,BD,BE = paths(t,r,z)
    spikes = []
    centres = []
    for polarity,base,copy in [(1,D,BD),(-1,E,BE)]:
        direct = np.rint((emit+base/C)*RATE).astype(int)
        centres.append(direct)
        spikes.extend(zip(direct,polarity*1000/base))
        if scenario in ('fixed','moving'):
            delayed = np.rint((emit+copy/C)*RATE).astype(int)
            spikes.extend(zip(delayed,polarity*500/copy))
        if scenario == 'internal':
            spikes.extend(zip(direct+1200,polarity*500/base))
    pos, amp = map(np.asarray,zip(*sorted(spikes)))
    out = {}
    for prefix,centre in zip('de',centres):
        x = np.zeros((len(centre),4800))
        for row,tc in zip(x,centre):
            i,j = np.searchsorted(pos, (tc-500,tc+4500))
            for p,a in zip(pos[i:j],amp[i:j]):
                k = p-tc+300
                start,stop = max(0,k),min(4800,k+len(PULSE))
                row[start:stop] += a*PULSE[start-k:stop-k]
        for h,a in enumerate((x[:t.n//2], x[t.n//2:]),1):
            out[prefix+str(h)] = readout(a)
    return out


def grade(t, read):
    def quality(pair):
        return min(read[k][1] for k in pair)
    def passes(pair):
        return quality(pair) >= 2 and abs(read[pair[0]][0]-read[pair[1]][0]) <= .15+1e-9
    pairs = [('d1','e2'),('d2','e1')]
    preferred = max(pairs,key=quality)
    observed = pairs[0 if t.direct_first else 1]
    recovers = (preferred==observed and passes(preferred) and
                all(abs(read[p][0]-goal)<=.25 for p,goal in zip(observed,(t.direct,t.echo))))
    return preferred[0], passes(preferred), passes(observed), recovers


def same_halves(cases, records, params):
    for ocean in ('Atlantic','Pacific'):
        tally = Counter()
        new = []
        for t in cases:
            if t.ocean != ocean:
                continue
            row = records[t.line]
            _,_,budget,_,old,_ = limits(t,*params)
            parts = []
            for k in ('1','2'):
                if all(row[p+k+'_ipi_ms'] and float(row[p+k+'_q'] or 0)>=2 for p in 'de'):
                    pair = replace(t,direct=float(row['d'+k+'_ipi_ms']),echo=float(row['e'+k+'_ipi_ms']))
                    parts.append(limits(pair,*params)[1])
            add = sum(parts) > budget+EPS
            tally[len(parts)] += 1
            tally['same'] += int(add)
            tally['union'] += int(old or add)
            if add and not old:
                new.append(t.line)
        print('same halves',params[0],ocean,'complete 0 1 2',*(tally[i] for i in range(3)),
              'same',tally['same'],'union',tally['union'],'added',*new)


def main(path):
    cases,_ = panel(path)
    with path.open(newline='') as file:
        records = dict(enumerate(csv.DictReader(file,delimiter='\t'),2))
    for p in [(10,.25,.01),(20,.5,2.01)]:
        same_halves(cases,records,p)
    counts = Counter()
    clean = []
    print('line model | D1 lag q D2 lag q E1 lag q E2 lag q | preferred_direct passes preferred/observed recovers')
    for t in cases:
        sol = min((q for s in (-1,1) if (q:=witness(t,s)) and q[0]<=10-EPS),default=None)
        if sol is None:
            continue
        data = track(t,sol)
        checks = other(t,data[1],data[3],records[t.line])
        print('track',t.line,t.dep,t.day,t.week,'other clear half checks',
              [(p,d,round(float(a),3),round(float(b),3),bool(ok)) for p,d,a,b,ok in checks])
        outcomes = {}
        for kind in ('moving','fixed','single','internal'):
            values = signals(t,data,kind)
            k,got,fixed,recovers = grade(t,values)
            print(t.line,kind,*(x for pair in values.values() for x in pair),
                  k,int(got),int(fixed),int(recovers))
            counts[kind] += int(got)
            outcomes[kind] = got
        if outcomes == {'moving':True,'fixed':False,'single':False,'internal':True}:
            clean.append(t.line)
    print('pass by model',sorted(counts.items()),'controlled examples',*clean)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
