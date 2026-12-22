"""T-1151. Six-call mixtures and label uncertainty in historical catalogues."""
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


def load(path,source,screen):
    if sha256(path.read_bytes()).hexdigest()!=PINS[source]:
        raise ValueError(path)
    groups=defaultdict(lambda:defaultdict(list))
    seen=defaultdict(list)
    cut=Counter()
    with path.open(encoding='utf-8-sig') as stream:
        for r in csv.DictReader(stream):
            if source=='S01':
                if int(r['codaNUM2018'])>4930:
                    continue
                u,t,n=r['Unit'],r['CodaType'],int(r['nClicks'])
                d=datetime.strptime(r['Date'],'%d/%m/%Y').date()
            else:
                u,t,n=r['socunit'],r['codatype'],int(r['nclicks'])
                if r['loc']!='HEL' or 'UNK' in u or u in ('Zakpylos','PylosVeneti'):
                    cut['group']+=1
                    continue
                d=date(*(int(r[k]) for k in ['year','month','day']))
            if not u or n not in range(3,11):
                cut['metadata']+=1
                continue
            iv=tuple(round(float(r[f'ICI{i}'])*1e9) for i in range(1,n))
            if min(iv)<=0:
                cut['intervals']+=1
                continue
            if screen and any(all(abs(x-y)<2000000 for x,y in zip(g,iv)) for g in seen[n,d]):
                cut['copy']+=1
                continue
            seen[n,d].append(iv)
            groups[u][d].append((n,t,iv))
    print('source',source,'filter',screen,'rows',sum(map(len,seen.values())),dict(cut))
    return groups


def estimate(start,end,q):
    v=[b-a for a,b in zip(start,end)]
    total=sum(x*x for x in v)
    if not total:
        return .5
    return min(1,max(0,sum((m-a)*x for m,a,x in zip(q,start,v))/total))


def score(train,test,mode):
    def centre(seq):
        return vector([tuple(x/sum(g) for x in g) for g in seq]),[mean(sum(g) for g in seq)]
    ref=[centre(v[:6]) for v in train]
    if ref[0][0]==ref[1][0]:
        return
    # A noiseless mixture of the two reference centroids should be recovered exactly.
    for k in [0,2,3,4,6]:
        q=[((6-k)*x+k*y)/6 for x,y in zip(ref[0][0],ref[1][0])]
        if abs(estimate(ref[0][0],ref[1][0],q)-k/6)>1e-8:
            raise ValueError("Noiseless reference mixture")
    a,b=test
    if mode=='last':
        a,b=a[::-1],b[::-1]
    if mode=='reverse-six':
        a,b=a[:6][::-1],b[:6][::-1]
    loss=[]
    for k in [0,2,3,4,6]:
        m=centre(a[:6-k]+b[:k])
        x,y=[estimate(ref[0][i],ref[1][i],m[i]) for i in (0,1)]
        loss.append((abs(x-k/6),abs(.5-k/6),abs(y-k/6)))
    return vector(loss)+(mean([loss[0][0],loss[-1][0]]),)


def mixture(groups,n,mode):
    data={u:{d:[g for z,t,g in v if z==n] for d,v in days.items()} for u,days in groups.items()}
    pairs={}
    for u,w in permutations(sorted(data),2):
        chosen=[]
        for a,b in [(u,w),(w,u)]:
            days=sorted(d for d,v in data[a].items() if len(v)>=6 and d not in data[b])
            if len(days)>=2:
                chosen.append((days[0],days[-1]))
        if len(chosen)<2 or max(d for d,e in chosen)>=min(e for d,e in chosen):
            continue
        train=[data[a][d] for a,(d,e) in zip((u,w),chosen)]
        test=[data[a][e] for a,(d,e) in zip((u,w),chosen)]
        v=score(train,test,mode)
        if v:
            pairs[u,w]=v
            if mode=='first':
                print('dates',u,w,chosen,'errors',fmt(v))
    units=sorted({u for u,w in pairs})
    def summary(drop):
        summaries=[]
        for a in units:
            v=[s for (u,w),s in pairs.items() if u==a and drop not in (u,w)]
            if v:
                summaries.append(vector(v))
        return vector(summaries)
    print('mix',mode,'ordered',len(pairs),'groups',len(units),'means',fmt(summary(None)))
    omissions=[summary(u) for u in units]
    for label,v in [('vs midpoint',[b-a for a,b,c,d in omissions]),
                    ('vs duration',[c-a for a,b,c,d in omissions]),
                    ('endpoint',[d for a,b,c,d in omissions])]:
        print(label,'omissions',fmt([min(v),max(v)]))
    jack=[x[1]-x[0] for x in omissions]
    print('jackknife SE vs midpoint',((len(jack)-1)*mean((x-mean(jack))**2 for x in jack))**.5)
    print('worst',max((v[0],k) for k,v in pairs.items()))


