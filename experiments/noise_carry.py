"""Selection and previous-class controls for #591 by @kolascoco."""
from collections import Counter, defaultdict
import csv
from datetime import time
from hashlib import sha256
from math import isfinite, log, log1p
from pathlib import Path
import sys
import numpy as np
from openpyxl import load_workbook
from scipy.optimize import root
from scipy.special import expit

S01 = '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'
S82 = 'eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29'

def check(path, expected):
    if sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError('Unexpected bytes for '+path.name)

def tick(x):
    return int(round(float(x)*10000))

def day_s(x):
    if isinstance(x,time):
        return x.hour*3600+x.minute*60+x.second+round(x.microsecond/1e6)
    if isinstance(x,(float,int)) and 0<=x<1:
        return round(x*86400)

def valid(x):
    return x is not None and str(x) not in ('','-','-1','NA','N/A','UNKNOWN','UNID','9999') and '*' not in str(x)

def disputed(openings, gaps, aligned):
    """Remove both credits after the original selection, before reconstructing histories."""
    from itertools import combinations
    from decimal import Decimal
    # Approximate A-minus-B offsets for these three paired dates from T-244.
    offsets = {'2014-04-29':1870.161, '2015-03-31':1449.715, '2015-04-01':2000.202}
    groups = defaultdict(list)
    for (date, name, tag, bout), group in openings.items():
        for t, j, _, _, _ in group:
            groups[date,gaps[j][0]].append((tag,t,j))
    links = []
    removed = defaultdict(set)
    for (date,_), rows in groups.items():
        for (a,t,i),(b,u,j) in combinations(sorted(rows),2):
            if a == b:
                continue
            assert len(gaps[i][1]) == len(gaps[j][1]) == gaps[i][0]-1
            if any(abs(x-y) >= Decimal('.002') for x,y in zip(gaps[i][1],gaps[j][1])):
                continue
            if aligned and abs(t-u-offsets[date]) > 1.5:
                continue
            links.append((i,j))
            removed[date].update((i,j))
    print('2 ms links', len(links), 'excluded openings', {d:len(v) for d,v in sorted(removed.items())})
    return set().union(*removed.values())


