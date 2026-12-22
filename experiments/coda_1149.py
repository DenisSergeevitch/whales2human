"""T-1149. Compare within-form clan contrasts across Pacific areas."""
import csv
import sys
from collections import Counter, defaultdict
from datetime import datetime, date
from hashlib import sha256
from itertools import combinations, product, permutations
from math import log, dist
from pathlib import Path
from random import Random
from statistics import median, mean, quantiles
from fractions import Fraction as F


PINS = {
    'S01':'53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45',
    'S02':'96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf',
    'S782M':'67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71',
}


def vector(values):
    return tuple(map(mean,zip(*values)))


def fmt(values):
    return ' '.join(f'{float(x):.9f}' for x in values)


def limits(gains):
    if len(gains)<2:
        print('no stable omissions')
        return
    n=len(gains)
    rng=Random(1135)
    omitted=[(sum(gains)-x)/(n-1) for x in gains]
    samples=[sum(rng.choices(gains,k=n))/n for _ in range(4999)]
    q=quantiles(samples,n=40,method='inclusive')
    print('omission',fmt([min(omitted),max(omitted)]),'paired bootstrap 95%',fmt([q[0],q[-1]]))


def read(path,key,screen):
    if sha256(path.read_bytes()).hexdigest()!=PINS[key]:
        raise ValueError(key)
    out=[]
    filtered=Counter()
    seen=defaultdict(list)
    with path.open(encoding='utf-8-sig') as stream:
        for i,r in enumerate(csv.DictReader(stream)):
            try:
                d=date.fromisoformat(r['date'])
                if str(d.year)!=r['year']:
                    raise ValueError()
                a,b,t=r['loc'],r['clan_name'],r['coda_type']
                n=int(r['nclicks'])
            except ValueError:
                filtered['date']+=1
                continue
            if not 3<=n<=10 or set([a,b,t])&{'','NA','#N/A'} or 'NOISE' in t:
                filtered['labels or count']+=1
                continue
            g=tuple(round(float(r[f'ICI{j}'])*1e9) for j in range(1,n))
            if min(g)<=0:
                filtered['gap']+=1
                continue
            old=seen[d,n]
            if screen and any(all(abs(x-y)<2000000 for x,y in zip(g,h)) for h in old):
                filtered['copy']+=1
                continue
            old.append(g)
            out.append((d,i,a,b,t,g))
    print('input',key,'filter',screen,'retained',len(out),'exclusions',dict(filtered))
    return sorted(out)


def med(v):
    return tuple(map(median,zip(*v)))


def shape(g):
    return tuple(x/sum(g) for x in g)


def template(rows):
    daily=defaultdict(list)
    for d,i,g in rows:
        daily[d].append(shape(g))
    return med(med(v) for v in daily.values())


def difference(calls,ref=None):
    centres=[]
    for obs in calls:
        kept=[r for r in obs if not ref or 20*max(sum(r[2]),ref)<=23*min(sum(r[2]),ref)]
        if not kept:
            return
        centres.append(template(kept))
    return tuple(a-b for a,b in zip(*centres))


def clean(labels,days,x,y):
    shared=days[x]&days[y]
    return [[r for r in labels.get(t,[]) if r[0] not in shared] for t in [x,y]]


def contrast(past,current,where,old,form,matched):
    for x,y in combinations(sorted(current),2):
        case=clean(current,where,x,y)
        if not all(case):
            continue
        all_refs=[]
        same=[]
        paired=[]
        for area,labels in past.items():
            if area==form[0]:
                continue
            ref=clean(labels,old[area],x,y)
            if not all(ref):
                continue
            tempo=median(sum(g) for seq in ref for d,i,g in seq) if matched else None
            pre=difference(ref,tempo)
            target=difference(case,tempo)
            if not pre or not target:
                continue
            score=lambda v:sum(a*b for a,b in zip(target,v))
            value=score(pre)
            all_refs.append(value)
            # Post-score diagnosis of the tempo restriction, fixed eligible cases.
            if matched:
                raw=sum(a*b for a,b in zip(difference(case),difference(ref)))
                same.append((raw,value))
            controls=[]
            for third in sorted(set(labels)-{x,y}):
                for a,b in [(x,third),(third,y)]:
                    alt=difference(clean(labels,old[area],a,b),tempo)
                    if alt:
                        controls.append(score(alt))
            if controls:
                paired.append((value,mean(controls)))
        if all_refs:
            yield 'matched' if matched else 'all',form+(x,y),(mean(all_refs),0.)
        if same:
            yield 'retained without band',form+(x,y),vector(same)
        if paired:
            yield 'replacement' if matched else 'unrestricted replacement',form+(x,y),vector(paired)


