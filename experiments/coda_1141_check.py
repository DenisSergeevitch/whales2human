"""Independent forward runs and scalar period, match and distance checks."""
import hashlib
import sys
from bisect import bisect_right
from fractions import Fraction
from math import isfinite
from pathlib import Path
from statistics import mean,median
from typing import NamedTuple
S = 10**9
PIN = '266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2'
PAIRS = {
    'sw14_119': ('ab',187017),
    'sw15_078': ('bc',124262),
    'sw15_090': ('ab',144972),
    'sw15_061': ('bc',383384),
    'sw18_140': ('ab',209346),
    'sw19_241': ('ab',423011),
    'sw21_215': ('ab',1357005),
}
REFERENCE = tuple(PAIRS)[:3]
TEST = tuple(PAIRS)[3:]
BEFORE,AFTER,PREV = 20,35,8


class Trial(NamedTuple):
    tag: str
    q: int
    cue: bool
    key: int
    period2: int
    features: tuple
    starts: tuple


def load(path):
    with path.open('rb') as f:
        h = hashlib.sha256()
        for chunk in iter(lambda:f.read(2**20),b''):
            h.update(chunk)
        assert h.hexdigest()==PIN
    used = {d+k:{} for d,(seq,lag) in PAIRS.items() for k in seq}
    with path.open() as f:
        next(f)
        for row in f:
            key,sec,name,z = row.split()
            tag = name.strip('"')
            if tag in used:
                ns = round(Fraction(sec)*S)
                used[tag].setdefault(ns,(int(key.strip('"')),float(z) if z !='NA' else float('nan')))
    result = {}
    for tag,rec in used.items():
        times = sorted(rec)
        result[tag] = times,[rec[t][1] for t in times],[rec[t][0] for t in times]
    return result


def runs(times,gaps,limit,lead):
    ticks = {}
    k = 0
    for j in range(1,len(times)-1):
        k = k+1 if 200000000<=times[j]-times[j-1]<=1500000000 else 0
        if k < gaps:
            continue
        a = times[j]
        for t in range(a+(-a)%(5*S),min(times[j+1],a+limit),5*S):
            ticks[t-lead] = j
    return ticks


def segment(t,u,n):
    return t[bisect_right(t,u-n*S):bisect_right(t,u)]