def choose(groups):
    blocks={}
    for u,days in groups.items():
        for d in sorted(days,reverse=True):
            named=defaultdict(list)
            unknown=Counter()
            for n,t,g in days[d]:
                if 'NOISE' in t:
                    unknown[n]+=1
                else:
                    named[n].append(t)
            if sum(map(len,named.values()))>=10 and unknown:
                spare=min(len(named[n])-m for n,m in unknown.items())
                print('challenge',u,d,'named',sum(map(len,named.values())),'noise',sum(unknown.values()),'minimum spare',spare)
                if spare>=0 and sum(map(len,named.values()))>unknown.total():
                    blocks[u]=(d,named,unknown)
                break
    return blocks


def profiles(blocks):
    rng=Random(49)
    days={}
    real={}
    simulated=[{} for _ in range(499)]
    for u,(d,named,missing) in sorted(blocks.items()):
        days[u]=d
        known=Counter(t for v in named.values() for t in v)
        real[u]=known,known+Counter({'?':missing.total()}),known+Counter({str(n)+'?':m for n,m in missing.items()})
    for sample in simulated:
        for u,(d,named,missing) in sorted(blocks.items()):
            hidden=Counter(t for n,m in sorted(missing.items()) for t in rng.sample(named[n],m))
            remaining=real[u][0]-hidden
            sample[u]=remaining,remaining+Counter({'?':hidden.total()})
    return days,real,simulated


def rank(data,days,which,drop):
    picks={}
    distances=[]
    for u in data:
        if u==drop:
            continue
        v=data[u][which]
        choices=[]
        for w in data:
            if days[w]==days[u] or w==drop:
                continue
            z=data[w][which]
            gap=sum(abs(v[k]*z.total()-z[k]*v.total()) for k in v.keys()|z.keys())
            tv=F(gap,2*v.total()*z.total())
            choices.append((tv,w))
            if u<w:
                distances.append(tv)
        picks[u]=min(choices)[1]
    return picks,mean(distances)


def noise(groups):
    blocks=choose(groups)
    if len({v[0] for v in blocks.values()})<3:
        print('noise','units',len(blocks),'means','none')
        return
    dates,actual,placebos=profiles(blocks)
    def change(left,right):
        return mean(int(y!=right[k]) for k,y in left.items())
    def comparison(drop=None):
        before,u=rank(actual,dates,0,drop)
        after,v=rank(actual,dates,1,drop)
        separate,w=rank(actual,dates,2,drop)
        rate=mean(change(rank(sample,dates,0,drop)[0],rank(sample,dates,1,drop)[0]) for sample in placebos)
        # Equal fraction : a common category shrinks distances by the same factor.
        frac=mean(F(z['?'],z.total()) for k,(x,z,h) in actual.items() if k!=drop)
        return change(before,after),rate,change(before,separate),u,v,w,(1-frac)*u
    print('noise','units',len(blocks),'means',fmt(comparison()))
    if len(set(dates.values()))>=4:
        omits=[comparison(u) for u in blocks]
        print('noise omission change gains',fmt([x[0]-x[1] for x in omits]))
        print('noise omissions',fmt(map(min,zip(*omits))),fmt(map(max,zip(*omits))))


for key,path,n in [('S01',Path(sys.argv[1]),5),('S782M',Path(sys.argv[2]),4)]:
    for screen in (True,False):
        v=load(path,key,screen)
        for mode in ['first','last','reverse-six']:
            mixture(v,n,mode)
        if key=='S01':
            noise(v)
