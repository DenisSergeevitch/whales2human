"""Compare two five-click labels on original development recordings."""
import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path
from runpy import run_path
from statistics import fmean, median

root = Path(sys.argv[1])
exp = Path(__file__).resolve().parents[1]
cat = run_path(str(exp/'caller-by-type/run.py'))
tag = run_path(str(exp/'onset-order/score.py'))
S = tag['MS']*1000
labels = ('5R1','5R2')
_,old,_ = cat['read'](root/'DominicaCodas.csv')
for field in ('id','day'):
    keys = [Counter(c.name if field=='id' else (c.name,c.day) for c in old[k,5]) for k in labels]
    print('historical',field,[sum(v.values()) for v in keys],list(map(len,keys)),
          len(set(keys[0])|set(keys[1])),sorted((w,keys[0][w],keys[1][w]) for w in keys[0].keys() & keys[1].keys()))
data = tag['read'](root/'roles.csv',tag['DEV'],collapse_zeros=True,retagged=True)
with (root/'roles.csv').open(encoding='utf-8-sig') as f:
    meta = dict(enumerate(csv.DictReader(f),2))
for rec in ('sw061b002_14375','sw085a001_1109','sw085a002_9376'):
    del data[rec]
if '--sections' in sys.argv:
    audit = run_path(str(exp/'half-second/sections.py'))
    original = audit['rows'](root/'dialogues.csv','1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2')
    keys = audit['crosswalk'](meta,original)
    for i,event in data.pop('sw061b00').items():
        data.setdefault('sw061b00_'+keys[i],{})[i] = event
    print('sections',Counter(keys.values()))
elif '--split' in sys.argv:
    raw = data.pop('sw061b00')
    section = 0
    last = None
    for i,(a,x) in sorted(raw.items(),key=lambda v:v[1][1][0]):
        if last is None or x[0]-last>600*S:
            section += 1
        data.setdefault('sw061b00_'+str(section),{})[i] = (a,x)
        last = x[0]
    print('sections',[len(data['sw061b00_'+str(n)]) for n in range(1,section+1)])
rows = defaultdict(list)
inventory = Counter()
spans = defaultdict(list)


def add(task,arm,y,cell,i,j=0):
    rows[task].append((rec[2:6],cell,int(arm),int(y)))
    print('row',task,rec,cell,int(arm),int(y),i,j)


for rec,block in sorted(data.items()):
    events = sorted((x[0],x[-1],a==1,i,meta[i]['guy_coda_type'] if len(x)==5 else '-') for i,(a,x) in block.items())
    for s,e,w,i,k in events:
        if k not in labels:
            continue
        inventory[rec[2:6],meta[i]['Name'],w,k]+=1
        spans[w,k].append((e-s)/S)
        target = [(u,v,j) for u,v,b,j,t in events if b!=w]
        if any(u<=e<=v for u,v,j in target):
            continue
        active = int(any(0<s-u<=5*S for u,v,j in target))
        for h in [1,2,3]:
            if '--cap' in sys.argv and not any(e+h*S<r[0]<=e+(h+10)*S for r in events):
                continue
            if events[-1][0]>e+h*S:
                first = min(((u,j) for u,v,j in target if e<u<=e+h*S),default=(0,0))
                add(('out' if w else 'in')+str(h),k=='5R2',bool(first[1]),active,i,first[1])
    for h in [3,5,8]:
        runs = []
        for event in events:
            if not runs or event[0]-runs[-1][-1][0]>h*S:
                runs.append([])
            runs[-1].append(event)
        for pos,run in enumerate(runs):
            if len({r[2] for r in run})<2 or run[0][0]==run[-1][0]:
                continue
            for last in (0,1):
                s,e,w,i,k = run[-last]
                if w and k in labels and sum(t[0]==s for t in run)==1:
                    add('edge'+str(h),k=='5R2',last,int(0<pos<len(runs)-1),i)
    wear = [r for r in events if r[2]]
    for (_,end,_,i,k),(start,_,_,j,t) in zip(wear,wear[1:]):
        if k not in labels or start<=end:
            continue
        between = [r[3] for r in events if not r[2] and end<r[0]<start]
        for h in [5,8,12]:
            if start-end<=h*S:
                add('any'+str(h),bool(between),t in labels and k!=t,k,i,j)
                if t in labels:
                    add('pair'+str(h),bool(between),k!=t,k,i,j)
                    if h==8 and k!=t:
                        print('switch',rec,i,j,k,t,meta[i]['decision_tree_coda_type'],
                              meta[j]['decision_tree_coda_type'],(start-end)/S,between)
print('inventory',sorted(inventory.items()))
for key,v in sorted(spans.items()):
    print('duration',key,len(v),min(v),median(v),max(v))


def show(task,v):
    groups = defaultdict(lambda:[[],[]])
    def counts(z):
        return [(sum(y for a,y in z if a==u),sum(a==u for a,y in z)) for u in [0,1]]
    for d,c,a,y in v:
        groups[d,c][a].append(y)
    byday = defaultdict(list)
    for (d,c),(u,w) in sorted(groups.items()):
        if u and w:
            byday[d].append(fmean(w)-fmean(u))
            if task in ('edge5','in2','out2','pair8'):
                print('cell',task,d,c,sum(u),len(u),sum(w),len(w))
    days = [fmean(z) for z in byday.values()]
    print('summary',task,counts([(a,y) for d,c,a,y in v]),len(days),[round(r,4) for r in days],
          round(fmean(days),4) if days else '-')


for task,v in sorted(rows.items()):
    if task.startswith('edge'):
        show(task+'inside',[r for r in v if r[1]])
    if task.startswith(('out','in','edge')):
        show(task+'day',[(d,0,a,y) for d,c,a,y in v])
    if not task.startswith('edge'):
        show(task,v)
