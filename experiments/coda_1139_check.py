"""T-1139. Independent median, classification and weighting replay."""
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
                if key=='S01':
                    if index>=4930:
                        break
                    d=date(*map(int,r[1].split('/')[::-1]))
                    area,group,label,start=r[14],r[15],r[13],4
                    n=int(r[2])
                elif key=='S02':
                    d=datetime.strptime(r[6],'%Y-%m-%d').date()
                    if d.year!=int(r[5]):
                        continue
                    area,group,label,start=r[4],r[0],r[2],12
                    n=int(r[10])
                else:
                    d=datetime.strptime(r[18],'%m/%d/%Y').date()
                    area,group,label,start=r[3],r[26],r[22],6
                    n=int(r[4])
            except ValueError:
                continue
            if n not in range(4,11) or 'NOISE' in label or any(x in ('','NA','#N/A') for x in (area,group,label)):
                continue
            gaps=tuple(round(F(x)*10**9) for x in r[start:start+n-1])
            if min(gaps)<=0:
                continue
            prior=earlier[n,d]
            if filt and any(max(abs(x-y) for x,y in zip(v,gaps))<2000000 for v in prior):
                continue
            prior.append(gaps)
            yield area,group,label,d,index,gaps


def shares(x):
    return [F(a,sum(x)) for a in x]


def med(z):
    return [median(v) for v in zip(*z)]


def sq(x,y):
    return sum((a-b)**2 for a,b in zip(x,y))


def mad(x):
    return median(abs(a-median(x)) for a in x)


def points(diff):
    return F(1,2) if not diff else F(int(diff>0))


def classify(a,b,test,protos):
    return mean(points(sq(g,protos[a])-sq(g,protos[b])) for g in test[a])


def endpoint(labels,exemplars,days,records,parity):
    first={}
    selected=slice(None,2) if parity==0 else slice(-2,None)
    for i in labels:
        first[i]=[shares(records[i][j][2][selected])
                  for j in range(len(records[i])) if records[i][j][0] in days][:1]
    templates={i:med([shares(x[selected]) for x in exemplars[i]]) for i in labels}
    return [classify(a,b,first,templates)+classify(b,a,first,templates)
            for a,b in combinations(labels,2)]


def recheck(key,p,screen):
    raw=defaultdict(list)
    for area,clan,label,d,num,v in rows(p,key,screen):
        raw[area,clan,len(v)].append((d,num,v,label))
    output=defaultdict(list)
    for (area,clan,n),block in raw.items():
        block.sort()
        for year in sorted({r[0].year for r in block}):
            exemplars=defaultdict(list)
            records=defaultdict(list)
            dates=set()
            for d,i,v,t in block:
                if d.year<year and len(exemplars[t])<5:
                    exemplars[t].append(v)
                if d.year==year:
                    records[t].append((d,i,v))
                    dates.add(d)
            library={t:[shares(x) for x in v] for t,v in exemplars.items() if len(v)==5}
            if len(library)<3:
                continue
            profiles={t:med(v) for t,v in library.items()}
            eligible={t:[shares(x) for d,i,x in v] for t,v in records.items() if len(v)>=5 and t in library}
            if key!='S01':
                for t,obs in eligible.items():
                    centre=profiles[t]
                    match=[(j,n-1-j) for j in range(n) if 2*j!=n-1 and F(4,5)<=centre[j]/centre[n-1-j]<=F(5,4)]
                    if not match:
                        continue
                    candidates=sorted(set(library)-{t},key=lambda a:(sq(centre,profiles[a]),a))
                    outcomes=[]
                    for rival in candidates:
                        a,b=min(match,key=lambda pair:-abs(centre[pair[0]]-profiles[rival][pair[0]]))
                        diff=lambda sample:mad([x[b] for x in sample])-mad([x[a] for x in sample])
                        observed=diff(obs)
                        if not outcomes:
                            prior=points(diff(library[t])*observed)
                        outcomes.append(points(observed))
                    output['guide'].append((year,t,[outcomes[0],F(1,2),mean(outcomes[1:]),prior]))
                if n>=5:
                    split=[set(sorted(dates)[i::2]) for i in range(2)]
                    valid=sorted(i for i in library if all(any(d in s for d,_,_ in records[i]) for s in split))
                    if len(valid)>=3:
                        scores=[]
                        for i in (0,1):
                            left=endpoint(valid,exemplars,split[i],records,0)
                            right=endpoint(valid,exemplars,split[1-i],records,1)
                            scores.append(mean(points((left[a]-left[b])*(right[a]-right[b]))
                                               for a,b in combinations(range(len(left)),2)))
                        output['ends'].append((year,'',[scores[0],F(1,2),scores[1]]))
            if key!='S782M':
                training={k:sum(float(sq(v,profiles[k]))**.5 for v in library[k]) for k in eligible}
                five={k:v[:5] for k,v in eligible.items()}
                for a,b in combinations(eligible,2):
                    d=classify(a,b,five,profiles)-classify(b,a,five,profiles)
                    output['direction'].append((year,'',[points((training[a]-training[b])*d),F(1,2)]))
    for mode in (['direction'] if key=='S01' else ['guide','ends']+(['direction'] if key=='S02' else [])):
        scores=output[mode]
        choices=[None]
        if mode=='guide' and scores:
            sizes=Counter(t for y,t,v in scores)
            choices.append(sorted(sizes,key=lambda x:(-sizes[x],x))[0])
        for removed in choices:
            counts=Counter(y for y,t,v in scores if t!=removed)
            vals=[sum(v[j]/counts[y] for y,t,v in scores if t!=removed)/len(counts)
                  for j in range(len(scores[0][-1]))] if counts else []
            print(key,mode,'omit',removed,'cases',sum(counts.values()),'years',len(counts),
                  'means',fmt(vals) if vals else 'none')


for key,path in zip(('S02','S782M','S01'),sys.argv[1:],strict=True):
    for screen in (True,False):
        recheck(key,Path(path),screen)
