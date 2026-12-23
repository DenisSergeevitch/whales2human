"""Rebuild primary runs and cue links from CSV and check scores by least squares."""
import csv
import sys
from decimal import Decimal as D
from pathlib import Path
from collections import defaultdict, Counter
from statistics import fmean, linear_regression
from math import log, dist, sqrt
import numpy as np

root,out = map(Path,sys.argv[1:])
lines = [q.split() for q in out.read_text().splitlines()]
ref = {int(q[3]):q for q in lines if q[0]=='trial'}
runs = {int(q[3]):q for q in lines if q[0]=='run'}
sections = defaultdict(set)
with (root/'dialogues.csv').open(encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        if r['REC'].startswith('sw061b'):
            sections[D(r['TsTo'])].add(r['REC'][6:9])
block = defaultdict(list)
start,end,role,label,z,pace,ok = {},{},{},{},{},{},{}
with (root/'roles.csv').open(encoding='utf-8-sig') as f:
    for i,r in enumerate(csv.DictReader(f),2):
        rec = r['REC']
        if rec[2:6] not in '106a 114b 119b 061b 078a 085a 090a'.split() or rec in (
                'sw061b002_14375','sw085a001_1109','sw085a002_9376'):
            continue
        start[i] = D(r['TsTo']).quantize(D('.0000001'))
        if rec=='sw061b00':
            sec, = sections[start[i]]
            rec += sec
        block[rec].append(i)
        g = [D(r[f'ICI{j}']).quantize(D('.0000001')) for j in range(1,min(41,int(r['nClicks'])))]
        g = list(filter(bool,g))
        ok[i] = min(g)>=D('.01')
        end[i] = start[i]+sum(g)
        role[i] = int(r['Whale'])
        label[i] = r['guy_coda_type']
        pace[i] = log(sum(g)/len(g))
        z[i] = [log(x)-fmean(map(log,g)) for x in g]


def trend(p):
    return linear_regression(range(len(p)),p).slope


def change(i,j):
    return dist(z[i],z[j])/sqrt(len(z[i]))


def adjacent(i,j):
    return ok[i] and ok[j] and 0<start[j]-end[i]<=8


seen = set()
checked = set()
samples = []
for rec,ids in sorted(block.items()):
    day = rec[2:6]
    own = sorted((i for i in ids if role[i]==1),key=start.get)
    rest = [i for i in ids if role[i]!=1]
    for pos,i in enumerate(own):
        if not ok[i]:
            continue
        lo = pos
        while lo and adjacent(own[lo-1],own[lo]) and label[own[lo-1]]==label[i] and len(z[own[lo-1]])==len(z[i]):
            lo-=1
        seq = own[lo:pos+1]
        p = [pace[a] for a in seq]
        n = len(seq)
        j = own[pos+1] if pos+1<len(own) else None
        eligible = j and adjacent(i,j)
        if n>=3 and (not eligible or label[j]!=label[i] or len(z[j])!=len(z[i])):
            q = runs[seq[0]]
            checked.add(seq[0])
            assert int(q[4])==i
            np.testing.assert_allclose([float(v) for v in q[5:]],
                 [n,trend(p),p[-1]-p[0],int(all(a>b for a,b in zip(p,p[1:]))),
                  trend([log(start[b]-start[a]) for a,b in zip(seq,seq[1:])])],atol=1e-9)
        if not eligible:
            continue
        seen.add(i)
        q = ref[i]
        y = int(label[j]!=label[i])
        assert q[1:6]==[day,label[i],str(i),str(j),str(y)]
        x = [len(z[i])+1,p[-1],n,float(start[i]-end[seq[-2]]) if n>1 else 0,
             sum(0<=end[i]-start[a]<=8 for a in rest)]
        extra = []
        if n>=3:
            step = change(i,seq[-2])
            extra = [trend(p),p[-1]-p[0],change(i,seq[0]),step,step-change(seq[-2],seq[-3])]
        mid = q.index('cue')
        np.testing.assert_allclose(list(map(float,q[6:mid])),x+extra,atol=1e-9)
        candidates = sorted([a for a in rest if 0<=end[i]-end[a]<=8],key=lambda a:(end[a],a))
        cue = None
        if candidates:
            b = candidates[-1]
            earlier = sorted([a for a in rest if role[a]==role[b] and start[a]<start[b]],key=lambda a:(start[a],a))
            if earlier and adjacent(earlier[-1],b):
                a = earlier[-1]
                cue = (float(end[i]-end[b]),float(start[b]-end[a]),label[a],
                       int(label[a]!=label[b]),abs(pace[a]-pace[b]),a,b)
                t = q[mid+1:]
                assert t[2]==label[a] and list(map(int,t[-2:]))==[a,b]
                np.testing.assert_allclose(list(map(float,t[:2]+t[3:5])),cue[:2]+cue[3:5],atol=1e-9)
        assert bool(cue)==bool(q[mid+1:])
        if n>=3:
            samples.append((day,label[i],i,seq[-2],x,extra,cue,y))
assert seen==ref.keys() and checked==runs.keys()
print('verified',len(seen),len(checked),len(samples),sum(r[-1] for r in samples))
print('wearer',sum(v==1 for v in role.values()),sum(v==1 and not ok[i] for i,v in role.items()))
print('run types',Counter(q[2] for q in runs.values()),Counter(q[2] for q in runs.values() if float(q[6])<0))


def score(name,rows,other=False,scale=True):
    if not rows:
        return
    d,k,i,prev,x,ex,c,y = zip(*rows)
    d,k,y = map(np.array,(d,k,y))
    x = np.column_stack([x,k[:,None]==np.unique(k)])
    if other:
        labels = np.array([a[2] for a in c])
        x = np.column_stack([x,labels[:,None]==np.unique(labels),[a[:2] for a in c]])
        variants = [x,np.column_stack([x,[a[3:5] for a in c]])]
    else:
        variants = [x,np.column_stack([x,np.array(ex)[:,:3]]),np.column_stack([x,np.array(ex)[:,3:]])]
    losses = []
    for day in sorted(set(d)):
        m = d!=day
        if not any(m):
            return
        forecast = [np.full(sum(~m),y[m].mean())]
        for v in variants:
            sd = v[m].std(0)
            if not scale:
                sd[((v[m]==0)|(v[m]==1)).all(axis=0)] = 1
            a = np.column_stack([np.ones(len(d)),(v-v[m].mean(0))/np.where(sd>1e-9,sd,1)])
            reg = np.eye(a.shape[1])[1:]*sqrt(10)
            w = np.linalg.lstsq(np.vstack([a[m],reg]),np.r_[y[m],np.zeros(len(reg))],rcond=None)[0]
            forecast.append(np.clip(a[~m]@w,0,1))
        losses.append((np.array(forecast)-y[~m])**2)
    dayloss = np.array([a.mean(1) for a in losses])
    if name=='all':
        for col,key in enumerate(['other'] if other else ['drift','noise']):
            stored = [[float(v) for v in q[-2:]] for q in lines if q[:2]==['day',key]]
            np.testing.assert_allclose(dayloss[:,[1,col+2]],stored,atol=1e-9)
    print(name,other,len(rows),sum(y),len(losses),dayloss.mean(0),'pool',np.hstack(losses).mean(1))


matched = [r for r in samples if r[-2]]
for other,panel in [(False,samples),(True,matched)]:
    score('all',panel,other)
    score('third',[r for r in panel if r[4][2]==3],other)
    score('split',[r for r in panel if r[1]=='1+1+3'],other)
    score('binary',panel,other,False)
print('cue positions',Counter(('during' if end[r[-2][-1]]>=start[r[2]] else
       'gap' if end[r[-2][-1]]>end[r[3]] else 'earlier',r[-1]) for r in matched))
score('prior',[r for r in matched if end[r[-2][-1]]<start[r[2]]],True)
score('new',[r for r in matched if end[r[-2][-1]]>end[r[3]]],True)
score('unique',list({r[-2][-1]:r for r in reversed(matched)}.values()),True)


def simple(name,rows,flag):
    d = np.array([r[0] for r in rows])
    y = np.array([r[-1] for r in rows])
    f = np.array([bool(flag(r)) for r in rows])
    cells = defaultdict(lambda:[[],[]])
    for r,u in zip(rows,f):
        cells[r[:2]][int(u)].append(r[-1])
    contrasts = defaultdict(list)
    for (day,k),(a,b) in cells.items():
        if a and b:
            contrasts[day].append(fmean(b)-fmean(a))
    errs = []
    for day in sorted(set(d)):
        m = d!=day
        mu = y[m].mean()
        q = [(sum(y[m & (f==v)])+10*mu)/(sum(m & (f==v))+10) for v in f[~m]]
        errs.append([np.mean((mu-y[~m])**2),np.mean((q-y[~m])**2)])
    print(name,[(int(y[m].sum()),int(sum(m))) for m in (f,~f)],
          np.mean(errs,axis=0),[round(fmean(v),4) for v in contrasts.values()])


simple('faster',samples,lambda r:r[5][0]<0)
simple('unstable',samples,lambda r:r[5][-1]>0)
simple('partner',matched,lambda r:r[-2][3])
simple('fresh',[r for r in matched if end[r[-2][-1]]>end[r[3]]],lambda r:r[-2][3])
for lo,hi in [(3,3),(4,5),(6,1000)]:
    group = [r[-1] for r in samples if lo<=r[4][2]<=hi]
    print('position',lo,sum(group),len(group))
simple('third-vs-later',[r for r in samples if r[4][2]==3 or r[4][2]>=6],lambda r:r[4][2]==3)
for lo,hi in [(3,3),(4,5),(6,1000)]:
    for k in ('all','1+1+3'):
        denom = sum(max(0,min(int(q[5]),hi)-lo+1) for q in runs.values() if k=='all' or q[2]==k)
        group = [r[-1] for r in samples if lo<=r[4][2]<=hi and (k=='all' or r[1]==k)]
        print('coverage',lo,k,sum(group),len(group),denom)
