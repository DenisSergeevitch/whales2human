"""T-1448. Does the gap before a return help predict train end order?"""
from bisect import bisect_right
from collections import Counter
from math import isfinite, log
from pathlib import Path
import runpy
from statistics import median
import sys

import numpy as np

NS = 10**9
MS = 10**6


def streams(path, api, times):
    depth = {k:{} for k in times}
    tags = {f'"sw17_{k}"'.encode(): k for k in times}
    with path.open('rb') as f:
        next(f)
        for r in f:
            _,raw,tag,z = r.split()
            if tag not in tags:
                continue
            k = tags[tag]
            t = round(float(raw)*NS)
            value = float(z) if z!=b'NA' else float('nan')
            if t in depth[k] and depth[k][t]!=value:
                value = float('nan')
            depth[k][t] = value
    return {k:([s+api['ORIGINS'][k]*NS for s in v],[depth[k][s] for s in v])
            for k,v in times.items()}


def candidates(times, control):
    run = 0
    for end in range(1,len(times)):
        gap = times[end]-times[end-1]
        if not NS//5<=gap<=3*NS//2:
            run = end
        if control:
            if end-run==13:
                yield run,end
        elif end-run==4 and run and times[run]-times[run-1]>3*NS//2:
            yield run-1,end


def examples(api, tracks, series, day, shift, control):
    lo,hi = [x*NS for x in api['SCHEDULE'][day][:2]]
    shift *= NS
    for a,b in ('ab','ba'):
        a,b = day+a,day+b
        A,B = [[m for m in tracks[k] if m.label=='RC'] for k in (a,b)]
        at,_ = series[a]
        bt,bz = series[b]
        astarts,bstarts = [[m.start*MS for m in v] for v in (A,B)]
        for p,q in candidates(at,control):
            t,u = at[q],at[q-4]
            if at[p]<lo or t+30*NS>hi:
                continue
            i = bisect_right(astarts,u+NS//10)-1
            j = bisect_right(bstarts,u-shift)-1
            if i<2 or j<1:
                continue
            endA,endB = A[i].end*MS,B[j].end*MS+shift
            if min(endA,endB)<=t:
                continue
            k = bisect_right(bt,t-shift)
            if k<5 or bt[k-5]<bstarts[j] or not all(map(isfinite,bz[k-5:k])):
                continue
            Bgap = (B[j].start-B[j-1].end)/1000
            Agap = (A[i-1].start-A[i-2].end)/1000
            assert min(Bgap,Agap)>=0
            y = 2 if min(endA,endB)>t+30*NS or endA==endB else int(endA<endB)
            x = [(t-lo)/(hi-lo),(t-shift-bstarts[j])/NS,bz[k-1],
                 (bz[k-1]-bz[k-5])*NS/(bt[k-1]-bt[k-5]),
                 median(np.diff(bt[k-5:k]))/NS,Bgap,(t-astarts[i])/NS,
                 median(np.diff(at[q-4:q+1]))/NS,Agap,(t-u)/NS,log((u-at[p])/NS)]
            yield (a,t), (x,y)


def forecast(train, test, width):
    x,y = zip(*train.values())
    x = np.asarray(x)[:,:width]
    y = np.eye(3)[list(y)]
    z = np.array([v[0] for v in test.values()])[:,:width]
    mu,sigma = x.mean(0),x.std(0)
    sigma[sigma==0] = 1
    X,Z = [(a-mu)/sigma for a in (x,z)]
    W = np.linalg.solve(X.T@X+10*np.eye(width),X.T@(y-y.mean(0)))
    pred = Z@W+y.mean(0)
    levels = (np.cumsum(np.sort(pred,axis=1)[:,::-1],axis=1)-1)/np.arange(1,4)
    prob = np.maximum(0,pred-levels.max(axis=1)[:,None])
    assert np.allclose(prob.sum(1),1)
    target = np.eye(3)[[v[1] for v in test.values()]]
    return ((prob-target)**2).sum(1)


def report(api, tracks, series):
    for control in (0,1):
        reference = {}
        for shift in (0,-1,1):
            samples = {day:dict(examples(api,tracks,series,day,shift,control))
                       for day in ('182','186')}
            if not shift:
                reference = samples
            for d,other in [('182','186'),('186','182')]:
                train,test = samples[other],samples[d]
                keys = reference[d].keys() & test.keys()
                changes = sum(test[k][1]!=reference[d][k][1] for k in keys)
                print('retained',control,shift,d,len(keys),changes)
                if not test or not train:
                    print('no support',control,shift,d,len(test),len(train))
                    continue
                losses = [forecast(train,test,n) for n in (6,10,11)]
                counts = Counter(y for _,y in test.values())
                print('score',control,shift,d,len(test),*(counts[c] for c in range(3)),
                      *[f'{v.mean():.8f}' for v in losses])
                for ((a,t),(_,y)),vals in zip(test.items(),zip(*losses)):
                    print('case',control,shift,a,t,y,*[f'{v:.8f}' for v in vals])


if __name__=='__main__':
    api,alarm = [runpy.run_path(str(Path(__file__).with_name(f'coda_{n}.py')))
                 for n in (1120,1223)]
    first,second = map(Path,sys.argv[1:])
    tracks = api['read'](first)
    times = alarm['detections'](second,tracks)
    if not alarm['check'](api,tracks,times):
        raise ValueError('Early clock check failed')
    report(api,tracks,streams(second,api,times))
