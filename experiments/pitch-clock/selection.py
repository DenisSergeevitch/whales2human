"""Separate a retrospective screening rule from earlier-only versions."""
import csv
import sys
import runpy
from pathlib import Path
from decimal import Decimal as D
from collections import defaultdict, Counter
from bisect import bisect_left, bisect_right
import numpy as np

s=runpy.run_path(str(Path(__file__).with_name('score.py')))
fit,cols,weights,gains,fmt=[s[k] for k in ('fit','COLUMNS','weights','gains','fmt')]


def masks(root):
    lookup={}
    onsets=defaultdict(list)
    with (root/'s.csv').open() as f:
        for i,r in enumerate(csv.DictReader(f),2):
            t=D(r['TsTo'])
            onsets[r['Tag']].append(t)
            lookup[i]=(t,r)
    for ts in onsets.values():
        ts.sort()
    def query(i):
        t,r=lookup[i]
        ts=onsets[r['Tag']]
        d=D(r['ICI1'])+D(r['ICI2'])
        def alone(a,b):
            return bisect_right(ts,b)-bisect_left(ts,a)==1
        past=alone(t-1,t)
        future=alone(t,t+1)
        both=past and future
        return {'all':True,'prior':past,'future':future,
                'by3':alone(t-1,t+min(1,d)), 'both':both,
                'near':not both,'short':both and d<1,'long':both and d>=1,
                'ties':not alone(t,t)}
    return query


def calc(data,keep,trainall,omit=None):
    g,d,n,y,x=data
    valid=g!=omit
    retained=valid&keep
    rows=valid if trainall else retained
    if len(set(g[retained]))<2:
        return None
    delta=np.full((len(g),4),np.nan)
    for hold in sorted(set(g[retained])):
        tr=rows&(g!=hold)
        te=retained&(g==hold)
        for j,cc in enumerate(cols[:4]):
            b,a=fit(g[tr],d[tr],x[tr][:,cc],y[tr])
            delta[te,j]=y[te]-x[te][:,cc]@b-a
    r=delta[retained]
    w=weights(g[retained],d[retained])
    return w@(r*r),w@np.abs(r),g[retained],d[retained],n[retained],r


def save(x):
    return np.array([100*(1-x[2]/x[0]),100*(1-x[2]/x[1]),100*(1-x[3]/x[2])])


def leverage(g,d,n,delta):
    # Fixed out-of-group predictions. Reweight the affected group/date.
    contrast=delta[:,2]**2-delta[:,0]**2
    current=weights(g,d)@contrast
    affected=[]
    for day in sorted(set(d)):
        idx=np.flatnonzero(d==day)
        if len(idx)==1:
            use=d!=day
            affected.append((weights(g[use],d[use])@contrast[use]-current,n[idx[0]]))
        else:
            mu=contrast[idx].mean()
            count=len(set(d[g==g[idx[0]]]))*len(set(g))
            for i in idx:
                affected.append(((mu-contrast[i])/(len(idx)-1)/count,n[i]))
    print(' delta F-H',f'{current:+.6f}','change bounds and rows',
          *(f'{v:+.6f}@{i}' for v,i in (min(affected),max(affected))))


def run(seq,clock,query):
    g,d,n,y,x,_=map(np.array,zip(*seq))
    data=g,d,n,y,x
    flags={k:np.array([query(i)[k] for i in n]) for k in query(n[0])}
    print('clock',clock,'ties',sum(flags['ties']))
    print('count moves: day, removed after prior, removed after third, require future read')
    for day in sorted(set(d)):
        print(day,*[sum((d==day)&bits) for bits in
                   (flags['prior']&~flags['by3'],flags['by3']&~flags['both'],flags['short'])])
    assert np.all(flags['by3']<=flags['prior']) and np.all(flags['both']<=flags['by3'])
    for name in (['all','prior','future','by3','both','near','short','long']
                 if clock=='main' else ['by3','both']):
        keep=flags[name]
        print(name,sum(keep),'supports',sorted(Counter(g[keep].tolist()).items()))
        for trainall in ([False] if name=='all' else [False,True]):
            stats=calc(data,keep,trainall)
            if stats is None:
                print('unsupported')
                continue
            mse,mae,*args=stats
            print(' fit',('all' if trainall else 'subset'),fmt(mse),'saved',fmt(save(mse)))
            if name in ('all','by3','both'):
                print(' MAE savings',fmt(save(mae)))
                leverage(*args)
            if name in ('by3','both'):
                omits=[calc(data,keep,trainall,k) for k in sorted(set(g))]
                changes=np.array([save(item[0]) for item in omits if item is not None])
                print(' omit',len(changes),'min',fmt(changes.min(0)),'max',fmt(changes.max(0)))


if __name__=='__main__':
    root=Path(sys.argv[1])
    panels=s['sample'](root,['main','early','late'])
    get=masks(root)
    for label,seq in panels.items():
        run(seq,label,get)
