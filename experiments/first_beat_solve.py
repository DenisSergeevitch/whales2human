"""Re-estimate fitted forecasts from feature.csv via stdlib weighted Cholesky."""
import math,csv,sys
from pathlib import Path
from statistics import median
from collections import defaultdict, Counter
from itertools import groupby
D=Path(sys.argv[1])
def read(name):
    with (D/name).open() as f:
        return list(csv.DictReader(f))
own='period elapsed due phase b4 b12 bclick prevchange has3'.split()
shared=own+'a4 a12 a_age aperiod a_rate_lag current_lag recent_order'.split()
arrival=shared+'real on_due on_phase on_age'.split()
def dot(x,y):
    return sum(a*b for a,b in zip(x,y))
def fit(rows,cols,probes=False):
    n=len(rows)
    counts=Counter(r['real'] for r in rows)
    w=[.5*n/counts[r['real']] if probes else 1 for r in rows]
    norms=[]
    for j in cols:
        data=[float(r[j]) for r in rows]
        m=dot(w,data)/n
        sd=math.sqrt(dot(w,[(v-m)**2 for v in data])/n)
        norms.append((j,m,sd if sd>=1e-8 else 1.))
    def x(r):
        return [1.]+[max(-4,min(4,(float(r[j])-m)/s)) for j,m,s in norms]
    vectors=list(zip(*map(x,rows)))
    p=len(vectors)
    weighted=[[a*b for a,b in zip(w,v)] for v in vectors]
    L=[]
    for i,wi in enumerate(weighted):
        a=[]
        for j in range(i):
            a.append((dot(wi,vectors[j])-dot(a,L[j]))/L[j][j])
        a.append(math.sqrt(dot(wi,vectors[i])+(10 if i else 0)-dot(a,a)))
        L.append(a)
    params=[]
    for y in ('wait','soon') if probes else ('wait','soon','before2'):
        rhs=[float(r[y]) for r in rows]
        u=[]
        for i in range(p):
            u.append((dot(weighted[i],rhs)-dot(L[i],u))/L[i][i])
        b=[0.]*p
        for i in reversed(range(p)):
            b[i]=(u[i]-sum(b[j]*L[j][i] for j in range(i+1,p)))/L[i][i]
        params.append(b)
    def predict(r):
        v=x(r)
        return [max(0,min(maximum,dot(b,v))) for maximum,b in zip((6,1,1),params)]
    return predict
features=read('features.csv')
scores=read('predictions.csv')
groups=defaultdict(list)
for r in scores:
    groups[r['direction'],r['mode'],r['day']].append(r)
cases={r['uid']:r for r in features if r['real']=='1'}
cache={}
count=Counter()
largest=0
for (direction,mode,date),test in groups.items():
    raw=[r for r in features if r['direction']==direction and r['dev']=='1' and r['day']!=date]
    train=[r for r in raw if r['real']=='1' and (mode!='pulse' or r['ipi']) and
           (mode!='spectrum' or r['band0'])]
    def model(cols,probes=False):
        rows=raw if probes else train
        key=(direction,mode if mode in ('pulse','spectrum') else 'all',
             date if test[0]['dev']=='1' else 'later',tuple(cols),probes)
        if key not in cache:
            cache[key]=fit(rows,cols,probes)
        return cache[key]
    fixed=[median(float(r['wait']) for r in train)]+[sum(float(r[f]) for r in train)/len(train) for f in ('soon','before2')]
    models={'fixed':lambda r: fixed,'clock':model(own),'history':model(shared)}
    if mode=='probe':
        models.update(offline=model(shared,True),arrival=model(arrival,True))
    if mode in ('pulse','spectrum'):
        models['sound']=model(shared+(['ipi'] if mode=='pulse' else ['band'+str(k) for k in range(8)]))
    for target in test:
        for name,run in models.items():
            for suf,value in zip(('','_soon','_before2'),run(cases[target['uid']])):
                diff=abs(value-float(target[name+suf]))
                largest=max(largest,diff)
                assert diff<1e-7,(direction,mode,date,target['uid'],name+suf,diff)
                count[name]+=1
print('Verified',len(scores),'rows,',sum(count.values()),'estimates, max discrepancy',largest,dict(count))