def novelty(prior,current,ever,omit,mask=False):
    if len(prior)<2:
        return
    first={t:v[0] for t,v in current.items()}
    seen={t for t in first if t in prior}
    last=max(d.year for v in prior.values() for d,i,g in v)
    frozen={t:[r for r in v if not omit or r[0].year!=last] for t,v in prior.items()}
    library=[(template(v),median(sum(r[2]) for r in v)) for v in frozen.values() if v]
    def errors(g):
        return min(dist(shape(g),v) for v,m in library),min(abs(log(sum(g)/m)) for v,m in library)
    for t in sorted(set(first)-ever):
        g=first[t][-1]
        eligible=[(abs(sum(g)-sum(first[z][-1])),first[z][1],z) for z in seen
                  if 20*max(sum(g),sum(first[z][-1]))<=23*min(sum(g),sum(first[z][-1]))]
        if eligible:
            u=min(eligible)[2]
            # Post-score challenge. Remove the matched familiar class entirely.
            if mask:
                library=[(template(v),median(sum(r[2]) for r in v)) for z,v in prior.items() if z!=u]
            if not library:
                yield t,None
                continue
            a,b=errors(g)
            c,d=errors(first[u][-1])
            order=lambda x:.5 if abs(x)<1e-12 else float(x>0)
            yield t,(order(a-c),.5,order(b-d))


def report(scores):
    for mode,rows in scores.items():
        areas=defaultdict(lambda:defaultdict(list))
        for (a,y,*rest),v in rows:
            if v:
                areas[a][y].append(v)
        means=[]
        total=sum(len(d) for d in areas.values())
        for a,years in sorted(areas.items()):
            means.append(vector([vector(v) for v in years.values()]))
            print(mode,a,sorted(years),fmt(means[-1]))
        print(mode,'scored',sum(bool(v) for k,v in rows),'abstained',sum(not v for k,v in rows),
              'years by area',total,'areas',len(means),'means',fmt(vector(means)) if means else 'none')
        if means:
            print('counterexample',min(((v[0]-v[-1],k,v) for k,v in rows if v),default=None))
            for i in range(1,len(means[0])):
                limits([v[0]-v[i] for v in means])


def run(data):
    history=defaultdict(lambda:defaultdict(lambda:defaultdict(list)))
    dates=defaultdict(lambda:defaultdict(set))
    scores={k:[] for k in ['matched','replacement','all','unrestricted replacement','retained without band','novel','hidden','masked']}
    by_year=defaultdict(list)
    for d,i,a,c,t,g in data:
        by_year[d.year].append((d,i,a,c,t,g))
    for year,events in sorted(by_year.items()):
        new=defaultdict(lambda:defaultdict(list))
        calendar=defaultdict(lambda:defaultdict(set))
        for d,i,a,c,t,g in events:
            new[a,len(g)+1,t][c].append((d,i,g))
            calendar[a][c].add(d)
        if '--dates' in sys.argv:
            print('enrolled dates',year,*sorted(set(d for d,*other in events)))
        for (a,n,t),cells in new.items():
            for mode,k,v in contrast(history[n,t],cells,calendar[a],dates,(a,year,n,t),True):
                scores[mode].append((k,v))
            for mode,k,v in contrast(history[n,t],cells,calendar[a],dates,(a,year,n,t),False):
                scores[mode].append((k,v))
        for a,n in sorted({(a,n) for a,n,t in new}):
            known={t:v[a] for (m,t),v in history.items() if m==n and a in v}
            for c in calendar[a]:
                prior={t:v[c] for t,v in known.items() if c in v}
                current={t:v[c] for (x,m,t),v in new.items() if x==a and m==n and c in v}
                for mode in ('novel','hidden','masked'):
                    for t,v in novelty(prior,current,set(known),mode=='hidden',mode=='masked'):
                        scores[mode].append(((a,year,c,n,t),v))
        for (a,n,t),cells in new.items():
            for c,v in cells.items():
                history[n,t][a][c].extend(v)
        for a,clans in calendar.items():
            for c,ds in clans.items():
                dates[a][c].update(ds)
    report(scores)
    support(history,dates)


def support(history,dates):
    changes=set()
    omissions=set()
    for (n,t),areas in history.items():
        for a,labels in areas.items():
            for x,y in combinations(sorted(labels),2):
                years=[{d.year for d,i,g in labels[c]} for c in [x,y]]
                common=set.intersection(*years)
                adequate=set.intersection(*[{u for u,k in Counter(d.year for d in dates[a][c]).items() if k>=2}
                                             for c in (x,y)])
                for u in common&adequate:
                    if all(sum(j<u for j in v)>=2 and any(j>u for j in v) for v in years):
                        changes.add((a,u,n,t,x,y))
                if sum(u>max(map(min,years)) for u in adequate)>=2:
                    omissions.add((a,n,t,x,y))
    print('support',len(changes),len(omissions))


for screen in (True,False):
    run(read(Path(sys.argv[1]),'S02',screen))
