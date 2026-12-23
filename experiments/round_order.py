"""Change in 17 timing descriptions under two millisecond grids."""
import argparse
from collections import Counter
import csv
from datetime import datetime
from fractions import Fraction
from hashlib import sha256
from itertools import accumulate, combinations, groupby, pairwise
from math import lcm
from pathlib import Path

import numpy as np


KEYS = ("longest shortest largest-step smallest-step maxima minima "
        "rise fall inversions bends half-time half-median half-range parity "
        "paired curvature trend").split()
PINS = ["53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
        "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"]


def read(path,i):
    if sha256(path.read_bytes()).hexdigest()!=PINS[i]:
        raise ValueError('Check version of '+path.name)
    rows,days,counts = [],set(),Counter()
    with path.open(encoding='utf-8-sig',newline='') as f:
        for n,r in enumerate(csv.DictReader(f),2):
            try:
                d = (datetime.strptime(r['date'],'%Y-%m-%d') if i else
                     datetime.strptime(r['Date'].replace('-','/'),'%d/%m/%Y')).date()
                days.add(d)
                if int(r[('nClicks','nclicks')[i]])<7:
                    counts['short']+=1
                    continue
                ms = [Fraction(r['ICI'+str(j)])*1000 for j in range(1,7)]
                if min(ms)<=0:
                    raise ValueError
                if min(ms)<1:
                    counts['submillisecond']+=1
                    continue
            except (ValueError,ZeroDivisionError):
                counts['invalid']+=1
                continue
            rows.append((d,n,ms))
    return rows,days,counts


def panels(dominica,pacific):
    a,b = read(dominica,0),read(pacific,1)
    for key,(rows,days,counts),other in [('S01',a,b[1]),('S02',b,a[1])]:
        size = Counter(d for d,n,g in rows)
        selected = []
        for d,n,g in rows:
            if size[d]<2:
                counts['singleton']+=1
            elif d in other:
                counts['overlap']+=1
            else:
                selected.append((d,n,g))
        distinct = {d for d,n,g in selected}
        print('selection',key,sum(counts.values())+len(selected),dict(counts),
              'kept',len(selected),len(distinct))
        yield key,selected


def sign(x):
    return (x>0)-(x<0)


def positions(x,op):
    v = op(x)
    return tuple(i for i,t in enumerate(x,1) if t==v)


def describe(x):
    delta = [b-a for a,b in pairwise(x)]
    jumps = list(map(abs,delta))
    second = [abs(b-a) for a,b in pairwise(delta)]
    turns = [i for i,(u,v) in enumerate(pairwise(delta),2) if u*v<0]
    peaks = sum(delta[i-2]>0 for i in turns)
    runs = [(s,len(list(part))+1) for s,part in groupby(map(sign,delta))]
    def longest(s):
        return max((n for k,n in runs if k==s),default=1)
    left,right = x[:3],x[3:]
    spread = lambda v:max(v)-min(v)
    return (positions(x,max),positions(x,min),positions(jumps,max),positions(jumps,min),
            peaks,len(turns)-peaks,longest(1),longest(-1),
            sum(u>v for u,v in combinations(x,2)),tuple(turns),
            sign(sum(right)-sum(left)),sign(sorted(right)[1]-sorted(left)[1]),
            sign(spread(right)-spread(left)),sign(sum(x[::2])-sum(x[1::2])),
            sum(b>a for a,b in zip(left,right)),positions(second,max),
            sign(sum((2*i-7)*v for i,v in enumerate(x,1))))


