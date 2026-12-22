"""T-780. Classify projected sixes among original fives using the older dates only."""
import argparse
from collections import defaultdict
import csv
from datetime import datetime
from decimal import Decimal as D
from hashlib import sha256
from pathlib import Path
from typing import NamedTuple

import numpy as np
from scipy.spatial import cKDTree


TAGS = '106a 114a 119a 061b 078a 085a 090a 091a 097a 100a 103a 115b'.split()
FILES = {
    'S01/DominicaCodas.csv':'53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45',
    'S19A/retag.csv':'17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856',
}


class Row(NamedTuple):
    day: str
    key: str
    line: int
    g: tuple


def sources(root):
    old, tests = [], []
    allkeys, alldays = [], []
    candidates = defaultdict(list)
    for file,pin in FILES.items():
        path = root/file
        if sha256(path.read_bytes()).hexdigest() != pin:
            raise ValueError(file)
        ids, days = set(), set()
        with path.open(encoding='utf-8-sig',newline='') as f:
            for i,r in enumerate(csv.DictReader(f),1):
                key = r['codaNUM2018']
                if not key or key in ids:
                    raise ValueError(i)
                ids.add(key)
                label = r['Date'].replace('-','/').replace('מרץ','03').replace('מאי','05')
                day = datetime.strptime(label,'%d/%m/%Y').date().isoformat()
                days.add(day)
                n = int(r['nClicks'])
                if n not in (5,6):
                    continue
                steps = tuple(D(r[f'ICI{j}'] or 0) for j in range(1,n))
                if min(steps)<D('.01'):
                    continue
                z = Row(day,key,i,steps)
                if 'Tag' not in r:
                    old.append(z)
                elif r['Focal']=='1.0':
                    candidates[day,n].append((r['Tag'][2:],r['Whale'],z))
        print(file,len(ids),'rows',len(days),'dates',min(days),max(days))
        allkeys.append(ids)
        alldays.append(days)
    print('whole releases shared keys, days',len(set.intersection(*allkeys)),len(set.intersection(*alldays)))
    for group in candidates.values():
        for tag,role,x in group:
            if tag in TAGS and role=='1' and not any(t!=tag and close(x,y,D('.002')) for t,_,y in group):
                tests.append(x)
    old_ids = {r.key:r for r in old}
    historical = [r for r in old if '2005'<=r.day[:4]<='2012' and r.day not in alldays[1] and r.key not in allkeys[1]]
    robust = []
    for n in (5,6):
        def subset(seq):
            return [r for r in seq if len(r.g)==n-1]
        targets = subset(tests)
        library = subset(historical)
        clean = [u for u in library if not any(close(u,v,D('.002')) for v in targets)]
        robust.extend(clean)
        print('marks',n,'S01 full, historical, strict, S19A',len(subset(old)),len(library),len(clean),len(targets))
        for seq in (subset(old),library):
            print(' overlap IDs, identical original gaps, within 2ms',
                  sum(t.key in {r.key for r in seq} for t in targets),
                  sum(t.g in {r.g for r in seq} for t in targets),
                  sum(any(close(t,u,D('.002')) for u in seq) for t in targets))
        print(' same key and identical original gaps',sum(t.key in old_ids and old_ids[t.key].g==t.g for t in targets))
    return old,historical,robust,tests


def close(x,y,bound):
    return all(abs(u-v)<=bound for u,v in zip(x.g,y.g))


def examples(source):
    # No edit = 0. Removing mark 2..5 gives labels 1..4 respectively.
    for r in source:
        g = r.g
        if len(g)==4:
            yield r,0,g
        else:
            for j in range(4):
                yield r,j+1,g[:j]+(g[j]+g[j+1],)+g[j+2:]


def design(group):
    return np.log(np.array([[x/sum(g) for x in g] for _,_,g in group],float))


def prepare(source):
    ex = list(examples(source))
    day = np.array([r.day for r,y,g in ex])
    labels = np.array([y for r,y,g in ex])
    largest = np.array([[int(x==max(g)) for x in g] for _,_,g in ex])
    shares = np.array([float(max(g)/sum(g)) for _,_,g in ex])
    return ex,day,labels,largest/largest.sum(1)[:,None],shares


