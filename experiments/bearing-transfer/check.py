"""Cross-fitted angular calibration for prior catalogue links. Standard library."""
import cmath
import csv
import gzip
import hashlib
import math
import sys
from collections import defaultdict
from functools import lru_cache
from pathlib import Path
from statistics import median, mean

src, keys = map(Path, sys.argv[1:3])
def require(test):
    if not test:
        raise ValueError('check release, ordering and split')

def sha(b):
    return hashlib.sha256(b).hexdigest()

s = keys.read_text(encoding='utf-8-sig').strip()
require(sha(s.encode())=='22794d44e29e5982da123198563199ff3aa774485624bf9ca370e9b63800f0f1')
reserve={(k[-3:],t) for k,t in list(csv.reader(s.splitlines()))[1:] if k.startswith('BLE')}
require(sha(src.read_bytes())=='c101b6e0cea2dc9645c29068ff99f4c38128a36f69cceda8656d5d32f3f692ee')
bad_days={v[:8] for k,v in reserve}
tracks=defaultdict(list)
with gzip.open(src,'rt') as f:
    for i,r in enumerate(csv.DictReader(f)):
        a,b=(r['recording_'+k].split('.')[1] for k in ('384','705'))
        if ('384',a) in reserve or ('705',b) in reserve:continue
        d=a[:8]
        # B sometimes starts just before midnight. Use the A date of the query.
        if not '20191028'<=d<='20191111':continue
        u,v=(cmath.rect(float(r['distance_'+k]),math.radians(float(r['bearing_'+k]))) for k in ('384','705'))
        tracks[d,a,b,r['whale']].append((round(float(r['time'])*10),i,u,v,float(r['depth_384']),float(r['depth_705'])))
days=sorted({k[0] for k in tracks})
queries=defaultdict(list)
for key,track in tracks.items():
    for q in sorted(track):
        menu={}
        for k,rr in tracks.items():
            if k[:3]!=key[:3]:continue
            v=min(rr,key=lambda row:(abs(row[0]-q[0]),row[1]))
            if abs(v[0]-q[0])<=300:menu[k]=v
        if len(menu)>1:
            require(menu[key]==q)
            queries[key[0]].append((key,q,menu))
            break

@lru_cache(None)
def fit(train):
    data=[v for k,v in tracks.items() if k[0] in train]
    pts=[(r[2],r[3],1/len(v)) for v in data for r in v]
    x=sum(a*w for a,b,w in pts)/len(data)
    y=sum(b*w for a,b,w in pts)/len(data)
    u=sum((a-x).conjugate()*(b-y)*w for a,b,w in pts)
    rot=u/abs(u)
    return rot,y-rot*x

def angle(b,p):
    return abs(math.degrees(cmath.phase(b/p)))

@lru_cache(None)
def scale(train):
    if len(train)<2:return 2.5
    values=[]
    for d in train:
        u,v=fit(train-{d})
        values.append(median(median(angle(r[3],u*r[2]+v) for r in group) for k,group in tracks.items() if k[0]==d))
    return min(12.5,max(2.5,1.4826*median(values)))

@lru_cache(None)
def offers(day,train,fixed):
    require(day not in train)
    u,v=fit(train)
    w=fixed or scale(train)
    out=[]
    for key,q,menu in queries[day]:
        p=u*q[2]+v
        costs=sorted((math.hypot(angle(r[3],p)/w,math.log(abs(r[3]/p))/0.12,(q[4]-r[5])/100),k) for k,r in menu.items())
        out.append((key,costs,[(c,i) for c,i in costs if i!=key]))
    return out

choices={}
def assess(day,train,fixed):
    n=len(queries[day])
    def abstain():
        for key,_,_ in queries[day]:choices[fixed,key]=(None,None)
        return [n,0,0,n,0]
    if len(train)<2:return abstain()
    rival=sorted(m[0][0] for d in train for _,_,m in offers(d,train-{d},fixed))
    if not rival:return abstain()
    cut=rival[len(rival)//20]
    def choose(x):
        if x[0][0]>=cut or len(x)>1 and x[1][0]-x[0][0]<=1e-10:return None
        return x[0][1]
    a=b=c=0
    for key,intact,deleted in offers(day,train,fixed):
        hit=choose(intact)
        a+=hit==key
        b+=hit is not None and hit!=key
        other=choose(deleted)
        c+=other is not None
        choices[fixed,key]=(hit,other)
    return [n,a,b,n-a-b,c]

def total(rows):
    return list(map(sum,zip(*rows)))

def evaluate(panel):
    print('date adaptive_degrees | fixed2.5 / fixed7.5 / adaptive: n correct wrong hold substitutions')
    scores=[]
    for d in panel:
        if not queries[d]:continue
        train=frozenset(t for t in panel if t!=d and (t<'20191105')==(d<'20191105'))
        rows=[assess(d,train,f) for f in (2.5,7.5,None)]
        print(d,round(scale(train),5), *(' '.join(map(str,r))+' |' for r in rows))
        scores.append(rows)
    if not scores:
        print('No queries')
        return
    a,b,c=[total(r) for r in zip(*scores)]
    print('totals',a,b,c)
    if len(scores)<5 or a[0]<50:
        print('Insufficient coverage')
        return
    for j in (0,1):
        delta=[r[2][1]-r[j][1] for r in scores]
        loo=[sum(delta)-x for x in delta]
        print('vs',(2.5,7.5)[j],'correct by date',delta,'omit range',min(loo),max(loo),
              'equal date gain pp',round(100*mean(x/r[0][0] for x,r in zip(delta,scores)),4))
        if j==0:print('primary passed',sum(delta)>=3 and min(loo)>0 and c[4]<=a[4] and c[2]<=a[2])
print('retained rows tracks pairs dates',sum(map(len,tracks.values())),len(tracks),len({k[:3] for k in tracks}),len(days))
evaluate(days)
if '--compare' in sys.argv:
    import runpy
    verify=runpy.run_path(str(Path(__file__).with_name('verify.py')))
    ref=verify['main'](keys,src)
    def convert(t):
        if t is None:return None
        d,p,w=t
        return (d,p[0].split('.')[1],p[1].split('.')[1],w)
    simpler={(dict(zip(verify['MODES'],(2.5,7.5,None)))[f],convert(k)):tuple(map(convert,v)) for (f,k),v in ref.items()}
    require(choices==simpler)
    print(len(ref)*2,'individual selections verified (includes holds)')
print('excluding all overlapping dates')
evaluate([d for d in days if d not in bad_days])