def build(wbpath,csvpath,mode):
    from decimal import Decimal
    gaps={}
    check(wbpath,S82)
    check(csvpath,S01)
    references=defaultdict(list)
    with csvpath.open(encoding='utf-8-sig',newline='') as f:
        for r in csv.DictReader(f):
            if r['Whale']=='1' and r['REC'][:6]=='sw061b':
                references[tick(r['TsTo'])].append(r)
    starts=Counter()
    tags=defaultdict(set)
    focal=[]
    wb=load_workbook(wbpath,data_only=True,read_only=True)
    sheet=wb['allcodas'].values
    fields=next(sheet)
    for j,cells in enumerate(sheet,2):
        r=dict(zip(fields,cells))
        if not (r['Tag'] and r['Date'] and r['codaNUM2018'] is not None):
            continue
        d=r['Date'].date().isoformat()
        tag=r['Tag']
        t=r['TsTo']
        if isinstance(t,(int,float)) and isfinite(t):
            starts[d,tag,tick(t)]+=1
        v=tuple(r['ICI'+str(i)] for i in range(1,min(5,int(r['nClicks']))))
        if v and all(isinstance(x,(int,float)) and isfinite(x) and x>0 for x in v):
            tags[d,tuple(map(tick,v))].add(tag)
        if str(r['Whale'])=='1':
            focal.append((j,d,tag,t,v,r))
            if len(v)==4:
                n = int(r['nClicks'])
                gaps[j]=n,tuple(Decimal(str(r['ICI'+str(k)])) for k in range(1,min(n,41)))
    wb.close()
    exclusions=Counter()
    history=defaultdict(list)
    trials=defaultdict(list)
    for j,d,tag,t,v,r in focal:
        rec=r['REC']
        if rec=='sw061b00' and r['Focal']==1:
            link,=references[tick(t)]
            assert tuple(map(tick,v))==tuple(tick(link['ICI'+str(i)]) for i in range(1,len(v)+1))
            rec=link['REC']
        if r['Focal']!=1:
            exclusions['not-focal']+=1
            continue
        if r['URN'] not in (0,1):
            exclusions['label']+=1
            continue
        if not all(map(valid,(r['Name'],r['IDN'],r['Bout'],rec))):
            exclusions['identity']+=1
            continue
        if starts[d,tag,tick(t)]!=1:
            exclusions['onset']+=1
            continue
        if len(tags[d,tuple(map(tick,v))])>1:
            exclusions['pattern']+=1
            continue
        start=day_s(r['TagOnTime'])
        if not rec.startswith(tag) or start is None:
            exclusions['clock/tag']+=1
            continue
        stamp=(start+int(t))%86400
        clock=time(stamp//3600,stamp//60%60,stamp%60).isoformat()
        if clock!=r['Tag on + TsTo']:
            exclusions['clock/tag']+=1
            continue
        stream=(d,tag,r['Name'],rec)
        history[stream].append(t)
        if len(v)!=4 or min(v)<=0:
            exclusions['short']+=1
            continue
        key=(d,r['Name'],tag,str(r['Bout']))
        trials[key].append((t,j,stream,v,r['URN']))
    for times in history.values():
        times.sort()
    print('Whale=1',len(focal),'exclusions',dict(sorted(exclusions.items())))
    print('history and 4-gap candidates',sum(map(len,history.values())),sum(map(len,trials.values())))
    assert len(focal)==1430 and len(focal)-exclusions['not-focal']==1429
    assert sum(map(len,history.values()))==1251 and sum(map(len,trials.values()))==1198
    if mode!='original':
        rejected = disputed(trials,gaps,mode=='aligned')
        clean = defaultdict(list)
        for key, group in trials.items():
            for row in group:
                t, j, stream, _, _ = row
                if j in rejected:
                    history[stream].remove(t)
                else:
                    clean[key].append(row)
        trials = clean
        print('revised history and openings',sum(map(len,history.values())),sum(map(len,trials.values())))
    return history,trials

def predict(x,y,xt,yt):
    # Solve the unpenalized intercept score and ridge slope equations with
    # finite-difference hybrid root finding, independent of original Newton steps.
    keep=x.max(0)>x.min(0)
    m=x[:,keep].mean(0)
    s=x[:,keep].std(0)
    tr=np.column_stack([np.ones(len(x)),(x[:,keep]-m)/s])
    te=np.column_stack([np.ones(len(xt)),(xt[:,keep]-m)/s])
    def equations(beta):
        v=tr.T@(expit(tr@beta)-y)/len(y)
        v[1:]+=0.10*beta[1:]
        return v
    fitted=root(equations,np.zeros(tr.shape[1]),method='hybr',options={'xtol':1e-11})
    if np.max(np.abs(equations(fitted.x)))>1e-10:
        raise ValueError('Scores failed to converge')
    return -np.log2(expit((2*yt-1)*(te@fitted.x)))

def features(history, openings):
    def shape(g):
        return [sum(g[:i])/sum(g) for i in (1,2,3)]
    for key,group in sorted(openings.items()):
        group=sorted(group)
        mixed=len({r[-1] for r in group})==2
        for i,(t,_,stream,g,y) in enumerate(group):
            prev=group[:i]
            if any(start+sum(v)>=t for start,_,_,v,_ in prev):
                raise ValueError("Overlapping openings")
            same=[r[-1] for r in prev if r[2]==stream]
            labels={r[-1] for r in prev}
            if (len(set(same))==2)!=(len(labels)==2):
                raise ValueError("Mixed label availability changed across recordings")
            state=("single" if not mixed else "past" if len(labels)==2 else
                   "current" if len(labels|{y})==2 else "future")
            last=same[-1] if same else -1
            back=[t-z for z in history[stream] if t-60<=z<t]
            base=[log(sum(g)),log1p(len(back)),log1p(min(back,default=60))]
            yield key,state,last,y,base+shape(g),base+shape(group[i-1][3])


def fixed(x,y,xt,yt,offset,test_offset):
    keep=x.max(0)>x.min(0)
    m=x[:,keep].mean(0)
    s=x[:,keep].std(0)
    tr=(x[:,keep]-m)/s
    te=(xt[:,keep]-m)/s
    def gradient(b):
        return tr.T@(expit(offset+tr@b)-y)/len(y)+.1*b
    b=root(gradient,np.zeros(tr.shape[1]),options={'xtol':1e-11}).x
    if np.max(abs(gradient(b)))>1e-10:
        raise ValueError("Offset fit")
    return -np.log2(expit((2*yt-1)*(test_offset+te@b)))


def run(rows,mode):
    keys,state,last,y,x,rot=zip(*rows)
    day=np.asarray([k[0] for k in keys])
    names=np.asarray([k[1] for k in keys])
    state,last,y,x,rot=map(np.asarray,(state,last,y,x,rot))
    old=state!='single'
    past=state=='past'
    paired=last>=0
    change=paired & (last!=y)
    print('mixed, positive, past, pairs',sum(old),sum(y[old]),sum(past),sum(paired))
    expected = {"original":1049, "aligned":997, "all":994}[mode]
    if (sum(old),sum(y[old]),sum(past),sum(paired))!=(196,82,103,expected):
        raise ValueError("Cohort mismatch")

    def weights(mask):
        count=Counter(k for k,b in zip(keys,mask) if b)
        bouts=Counter(k[:2] for k in count)
        whales=Counter(k[0] for k in bouts)
        return np.array([1/(count[k]*bouts[k[:2]]*whales[k[0]]*len(whales))
                         if b else 0. for k,b in zip(keys,mask)])

    def fit(mask,by_name=False,with_history=False):
        scores=np.zeros((len(day),7 if with_history else 3))
        folds=names if by_name else day
        for d in sorted(set(folds[mask])):
            test=mask & (folds==d)
            train=mask & ~np.isin(day,day[folds==d])
            if not with_history:
                for j,z in enumerate((x[:,:3],x,rot)):
                    scores[test,j]=predict(z[train],y[train],z[test],y[test])
                continue
            counts=np.ones((2,2))
            np.add.at(counts,(last[train],y[train]),1)
            offset=np.log(counts[:,1]/counts[:,0])[last]
            scores[test,0]=-np.log2(expit((2*y[test]-1)*offset[test]))
            for j,z in enumerate((x[:,:3],x,rot),1):
                a=np.column_stack((z,last))
                scores[test,j]=predict(a[train],y[train],a[test],y[test])
                scores[test,j+3]=fixed(z[train],y[train],z[test],y[test],
                                       offset[train],offset[test])
        return scores

    def show(label,mask,scores):
        m=weights(mask)@scores
        print(label,sum(mask),sum(change&mask),len(set(day[mask])),
              *("%.9f"%s for s in m))
        return m

    print("n, changes if predecessor available, dates, base, full, shifted")
    replay=fit(old)
    baseline=show("mixed",old,replay)
    if np.max(abs(baseline[:2]-[1.194580809,1.221454482]))>1e-6:
        raise ValueError("Replay differs")
    for d in sorted(set(day[old])):
        show(d,old&(day==d),replay)
    for group in ("past","current","future"):
        part=state==group
        mass=weights(old)*part
        print(group,sum(part),"weight and gain contribution",
              "%.9f"%mass.sum(),"%.9f"%(mass@(replay[:,0]-replay[:,1])))
    show("past, mixed training",past,replay)
    show("past, all training",past,fit(last>=-1))
    print("pairs, bouts, names, dates",sum(paired),len({k for k,b in zip(keys,paired) if b}),
          len(set(names[paired])),len(set(day[paired])))
    print("00 01 10 11", *np.bincount(2*last[paired]+y[paired],minlength=4))
    print("n, changes, dates, table, ridge base/full/shift, offset base/full/shift")
    for by_name in (False,True):
        print("omit every date of name",by_name)
        s=fit(paired,by_name,True)
        for group,mask in (("all",paired),("changes",change),("same",paired&~change),
                           ("past",past),("first change",change & ~past)):
            show(group,mask,s)
        if by_name:
            continue
        for d in sorted(set(day[paired])):
            show(d,paired & (day==d),s)
            keep=paired & (day!=d)
            show("omit "+d,keep,fit(keep,False,True))


if __name__=="__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('workbook',type=Path)
    parser.add_argument('dialogues',type=Path)
    parser.add_argument('--screen',choices=['all','aligned','original'],default='all')
    args=parser.parse_args()
    print('screen',args.screen)
    run(list(features(*build(args.workbook,args.dialogues,args.screen))),args.screen)
