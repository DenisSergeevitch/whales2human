"""T-1149. Check templates with rational shares and year-first loops."""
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


def rows(p,key,filt):
    if sha256(p.read_bytes()).hexdigest()!=PINS[key]:
        raise ValueError(p)
    earlier=defaultdict(list)
    with p.open(encoding='utf-8-sig') as f:
        source=csv.reader(f)
        next(source)
        for index,r in enumerate(source):
            try:
                d=datetime.strptime(r[6],'%Y-%m-%d').date()
                if d.year!=int(r[5]):
                    continue
                area,group,label,start=r[4],r[0],r[2],12
                n=int(r[10])
            except ValueError:
                continue
            if n not in range(3,11) or 'NOISE' in label or any(x in ('','NA','#N/A') for x in (area,group,label)):
                continue
            gaps=tuple(round(F(x)*10**9) for x in r[start:start+n-1])
            if min(gaps)<=0:
                continue
            prior=earlier[n,d]
            if filt and any(max(abs(x-y) for x,y in zip(v,gaps))<2000000 for v in prior):
                continue
            prior.append(gaps)
            yield area,group,label,d,index,gaps


def centroid(observations):
    v=defaultdict(list)
    for day,idx,g in observations:
        v[day].append(tuple(F(z,sum(g)) for z in g))
    def centre(items):
        return tuple(map(median,zip(*items)))
    return centre(list(map(centre,v.values())))


def block(data,days,region,code,typ,other):
    barred=days.get((region,other),set())
    return [x for x in data.get((region,code,typ),()) if x[0] not in barred]


def components(data,days,region,pair,typ):
    a,b=pair
    return [block(data,days,region,a,typ,b),block(data,days,region,b,typ,a)]


def contrast_values(values,limit):
    a,b=[[r for r in seq if not limit or limit*20<=sum(r[2])*23 and sum(r[2])*20<=limit*23]
         for seq in values]
    if a and b:
        return [x-y for x,y in zip(centroid(a),centroid(b))]


def score_year(train,now,history,cal,year,groups):
    bytype=defaultdict(set)
    for loc,c,t in now:
        bytype[loc,t].add(c)
    areas=defaultdict(lambda:defaultdict(set))
    for loc,c,t in train:
        areas[t][loc].add(c)
    for (loc,t),names in bytype.items():
        for x,y in combinations(sorted(names),2):
            held=components(now,cal,loc,(x,y),t)
            observed=defaultdict(list)
            for ref,available in areas[t].items():
                if ref==loc or not {x,y}<=available:
                    continue
                old=components(train,history,ref,(x,y),t)
                if not all(old):
                    continue
                tempo=median([F(sum(g)) for d,i,g in old[0]+old[1]])
                def point(u,v):
                    return sum(i*j for i,j in zip(u,v))
                raw=contrast_values(held,None)
                if not raw:
                    continue
                unfiltered=point(raw,contrast_values(old,None))
                for name,control,limit in [('all','unrestricted replacement',None),('matched','replacement',tempo)]:
                    v=contrast_values(held,limit)
                    u=contrast_values(old,limit)
                    if not u or not v:
                        continue
                    z=point(v,u)
                    observed[name].append((z,F(0)))
                    if limit:
                        observed['retained without band'].append((unfiltered,z))
                    choices=[]
                    for rival in available-{x,y}:
                        for p in [(rival,y),(x,rival)]:
                            vv=contrast_values(components(train,history,ref,p,t),limit)
                            if vv:
                                choices.append(point(v,vv))
                    if choices:
                        observed[control].append((z,mean(choices)))
            for mode,v in observed.items():
                groups[mode].append((loc,year,vector(v)))