def exclude(a,b,q,strict):
    x,y = segment(a,q,20),segment(b,q,20)
    diff = sorted(xi-yi for xi in x for yi in y if abs(xi-yi)<=3*S)
    threshold = max(3 if strict else 4,
                    (min(len(x),len(y))+(9 if strict else 4))//(10 if strict else 5))
    return any(r-l <= 4000000 for l,r in zip(diff,diff[threshold-1:]))


def grid(data,day,shift,strict=False):
    ab,cs = PAIRS[day]
    u,v = day+ab[0],day+ab[1]
    local = {u:data[u],v:([x+cs*10000000+shift*S for x in data[v][0]],*data[v][1:])}
    result = []
    for a,b in [(v,u),(u,v)]:
        A,za,ka = local[a]
        B,zb,kb = local[b]
        ea = runs(A,5,7*S,0)
        eb = runs(B,PREV,1500000000,5*S)
        for q in sorted(ea.keys() & eb.keys()):
            if q-BEFORE*S<max(A[0],B[0]) or q+AFTER*S>min(A[-1],B[-1]):
                continue
            i,j = ea[q],eb[q]
            if not all(map(isfinite,(za[i],za[i-5],zb[j],zb[j-PREV]))):
                continue
            if exclude(A,B,q,strict):
                continue
            r = observation(local,a,b,q,i,j)
            result.append(r)
    return result


def observation(data,a,b,q,i,j):
    A,za,ka = data[a]
    B,zb,kb = data[b]
    t = q+5*S
    older = [B[v]-B[v-1] for v in range(j-7,j+1)]
    recent = [A[v]-A[v-1] for v in range(i-4,i+1)]
    pace = median(older)
    prior = segment(B,t,20)
    x = (pace/200000000,median(abs(g-pace) for g in older)/50000000,
         (t-B[j])/1500000000,sum(y-x>=2*S for x,y in zip(prior,prior[1:])),
         zb[j]/200,(zb[j]-zb[j-8])/10,median(recent)/200000000,za[i]/200,
         (za[i]-za[i-5])/10)
    v = j+1
    starts = []
    while B[v]<=t+20*S:
        starts.append((kb[v],B[v+1]-B[v]))
        v += 1
    return Trial(b,q//S,q-A[i]>=2*S,kb[j],int(2*pace),x,starts)


def endpoint(g,twop):
    for key,width in g.starts:
        if width>=twop:
            if 2*width>5*twop:
                return 'above',key,0.
            delta2 = min(abs(4*width-k*twop) for k in (3,5,7,9,11))
            delta1 = min(abs(4*width-k*twop) for k in (4,6,8,10))
            return 'band',key,(delta2-delta1)/(2*twop)
    return 'none',0,0.


def contrast(rows):
    results = []
    for tag in sorted({r.tag for r in rows}):
        treats,controls = [[r for r in rows if r.tag==tag and r.cue==c] for c in (True,False)]
        moved = {}
        observed = {}
        for sample in (treats,controls):
            for r,next_row in zip(sample,sample[1:]+sample[:1]):
                moved[r.q] = endpoint(r,next_row.period2)[2]
                observed[r.q] = endpoint(r,r.period2)
        for case in treats:
            candidates = [(sum(abs(j-i) for i,j in zip(case.features,x.features)),x.q)
                          for x in controls if abs(x.q-case.q)>=60]
            if len(candidates)<5:
                continue
            selected = [t for d,t in sorted(candidates)[:5]]
            actual = mean(observed[t][2] for t in selected)
            shifted = mean(moved[t] for t in selected)
            results.append((case,*observed[case.q],actual,moved[case.q],shifted,selected))
    return results


def f(v):
    return ' '.join(f'{x:.8f}' for x in v)


def display(mode,out):
    means = {}
    for day,records in out.items():
        kinds = [item[1] for item in records]
        distinct = {item[2] for item in records if item[1]=='band'}
        print('support',mode,day,len(records),len(distinct),
              *(kinds.count(k) for k in ('band','above','none')),
              sum(x[3]>0 for x in records),sum(x[3]<0 for x in records))
        means[day] = [mean(col) for col in zip(*(r[3:7] for r in records))]
        m,c,r,s = means[day]
        print('values',mode,day,f([m,c,m-c,r,s,r-s]))
        if '--cases' in sys.argv and mode!='spaced':
            for x,kind,key,y,z,v,w,clock in records:
                print('case',mode,x.tag,x.q,x.key,x.period2,kind,key,f([y,z,v,w]),*clock)
    for panel,dates in [('reference',REFERENCE),('comparison',TEST)]:
        for omit in ['none',*dates]:
            m,c,r,s = [mean(v) for v in zip(*(means[d] for d in dates if d!=omit))]
            print('panel',mode,panel,omit,f([m,c,m-c,r,s,r-s]))


def run(path):
    data = load(path)
    for mode,shift,strict in [('base',0,False),('minus',-1,False),('plus',1,False),('strict',0,True)]:
        results = {}
        for day in PAIRS:
            rows = grid(data,day,shift,strict)
            results[day] = contrast(rows)
            print('unmatched',mode,day,sum(r.cue for r in rows)-len(results[day]))
        display(mode,results)
        if mode=='base':
            thinned = {}
            for d,items in results.items():
                kept = []
                times = {}
                for item in items:
                    r = item[0]
                    if r.q-times.get(r.tag,-100)>=25:
                        kept.append(item)
                        times[r.tag] = r.q
                thinned[d] = kept
            display('spaced',thinned)


if __name__ == '__main__':
    run(Path(sys.argv[1]))
