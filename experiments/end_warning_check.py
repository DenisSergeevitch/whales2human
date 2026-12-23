"""Recount the May risk sets with interval lookups and challenge the pause."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import combinations
from math import log
from pathlib import Path
from random import Random
from statistics import median, mean
import sys

import soundfile
import xlrd

U = 10**9
D = U//4
P = .781


def recordings(folder):
    sheets, lengths = {}, {}
    same_day = defaultdict(list)
    for line in Path(__file__).with_name('may-audio.sha256').read_text().splitlines():
        p = folder/line.split()[-1]
        name = p.stem
        if name in {'sw143a_Coda_8','sw140b_Coda_27'}:
            continue
        tab = xlrd.open_workbook(p.with_suffix('.xls')).sheets()[0]
        if sorted(set(tab.col_values(1,1)))!=[0.,1.]:
            continue
        with soundfile.SoundFile(p) as f:
            length = round(len(f)*U/f.samplerate)
        lengths[name] = length
        calls = []
        for j in range(1,tab.nrows):
            role = int(tab.cell_value(j,1))
            t = tuple(round(Decimal(str(v))*U) for v in tab.row_values(j,4) if v!='')
            assert len(t)>=2 and 0<=min(t) and max(t)<length and sorted(set(t))==list(t)
            gaps = tuple(b-a for a,b in zip(t,t[1:]))
            day = name[2:5]
            same_day[day].append((name[:6],role,gaps))
            calls.append((t,role,j+1))
        pulses = sorted((x,r) for ts,r,_ in calls for x in ts)
        assert all(r==s or y-x>U//500 for (x,r),(y,s) in zip(pulses,pulses[1:]))
        sheets[name] = sorted(calls)
    for rows in same_day.values():
        for (i,b,g),(j,c,h) in combinations(rows,2):
            assert (i==j or not (b or c) or len(g)!=len(h) or
                    max(abs(u-v) for u,v in zip(g,h))>U//500)
    return sheets,lengths


class Window:
    def __init__(self, intervals):
        self.open = sorted(x for x,y in intervals if y>x)
        self.close = sorted(y for x,y in intervals if y>x)

    def __call__(self,t):
        return bisect_right(self.open,t)-bisect_right(self.close,t)


def ranges(a,lo,hi):
    # Each new click invalidates the apparent pause one nanosecond later.
    return Window([(u+lo,min(u+hi,v+1)) for t in a
                   for u,v in zip(t[1:],(*t[2:],t[-1]+hi))])


def design(sheet,rows,cases,diagnostics):
    a = [t for t,r,_ in rows if not r]
    b = [(t,i) for t,r,i in rows if r]
    pause = ranges(a,D,8*D)
    older = ranges(a,9*D,16*D)
    count = ranges(a,8*D,240*D)
    past = sorted(t[-1] for t,_ in b)
    final = sorted(t[-1] for t in a)
    projected = []
    for t in a:
        history = sorted((s[-1],s[-1]-s[0]) for s in a if s[-1]<=t[0]-2*D)
        dur = median(v for _,v in history[-5:]) if history else U
        projected.append((t[1],t[0],t[0]+dur))
    ix = [(s[0]-t[-1],t[-1],i,j,k) for k,((t,i),(s,j)) in enumerate(zip(b,b[1:]))
          if D<s[0]-t[-1]<=60*U]
    events = []
    for age,origin,src,dst,k in ix:
        risk = []
        for wait,e,i,_,l in ix:
            if wait<age:
                continue
            t = e+age
            own = bisect_left(past,t)-bisect_right(past,t-60*U)
            n = count(t)
            base = (1+n)**.18/(1+own)**.204
            alt = (1+n)**.16/(1+own)**.194
            truth = bisect_left(final,t)>bisect_right(final,t-8*D)
            guarded = bisect_right(final,t-D)>bisect_right(final,t-8*D)
            flags = [pause(t)>0,older(t)>0,truth,guarded]
            onset = any(r<t and D<=t-u<8*D for r,u,_ in projected)
            guess = any(r<t and D<=t-v<8*D for r,_,v in projected)
            future = any(t+D<u<=t+8*D for u in final)
            pace = l>0 and abs(2*b[l][0][0]-b[l-1][0][0]-t)<=2*D
            similar = abs((e-b[l][0][0])-(origin-b[k][0][0]))<=D
            if len(risk)==0 or e>risk[-1][0]:
                risk.append((e,base,alt,flags,onset,guess,future,pace,similar))
            else:
                raise ValueError('Wearer endings out of order')
        j = next(j for j,r in enumerate(risk) if r[0]==origin)

        def loss(index=None,scale=False,mask=None):
            def weight(r):
                w = r[1]*(2 if scale and r[7] else 1)
                if index=='alt':
                    return r[2]
                if index is None:
                    return w
                return w*(P if (r[3][index] if index<4 else r[index]) else 1)
            subset = [r for r in risk if mask is None or mask(r)]
            return -log(weight(risk[j])/sum(map(weight,subset)))

        base = loss()
        alt = loss('alt')
        gains = [base-loss(k) for k in range(7)]
        flags = [r[3][0] for r in risk]
        p = cases.pop((sheet,src,dst))
        assert list(map(int,p[:7]))==[age,len(risk),sum(flags),*risk[j][3]]
        assert max(abs(x-float(y)) for x,y in zip([base,alt,*gains[:4]],p[7:]))<1e-10
        same = lambda r:r[5]==risk[j][5]
        contrast = len({r[3][0] for r in risk if same(r)})>1
        exact = loss(mask=same)-loss(0,mask=same)
        duration = loss(mask=lambda r:r[8])-loss(0,mask=lambda r:r[8])
        pace_gain = loss(scale=True)-loss(0,scale=True)
        diagnostics.append((sheet,*gains,exact,pace_gain,duration,contrast))
        events.append((j,[r[0]+age for r in risk],[r[1] for r in risk],flags))
    return pause,events


def shift(events, detector, offset, length, f):
    total = 0
    for i, times, w, flags in events:
        if detector:
            bits = [bool(detector((t-offset)%length)) for t in times]
        else:
            k = int(f*len(times))
            bits = [flags[(j-k)%len(times)] for j in range(len(times))]
        adjusted = [a*(P if z else 1) for a,z in zip(w,bits)]
        total += log(adjusted[i]/sum(adjusted))-log(w[i]/sum(w))
    return total


def verify(folder,logfile):
    lines = [r.split() for r in logfile.read_text().splitlines()]
    cases = {(p[1],int(p[2]),int(p[3])):p[4:] for p in lines if p[0]=='event'}
    main = next(p for p in lines if p[0]=='overall')
    sheets,lengths = recordings(folder)
    rows, fits = [], {}
    for key in sorted(sheets):
        fits[key] = design(key,sheets[key],cases,rows)
    assert not cases
    by = Counter(r[0][:5] for r in rows)
    for prefix in ['sw140a','sw140b','sw143a','sw140','sw143']:
        selected = [r for r in rows if r[0].startswith(prefix)]
        stats = list(map(mean,zip(*(r[1:-1] for r in selected))))
        omit = [mean(r[1] for r in selected if r[0]!=s) for s in {r[0] for r in selected}]
        print('challenge',prefix,len(selected),*stats,sum(r[-1] for r in selected),
              min(omit),max(omit))
    observed = sum(r[1]/by[r[0][:5]] for r in rows)/2
    assert abs(observed-float(main[1]))<1e-10
    for seed in [466,1466]:
        rng = Random(seed)
        sims = []
        for _ in range(999):
            gain = 0
            for key,(det,ev) in fits.items():
                length = lengths[key]
                f = rng.random()
                delta = round(5*U+f*(length-10*U))
                gain += shift(ev,det if seed==1466 else None,delta,length,f)/by[key[:5]]/2
            sims.append(gain)
        tail = 1+sum(x>=observed-1e-12 for x in sims)
        if seed==466:
            assert tail==int(main[4]) and abs(mean(sims)-float(main[6]))<1e-10
        print('rotation',seed,tail,1000,mean(sims))
    print('verified',len(rows),observed)


if __name__=='__main__':
    verify(*map(Path,sys.argv[1:]))