def novel_year(train,now,year,groups):
    prior=defaultdict(set)
    for loc,c,t in train:
        prior[loc].add(t)
    known=defaultdict(dict)
    first=defaultdict(dict)
    for (loc,c,t),v in now.items():
        if (loc,c,t) in train:
            known[loc,c,t[0]][t]=min(v)
        elif t not in prior[loc]:
            first[loc,c,t[0]][t]=min(v)
    for group,targets in first.items():
        loc,c,n=group
        old=[v for (a,b,t),v in train.items() if a==loc and c==b and t[0]==n]
        if len(old)<2:
            continue
        recent=max(d.year for v in old for d,i,g in v)
        for d,i,g in targets.values():
            candidates=[v for v in known[group].values() if 20*sum(g)<=23*sum(v[2]) and 20*sum(v[2])<=23*sum(g)]
            if not candidates:
                continue
            h=min(candidates,key=lambda v:(abs(sum(g)-sum(v[2])),v[1]))[2]
            for mode in ("novel","hidden","masked"):
                hidden=mode=="hidden"
                library=[[r for r in v if not hidden or r[0].year<recent] for v in old]
                if mode=="masked":
                    removed=next(t for t,v in known[group].items() if v[2]==h)
                    library=[v for (a,b,t),v in train.items() if a==loc and c==b and t[0]==n and t!=removed]
                templates=[(centroid(v),median([F(sum(r[2])) for r in v])) for v in library if v]
                def score(gaps):
                    q=[F(z,sum(gaps)) for z in gaps]
                    return min(sum((x-y)**2 for x,y in zip(q,m)) for m,d in templates),min(
                        max(F(sum(gaps))/d,d/sum(gaps)) for m,d in templates)
                out=None
                if templates:
                    a,b=score(g)
                    r,s=score(h)
                    sign=lambda val:F(1,2) if not val else F(int(val>0))
                    out=(sign(a-r),F(1,2),sign(b-s))
                groups[mode].append((loc,year,out))


def replay(drop):
    packed=defaultdict(list)
    observations=defaultdict(lambda:defaultdict(set))
    messages=defaultdict(set)
    for a,c,t,d,i,g in rows(Path(sys.argv[1]),'S02',drop):
        typ=len(g)+1,t
        packed[d.year].append((a,c,typ,d,i,g))
        observations[a,c][d.year].add(d)
        messages[a,c,typ].add(d.year)
    groups=defaultdict(list)
    past=defaultdict(list)
    days=defaultdict(set)
    for year,v in sorted(packed.items()):
        now=defaultdict(list)
        cal=defaultdict(set)
        for a,c,t,d,i,g in v:
            now[a,c,t].append((d,i,g))
            cal[a,c].add(d)
        score_year(past,now,days,cal,year,groups)
        novel_year(past,now,year,groups)
        for k,vv in now.items():
            past[k]+=vv
        for k,ds in cal.items():
            days[k]|=ds
    for name in ['matched','replacement','all','unrestricted replacement','retained without band','novel','hidden','masked']:
        tally=Counter((a,y) for a,y,v in groups[name] if v)
        wt=Counter(a for a,y in tally)
        n=sum(tally.values())
        means=[]
        if n:
            for j in range(3 if name in ['novel','hidden','masked'] else 2):
                means.append(sum(v[j]/tally[a,y]/wt[a] for a,y,v in groups[name] if v)/len(wt))
        print(name,'scored',n,'abstained',len(groups[name])-n,'years by area',len(tally),
              'areas',len(wt),'means',fmt(means) if means else 'none')
    change=rotate=0
    for (loc,x,t),yr in messages.items():
        for a,y in observations:
            if x>=y or loc!=a or (a,y,t) not in messages:
                continue
            prior=messages[a,y,t]
            qualify=[k for k in observations[a,x] if len(observations[a,x][k])>=2 and len(observations[a,y].get(k,()))>=2]
            change+=sum(k in yr&prior and all(len([j for j in v if j<k])>=2 and max(v)>k for v in [yr,prior]) for k in qualify)
            rotate+=int(sum(k>max(min(yr),min(prior)) for k in qualify)>=2)
    print('support',change,rotate)


for flag in (True,False):
    replay(flag)
