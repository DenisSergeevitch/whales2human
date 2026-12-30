"""Compare to T-3834 itself and a fresh vectorized company linkage."""
from collections import Counter, defaultdict
import csv
import gzip
from pathlib import Path
from hashlib import sha256
import sys
import numpy as np

home=Path(__file__).resolve().parent
exp=home.parent
files=[]
for line in (home/'inputs.sha256').read_text().splitlines():
    h,f=line.split()
    path=exp.parent/f
    assert sha256(path.read_bytes()).hexdigest()==h
    files.append(path)
sys.path.insert(0,str(exp/'two-ends'))
import more
G=more.G
raw=G.ROWS
direct=[]
admit=set()
for part,deps in G.A.SEASONS.items():
    where=np.array([q for q,a in enumerate(raw) if a['deployment'] in deps])
    pair,v,c=more.values(part,'sideways','sure')
    z=pair.W.plain()
    i,j=pair.i,pair.j
    ok=(np.abs((pair.W.a[i]-pair.W.a[j]+180)%360-180)>=15)&(abs(c)>.5)
    ok&=(abs(v[i])>.5)&(abs(v[j])>.5)&(c*v[i]*v[j]<0)
    print('direct',part,len(i),'sure pairs,',ok.sum(),'opposite')
    for l,r,m in zip(i,j,ok):
        a,b=where[l],where[r]
        admit.add(frozenset((a,b)))
        if m:
            direct.append((raw[b]['file'][:8],raw[a]['file'][:8],z[l]*z[r],a,b))
assert len(admit)==3739

with gzip.open(files[4],'rt') as f:
    speed=np.array([float(q['sideways'] or 'nan') for q in csv.DictReader(f)])
match=defaultdict(list)
for i,q in enumerate(raw):
    match[q['deployment'],q['file']].append(i)
angle=np.array([float(q['bearing']) for q in raw])
checked=[]
for f in files[1:3]:
    with open(f) as h:
        t=list(csv.DictReader(h))
    for site in sorted({q['station'] for q in t}):
        b=[q for q in t if q['station']==site and q['course']]
        if not b:
            continue
        c=np.array([float(q['course']) for q in b])
        a=np.array([float(q['bearing']) for q in b])
        near=np.zeros((len(b),len(raw)),dtype=bool)
        for i,q in enumerate(b):
            device,stamp,_=q['recording'].split('.')
            near[i,match[site+device[-3:],stamp[:-1]]]=True
        near&=abs((a[:,None]-angle+180)%360-180)<=5
        def sole(x):
            return np.where(x & (x.sum(0)==1) & (x.sum(1)==1)[:,None])
        l,r=sole(near)
        s=speed[r]/c[l]
        votes=s[(s>0)&np.isfinite(s)&(abs(c[l])>.5)]
        if len(votes)<10:
            continue
        i,j=np.where(near)
        near[i,j]=abs(speed[j]-c[i]*np.median(votes))<=.002
        i,j=sole(near)
        lookup=dict(zip(j,i))
        for key in admit:
            if not key.issubset(lookup):
                continue
            n,m=sorted(key,key=lookup.get,reverse=True)
            i,j=lookup[n],lookup[m]
            x,y=b[i],b[j]
            if not x['depth'] or not y['depth'] or abs(float(x['hour'])-float(y['hour']))>1.5:
                continue
            if x['recording']==y['recording'] and y['whale'] in x['not_with'].split():
                continue
            g=a[i]-a[j]
            u=np.cos(np.radians(g))
            if abs((g+180)%360-180)>=15 and abs(u)>.5 and c[i]*c[j]*u<0 and min(abs(c[i]),abs(c[j]))>.5:
                checked.append((x['station_day'][-8:],y['station_day'][-8:],
                                float(x['depth'])*float(y['depth']),n,m))


def verify(items,target):
    counts=Counter(raw[x]['deployment'] for _,_,_,x,_ in items)
    print('deployment',sorted(counts.items()))
    days=defaultdict(Counter)
    for day,_,_,x,_ in items:
        days[day][raw[x]['deployment']]+=1
    for day,parts in sorted(days.items()):
        if len(parts)>1:
            print(day,'shared instruments',sorted(parts.items()))
    for flag,(n,estimate,lo,hi) in zip([False,True],target):
        part=[r for r in items if not flag or not {'20180910','20180911'}.intersection(r[:2])]
        assert len(part)==n
        dates,idx,num=np.unique([r[0] for r in part],return_inverse=True,return_counts=True)
        assert len(dates)==len({(r[0],raw[r[3]]['deployment'][:3]) for r in part})
        z=np.bincount(idx,weights=[r[2] for r in part])/np.sqrt(num)
        w=np.sqrt(num)
        size=len(dates)
        picks=np.random.default_rng(21583834).choice(size,(10000,size))
        mult=np.array([np.bincount(a,minlength=size) for a in picks])
        score=[z.sum()/w.sum(),*np.quantile((mult@z)/(mult@w),[.025,.975])]
        print(n,'on',size,'dates,',len({i for row in part for i in row[3:]}),'tracks',
              ' '.join('%.6f'%q for q in score))
        np.testing.assert_allclose(score,[estimate,lo,hi],rtol=0,atol=.00000501)


verify(checked,[(13,1.45857,.22284,2.43676),(5,.27652,.13501,.48566)])
verify(direct,[(91,.54032,.21297,.91719),(50,.46837,.12881,.96836)])
assert {frozenset(z[3:]) for z in checked}<={frozenset(z[3:]) for z in direct}
print('All linked qualifying pairs also qualify directly.')
