"""Recount independently using integer-scale medians, combinatorics and SciPy.
Pass the data directory and the two saved JSON outputs, in that order.
"""
from collections import defaultdict, Counter
import csv
from fractions import Fraction
import json
from math import comb
from pathlib import Path
import random
import sys
import numpy as np
from scipy.spatial.distance import cdist

root, f, h = map(Path, sys.argv[1:])
report = json.loads(f.read_text())
past = json.loads(h.read_text())


def read(path):
    with (root/path).open(encoding='utf-8-sig', newline='') as s:
        return list(csv.DictReader(s))


def ticks(s):
    v = Fraction(s)*10**7
    assert v.denominator == 1
    return int(v)


def med(v):
    a=sorted(v)
    return (a[len(a)//2]+a[(len(a)-1)//2])/2


def intervals(r):
    return [r[f'ICI{i}'] for i in range(1,int(r['nClicks']))]


all_calls=read('S19A/retagged.csv')
all_meta=read('S58B/codamd.csv')
metadata={int(x['codanum']):x for x in all_meta}
assert len(metadata)==len(all_meta)
assert len({r['codaNUM2018'] for r in all_calls})==len(all_calls)
focal=[r for r in all_calls if r['Whale']=='1' and float(r['Focal'])==1 and int(r['nClicks'])<=41]
gaps={r['codaNUM2018']:tuple(map(Fraction,intervals(r))) for r in focal}
groups=defaultdict(list)
for r in focal:
    groups[r['Tag'][:5],r['nClicks']].append(r)
blocked=set()
for v in groups.values():
    tg=np.array([r['Tag'] for r in v])
    ids=[r['codaNUM2018'] for r in v]
    for i, a in enumerate(ids):
        for j in np.flatnonzero(tg[:i]!=tg[i]):
            b=ids[j]
            if max(abs(x-y) for x,y in zip(gaps[a],gaps[b]))<=Fraction(1,500):
                blocked.update([a,b])
assert len(blocked)==report['selection']['excluded']['cross-tag match']
traces=defaultdict(list)
who, identities, test={}, {}, defaultdict(list)


def vector(r):
    n=int(r['nClicks'])
    if 3<=n<=10:
        x=np.array([float(i) for i in intervals(r)])
        if x.min()>0:
            return np.r_[np.log2([n,x.sum()]),x/x.sum(),np.zeros(10-n)]


for r in sorted(focal,key=lambda x:float(x['TsTo'])):
    key=r['codaNUM2018']
    m=metadata.get(int(key))
    if key in blocked or min(gaps[key])<=0 or not m:
        continue
    if not (r['Name']==m['whale'] and r['Name'] not in ('','UNID') and m['focal']=='True'
            and abs(Fraction(m['Duration'])-Fraction(r['Duration']))<=Fraction(1,1000)):
        continue
    t=r['Tag']
    who[t]=r['Name']
    identities[who[t]]=(r['Unit'],r['IDN'])
    for j in range(min(40,int(r['nClicks']))):
        val=ticks(r[f'IPI{j+1}'])
        if 10**7<=val<=7*10**7:
            traces[t].append(val)
    x=vector(r)
    if x is not None:
        test[t].append(x)
assert {t:len(v) for t,v in traces.items()}==report['selection']['sizes']


def result(dist, slots, actual=None):
    """Ways for one member to be the strict nearest in an unordered draw."""
    if actual is None:
        rc=0
        den=comb(len(dist),slots)
        wrong=sum(comb(sum(v>x for v in dist),slots-1) for x in dist if x<=500000)
    else:
        den=comb(len(dist),slots-1)
        rc=comb(sum(v>actual for v in dist), slots-1) if actual<=500000 else 0
        wrong=sum(comb(sum(v>x for v in dist),slots-2) for x in dist if x<=500000 and x<actual)
    return np.array([rc,wrong,den-rc-wrong])/den


def close(actual,expected):
    np.testing.assert_allclose(actual,expected,rtol=0,atol=2e-12)


for size in [128,64]:
    p=report['panels'][str(size)]
    width=size//16
    rand=random.Random(7731050)
    idx=np.arange(size).reshape(16,width)
    draws=np.array([[rand.choice(v) for v in idx] for _ in range(256)])
    masks={'block':np.arange(size).reshape(width,16),'grid':idx.T,'jitter':draws}
    macro=defaultdict(list)
    assert {q['tag'] for q in p['queries']}=={t for t,v in traces.items() if len(v)>=size}
    for q in p['queries']:
        tag=q['tag']
        name=who[tag]
        pool=defaultdict(list)
        for t,v in traces.items():
            if len(v)>=16 and t[:5]!=tag[:5]:
                pool[who[t]].append(med(v))
        library={k:med(v) for k,v in pool.items()}
        true=library.pop(name,None)
        assert q['known']==(true is not None)
        if true is not None:
            order=sorted(library,key=lambda a:(abs(library[a]-true),a))
            assert order[0]==q['nearest_training_rival']
        pulses=np.array(traces[tag][:size])
        rates={}
        for style,mask in masks.items():
            trials=pulses[mask]
            quantiles=np.arange(1,20)/20
            error=np.abs(np.quantile(pulses,quantiles)[:,None]-np.quantile(trials,quantiles,axis=1)).mean()/1e7
            close(error,q['diagnostics'][style]['error_ms'])
            vals,counts=np.unique(np.median(trials,axis=1),return_counts=True)
            for label,row in q['rates'][style].items():
                outcomes=[]
                for x in vals:
                    dist={a:abs(v-x) for a,v in library.items()}
                    hide=[dist[k] for k in order[:2]] if label=='hard' else list(dist.values())
                    slots=int(label) if label.isdigit() else len(hide)
                    miss=result(hide,slots)[1]
                    if true is not None:
                        present=hide[:1] if label=='hard' else hide
                        a=result(present,slots+(label=='full'),abs(x-true))
                        outcomes.append([miss,*a,(1-miss+a[0])/2])
                    else:
                        outcomes.append([miss])
                observed=np.average(outcomes,axis=0,weights=counts)
                close(observed,[row[k] for k in ['false','correct','wrong','refuse','S'] if k in row])
                rates[style,label]=observed[-1]
        if true is not None:
            macro[name].append([rates['grid','2'],rates['grid','full'],rates['block','full'],rates['grid','hard']])
    mean=np.mean([np.mean(group,axis=0) for group in macro.values()],axis=0)
    contrast=mean[0]-2*mean[1]+mean[2]
    close(contrast,p['returning']['contrast']['difference'])
    print(size,'checked every roster rate and quantile error. Scores',mean,'contrast',round(contrast,8))

# Build day weights anew. Compare distances via weighted matrices, cancelling query self terms.
archive=defaultdict(list)
for r in read('S01/DominicaCodas.csv'):
    day=r['Date'].replace('-','/')
    k=r['Unit'],r['IDN']
    if not (2005<=int(day[-4:])<=2012 and k[1].isdigit() and int(k[1]) not in (0,9999)):
        continue
    x=vector(r)
    if x is not None:
        archive[k].append((day,x))
hist={}
for k,v in archive.items():
    c=Counter(d for d,_ in v)
    if len(c)>=2 and len(v)>=10:
        hist[k]=(np.array([x for _,x in v]),np.array([1/(len(c)*c[d]) for d,_ in v]))
assert len(hist)==past['archive']['qualified_codes']
assert sum(len(v[0]) for v in hist.values())==past['archive']['qualified_calls']


def modify(a,mode):
    if mode=='length':
        return a[:,:2]
    if mode=='sorted':
        return np.c_[a[:,:2],np.sort(a[:,2:])]
    return a


def energy(tag,name,pair,mode):
    unit,code=identities[name]
    if mode=='peers':
        keys=[k for k in hist if k[0]==unit and k not in [identities[a] for a in pair]]
    else:
        keys=[(unit,code)]
    ref=modify(np.vstack([hist[k][0] for k in keys]),mode)
    w=np.concatenate([hist[k][1] for k in keys])/len(keys)
    x=modify(np.array(test[tag]),mode)
    return 2*cdist(x,ref).mean(axis=0)@w-w@cdist(ref,ref)@w


for test_type in ('hard','within_unit'):
    for pair,data in past[test_type].items():
        if data.get('excluded'):
            continue
        members=pair.split('/')
        for mode,body in data.items():
            for n,by_tag in body['margin'].items():
                rival=next(a for a in members if a!=n)
                for tag,margin in by_tag.items():
                    close(energy(tag,rival,members,mode)-energy(tag,n,members,mode),margin)
    print(test_type,'all reported timing margins checked')