def gate(source):
    _,day,y,longest,share = prepare(source)
    hit = longest[np.arange(len(y)),y-1]
    thresholds = np.arange(25,101)/100
    mark = share[:,None]>thresholds
    def avg(take,items):
        return np.mean([items[(day==d)&take].mean(0) for d in np.unique(day[take])],axis=0)
    h = avg(y>0,mark*hit[:,None])
    f = avg(y==0,mark)
    # Highest threshold among equally scoring rules intervenes least.
    return thresholds[np.flatnonzero((h-f)==max(h-f))[-1]]


def metrics(day,y,choices,label,details,ex):
    pred = np.stack(choices,axis=1)
    assigned = pred[np.arange(len(y)),:,y]
    edited = 1-pred[:,:,0]
    if details:
        for i,(row,k,g) in enumerate(ex):
            if np.min(assigned[i])<1:
                print(label,'error data row',row.line,'truth',k,'predicted labels',
                      *[','.join(map(str,np.flatnonzero(v))) for v in pred[i]])
    d = np.unique(day)
    by_date = []
    for one in d:
        drop = (day==one)&(y!=0)
        kept = (day==one)&(y==0)
        def mean(a):
            return a.mean(0) if len(a) else np.full(pred.shape[1],np.nan)
        row = [mean(assigned[drop]),mean(edited[drop]),mean(edited[kept])]
        by_date.append(row)
        print(label,one,'sixes, fives',sum(drop)//4,sum(kept),'H, S, F (shape threshold)',*np.round(row,6))
    print(label,'pooled hits flagged removals false edits',
          assigned[y>0].sum(0),edited[y>0].sum(0),edited[y==0].sum(0))
    a = np.array(by_date)
    def evaluate(a):
        h,s,f = np.nanmean(a,axis=0)
        score = (h+1-f)/2
        ppv = np.divide(h,s+99*f,out=np.zeros_like(h),where=(s+99*f)!=0)
        return score,h,s,f,ppv,.01*h+.99*(1-f)
    score,h,s,f,ppv,accuracy = evaluate(a)
    print(label,'balanced H S F correct-per-flag accuracy',*np.round([score,h,s,f,ppv,accuracy],9))
    print(label,'per 10000 correct, false, wrong slot',100*h,9900*f,100*(s-h))
    print(label,'common dates balanced',evaluate(a[np.isfinite(a).all(axis=(1,2))])[0])
    omit = np.array([evaluate(np.delete(a,i,axis=0))[0] for i in range(len(d))])
    rng = np.random.default_rng(34)
    draws = a[rng.integers(len(d),size=(10000,len(d)))]
    draws = draws[np.isfinite(draws).any(axis=1).all(axis=(1,2))]
    h,_,f = np.nanmean(draws,axis=1).transpose(1,0,2)
    samples = (h+1-f)/2
    def delta(x):
        return np.column_stack([x[:,0]-x[:,1],x[:,0]-.5])
    print(label,'gain over threshold, no edit. omission min max',delta(omit).min(0),delta(omit).max(0))
    print(label,'paired draws',len(draws),'limits',np.quantile(delta(samples),[.025,.975],axis=0))


def run(root,details):
    old,history,strict,test = sources(root)
    ex,day,y,longest,share = prepare(test)
    z = design(ex)
    for label,source in [('screen',old),('historical',history),('strict',strict)]:
        tr = list(examples(source))
        design_train = design(tr)
        kind = np.array([k for r,k,g in tr])
        distance = np.column_stack([cKDTree(design_train[kind==i]).query(z)[0] for i in range(5)])
        def decision(dist):
            best = dist==dist.min(axis=1,keepdims=True)
            return best/best.sum(1,keepdims=True)
        cond = decision(distance[:,1:])[np.arange(len(y)),y-1]
        hits = np.array([cond[(day==d)&(y>0)].mean() for d in np.unique(day[y>0])])
        print(label,'localization only: correct, average by date',cond[y>0].sum(),hits.mean())
        if label=='screen':
            continue
        value = gate(source)
        print(label,'threshold from training',value)
        rival = np.column_stack([share<=value,longest*(share>value)[:,None]])
        metrics(day,y,[decision(distance),rival],label,details,ex)


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('root',type=Path)
    p.add_argument('--details',action='store_true')
    args = p.parse_args()
    run(args.root,args.details)
