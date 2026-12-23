"""T-1139. Predict which gap is stable from contrasts between earlier labels."""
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
                if key=='S01':
                    if not 1<=int(r['codaNUM2018'])<=4930:
                        continue
                    d=datetime.strptime(r['Date'],'%d/%m/%Y').date()
                    a,b,t=r['Clan'],r['Unit'],r['CodaType']
                    n=int(r['nClicks'])
                elif key=='S02':
                    d=date.fromisoformat(r['date'])
                    if str(d.year)!=r['year']:
                        raise ValueError()
                    a,b,t=r['loc'],r['clan_name'],r['coda_type']
                    n=int(r['nclicks'])
                else:
                    d=date(*(int(r[k]) for k in ['year','month','day']))
                    a,b,t=r['loc'],r['dialectname'],r['codatype']
                    n=int(r['nclicks'])
            except ValueError:
                filtered['date']+=1
                continue
            if not 4<=n<=10 or set([a,b,t])&{'','NA','#N/A'} or 'NOISE' in t:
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


def shape(g):
    return tuple(x/sum(g) for x in g)


def centre(v):
    return tuple(map(median,zip(*v)))


def deviations(values):
    return [median(abs(x-median(col)) for x in col) for col in zip(*values)]


def win(x,y):
    return .5 if abs(x-y)<1e-12 else float(x>y)


def errors(x,y,data,profiles):
    return mean(win(dist(row,profiles[x]),dist(row,profiles[y])) for row in data[x])


def coverage(inputs):
    groups=defaultdict(lambda:defaultdict(lambda:defaultdict(list)))
    for d,i,a,b,t,g in inputs:
        groups[a,b,len(g)+1][d.year][t].append((d,g))
    for (a,b,n),years in sorted(groups.items()):
        early=defaultdict(list)
        for year,now in sorted(years.items()):
            train={t:v[:5] for t,v in early.items() if len(v)>=5}
            if len(train)>=3:
                yield (a,b,n,year),train,now
            for t,v in now.items():
                early[t].extend(g for d,g in v)


def guides(t,v,ref,typical):
    m=typical[t]
    slots=[i for i,x in enumerate(m) if i!=len(m)-1-i and 4*max(x,m[-1-i])<=5*min(x,m[-1-i])+1e-12]
    if not slots:
        return
    neighbors=sorted(set(ref)-{t},key=lambda u:(dist(m,typical[u]),u))
    test=deviations(v)
    training=deviations(ref[t])
    def choose(u):
        return max(slots,key=lambda i:round(abs(m[i]-typical[u][i]),12))
    def good(i):
        return win(test[-1-i],test[i])
    k=choose(neighbors[0])
    other=mean(good(choose(u)) for u in neighbors[1:])
    prev=win(training[-1-k],training[k])
    return good(k),.5,other,prev*good(k)+(1-prev)*(1-good(k))


def endpoints(train,now):
    days=sorted({d for v in now.values() for d,g in v})
    side={d:i%2 for i,d in enumerate(days)}
    available={t for t in train if {side[d] for d,g in now.get(t,())}=={0,1}}
    if len(available)<3:
        return
    def contrast(half,sl):
        data={t:[shape(next(g[sl] for d,g in now[t] if side[d]==half))] for t in available}
        prof={t:centre([shape(g[sl]) for g in train[t]]) for t in available}
        return [(errors(x,y,data,prof)+errors(y,x,data,prof))/2
                for x,y in combinations(sorted(available),2)]
    def concordance(h):
        pairs=list(zip(contrast(h,slice(2)),contrast(1-h,slice(-2,None))))
        return mean(win((x-a)*(y-b),0) for (x,y),(a,b) in combinations(pairs,2))
    return concordance(0),.5,concordance(1)


def analyze(key,inputs):
    output=defaultdict(list)
    inventory=defaultdict(set)
    groups=Counter()
    for d,i,a,b,t,g in inputs:
        inventory[d.year].add(d.isoformat())
    if '--dates' in sys.argv:
        for y,dates in sorted(inventory.items()):
            print('enrollment',y,*sorted(dates))
    for cell,early,now in coverage(inputs):
        a,b,n,y=cell
        groups['group-length-years with 3 types']+=1
        train={t:list(map(shape,v)) for t,v in early.items()}
        prof={t:centre(v) for t,v in train.items()}
        test={t:[shape(g) for d,g in v] for t,v in now.items() if t in early and len(v)>=5}
        if key!='S01':
            for t,v in sorted(test.items()):
                groups['later types with 5 rows']+=1
                scores=guides(t,v,train,prof)
                if scores:
                    output['guide'].append((y,t,scores,cell))
            if n>=6:
                scores=endpoints(early,now)
                if scores:
                    output['ends'].append((y,'-',scores,cell))
        if key!='S782M':
            spread={t:mean(dist(z,prof[t]) for z in train[t]) for t in test}
            five={t:v[:5] for t,v in test.items()}
            for x,z in combinations(sorted(five),2):
                diff=errors(x,z,five,prof)-errors(z,x,five,prof)
                accuracy=win((spread[x]-spread[z])*diff,0)
                output['direction'].append((y,x+'/'+z,(accuracy,.5),cell))
    print('opportunities',dict(groups))
    for section in (['direction'] if key=='S01' else ['guide','ends']+(['direction'] if key=='S02' else [])):
        sample=output[section]
        print(key,section,'ties',sum(r[2][0]==.5 for r in sample))
        print(key,section,'example miss',next((r for r in sample if r[2][0]<.5),None))
        panels=[None]
        if section=='guide' and sample:
            counts=Counter(t for _,t,_,_ in sample)
            panels.append(min(counts,key=lambda t:(-counts[t],t)))
        for omit in panels:
            scores=defaultdict(list)
            for y,t,v,c in sample:
                if t!=omit:
                    scores[y].append(v)
            values=[vector(v) for v in scores.values()]
            print(key,section,'omit',omit,'cases',sum(map(len,scores.values())),
                  'years',len(values),'means',fmt(vector(values)) if values else 'none')
            if not omit:
                for year,v in sorted(scores.items()):
                    print(year,len(v),fmt(vector(v)))
            if values:
                for i in range(1,len(values[0]) if section=='guide' else 2):
                    limits([v[0]-v[i] for v in values])


for key,path in zip(('S02','S782M','S01'),sys.argv[1:4],strict=True):
    for screen in (True,False):
        analyze(key,read(Path(path),key,screen))