def measure(ms):
    tick = lcm(2,*(v.denominator for v in ms))
    g = [int(v*tick) for v in ms]
    native = describe(g)
    half = tick//2
    direct = describe([(x+half)//tick for x in g])
    stamps = list(accumulate(g,initial=0))
    cuts = sorted({0,tick,*((-v-half)%tick for v in stamps)})
    widths = [0]*len(KEYS)
    for a,b in pairwise(cuts):
        # At a rounding boundary, halfway up selects the right cell.
        t = [(v+half+a)//tick for v in stamps]
        value = describe([y-x for x,y in pairwise(t)])
        for j,(v,w) in enumerate(zip(value,native)):
            widths[j]+=(b-a)*(v!=w)
    return [(int(v!=w),Fraction(t,tick)) for v,w,t in zip(native,direct,widths)]



def examples(key,rows):
    # Describe the most discordant primary cases after the main comparison.
    for d,n,g in rows:
        if n not in ((3532,4519) if key=='S01' else (215,1620)):
            continue
        s = list(accumulate(g,initial=0))
        cuts = sorted({0,1,*((-v-Fraction(1,2))%1 for v in s)})
        out = Counter()
        for a,b in pairwise(cuts):
            t = [int(v+Fraction(1,2)+a) for v in s]
            out[describe([y-x for x,y in pairwise(t)])[0]]+=b-a
        print('example',key,d,n,describe(g)[0],describe([int(v+Fraction(1,2)) for v in g])[0],
              {p:float(w) for p,w in out.items()})

def summarize(key,rows,details):
    examples(key,rows)
    dates = sorted({d for d,n,g in rows})
    ix = {d:j for j,d in enumerate(dates)}
    size = len(dates)
    # Last axis is gap then click rounding.
    raw = [(d,n,measure(g)) for d,n,g in rows]
    values = np.asarray([v for d,n,v in raw],float)
    days = np.array([ix[d] for d,n,v in raw])
    counts = np.bincount(days)
    daily = np.array([values[days==i].mean(0) for i in range(size)])
    p = daily.mean(0)
    omitted = (daily.sum(0)-daily)/(size-1)
    weights = np.zeros((9999,size),dtype=np.int32)
    draws = np.random.default_rng(45962).integers(size,size=weights.shape)
    np.add.at(weights,(np.arange(len(weights))[:,None],draws),1)
    boot = (weights@daily.reshape(size,-1)/size).reshape(len(weights),len(KEYS),2)
    lo,hi = np.quantile(boot,[.025,.975],axis=0)
    status = []
    for j,name in enumerate(KEYS):
        if len(rows)<30 or size<5:
            state = 'open'
        elif p[j].min()<.01:
            state = 'fail'
        elif min(lo[j].min(),omitted[:,j].min())>.01:
            state = 'supported'
        else:
            state = 'open'
        status.append(state)
        pairs = [v[j] for d,n,v in raw]
        print('summary',key,name,len(rows),size,*p[j],*lo[j],*hi[j],
              *omitted[:,j].min(0),*omitted[:,j].max(0),state)
        print('counts',key,name,sum(a for a,b in pairs),float(sum(b for a,b in pairs)),
              sum(b==1 for a,b in pairs),sum(0<b<1 for a,b in pairs),
              sum(a and b==0 for a,b in pairs),sum(not a and b>0 for a,b in pairs))
        for flag in (0,1):
            cases = [(abs(a-b),d,n,b) for d,n,v in raw for a,b in [v[j]] if a==flag and a!=b]
            if cases:
                dist,d,n,b = max(cases)
                print('discordance',key,name,d,n,flag,float(b))
        if details:
            for day,i in ix.items():
                print('date',key,name,day,counts[i],*daily[i,j])
    return status


def review(path, selected, original, details):
    """After review. Repeat the existing date checks on two separately restricted panels."""
    fine = []
    for key, rows in selected:
        total = Counter(d for d, _, _ in rows)
        sub = [(d,n,g) for d,n,g in rows if any(v.denominator != 1 for v in g)]
        counts = Counter(d for d, _, _ in sub)
        kept = [r for r in sub if counts[r[0]] >= 2]
        print(key, 'whole calls, whole dates, singleton residuals',
              len(rows)-len(sub), len(total)-len(counts), len(sub)-len(kept))
        fine.append(summarize(key+'-fractional', kept, details))
    decisions(fine, 'fractional')

    dom = selected[0][1]
    recent = Counter(d for d, _, _ in dom if d.year >= 2014)
    spent = {'2015-04-01','2015-04-07','2015-04-10','2016-04-24','2016-05-12','2016-05-13'}
    print('S01 range and recent dates', min(d for d,_,_ in dom), max(recent),
          len(recent), sum(recent.values()), 'previously scored',
          sum(n for d,n in recent.items() if str(d) in spent))
    # Re-read every declared interval, not just the six scored ones.
    by_line = {n:d for d,n,_ in dom}
    groups = {}
    removed = set()
    with path.open(encoding='utf-8-sig', newline='') as f:
        for line,r in enumerate(csv.DictReader(f), 2):
            if line not in by_line:
                continue
            n = int(r['nClicks'])
            g = tuple(Fraction(r[f'ICI{i}'])*1000 for i in range(1,n))
            matches = groups.setdefault((by_line[line], n), [])
            for other,h in matches:
                if all(abs(x-y) < 2 for x,y in zip(g,h)):
                    print('possible repeat',other,line)
                    removed.add(line)
            matches.append((line,g))
    retained = [r for r in dom if r[1] not in removed]
    assert min(Counter(d for d,_,_ in retained).values()) >= 2
    single = summarize('S01-first', retained, details)
    decisions([single, original[1]], 'first')


def decisions(results, label):
    for name,pair in zip(KEYS,zip(*results)):
        verdict = ('fail' if 'fail' in pair else 'open' if 'open' in pair else 'supported')
        print(label,name,*pair,verdict)


if __name__=='__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('dominica',type=Path)
    ap.add_argument('pacific',type=Path)
    ap.add_argument('--dates',action='store_true')
    ap.add_argument('--review', action='store_true',
                    help='also check stored precision and possible repeated views')
    args = ap.parse_args()
    selected = list(panels(args.dominica,args.pacific))
    results = [summarize(k,rows,args.dates) for k,rows in selected]
    decisions(results, 'decision')
    if args.review:
        review(args.dominica, selected, results, args.dates)
