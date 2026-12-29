"""Conditional opening-pace forecast. Only aggregate outputs are written."""
import csv
import sys
from pathlib import Path
from collections import Counter, defaultdict
from bisect import bisect_right
from dataclasses import dataclass
from math import log1p
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from score import Index,read,files,book,table,group

S=10**6
NAMES=('S19A','S01','S82R')


def write(out,name,head,rows):
    with (out/(name+'.csv')).open('w',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(head.split())
        for row in rows:
            assert len(row)==len(head.split())
            writer.writerow([f'{v:.9f}' if isinstance(v,float) else v for v in row])


def pace(x):
    return (x.a+x.b)/2000


def sign(x):
    return (x.a>x.b)-(x.a<x.b)


def cue(x):
    return x.role==0 and 25000<=min(x.a,x.b) and max(x.a,x.b)<=500000


@dataclass
class Case:
    a:object
    block:str
    history:str
    prior:object
    x:tuple
    shifts:tuple
    target:object=None
    status:str=''
    y:float=None


def history(a,bs,ts,other):
    i=bisect_right(ts,a.third)
    if i==0 or ts[i-1]<a.t-60*S:
        return 'no_recent',None,()
    p=bs[i-1]
    if i>=2 and ts[i-2]==p.t:
        return 'prior_tie',None,()
    if p.t>=a.t:
        return 'already_started',None,()
    if not p.opening(2001) or p.third>a.t:
        return 'incomplete',None,()
    def recent(events):
        return bisect_right(events,a.third)-bisect_right(events,a.third-10*S)
    return 'ready',p,(pace(p),sign(p),log1p((a.t-p.t)/S),pace(a),recent(ts),recent(other)-1)


def collect(index):
    issues={}
    for tag,rows in index.by.items():
        bs=[v for v in rows if v.role==1]
        ts=[v.t for v in bs]
        other=[v.t for v in rows if v.role==0]
        aa=sorted(filter(cue,rows),key=lambda v:(v.third,v.i))
        signs=list(map(sign,aa))
        for k,a in enumerate(aa):
            status,p,x=history(a,bs,ts,other)
            i=bisect_right(ts,a.third)
            assert (status,p,x)==history(a,bs[:i],ts[:i],other[:bisect_right(other,a.third)])
            shifts=tuple(signs[(k+j)%len(aa)] for j in range(-1,101))
            c=Case(a,group(a.day),status,p,x,shifts)
            issues[a]=c
            if i>=len(ts) or ts[i]>a.third+S:
                c.status='no_mark'
            elif i+1<len(ts) and ts[i+1]==ts[i]:
                c.status='tie'
            else:
                c.target=bs[i]
                if not c.target.opening(2001):
                    c.status='bad_opening'
                elif not x:
                    c.status='no_history'
                else:
                    c.status='scored'
                    c.y=pace(c.target)-pace(p)
    return issues


def agreement(indices,panels):
    maps=[indices[0].links(other,2000,0) for other in indices[1:]]
    shared={}
    for a,c in panels[0].items():
        if c.y is None:
            continue
        selected=[]
        for links,panel in zip(maps,panels[1:]):
            d=panel.get(links.get(a))
            if d is None or d.y is None or sign(a)!=sign(d.a):
                break
            if not all(links.get(u)==v and u.similar(v) for u,v in
                       [(c.a,d.a),(c.prior,d.prior),(c.target,d.target)]):
                break
            selected.append(d.y)
        if len(selected)==2:
            shared[a]=(c.y,*selected)
    return shared


def flow(issues):
    counts=Counter()
    for c in issues:
        counts['issued']+=1
        counts[c.history]+=1
        counts[c.status]+=1
        if c.target:
            counts['returns']+=1
        if c.y is not None:
            counts['small']+=int(abs(c.y)<=2)
    assert counts['issued']==counts['returns']+counts['no_mark']+counts['tie']
    assert counts['returns']==counts['bad_opening']+counts['no_history']+counts['scored']
    counts['distinct']=len({c.target for c in issues if c.y is not None})
    return counts


def fit(train,test,shift):
    def matrix(rows):
        return np.array([c.x+(() if shift is None else (c.shifts[1+shift],)) for c in rows],float)
    freq=Counter(c.block for c in train)
    assert len(freq)>=2 and not any(c.block in freq for c in test)
    weight=np.array([1/freq[c.block] for c in train])
    y=np.array([c.y for c in train])
    x=matrix(train)
    center=np.average(x,axis=0,weights=weight)
    sd=np.sqrt(np.average((x-center)**2,axis=0,weights=weight))
    valid=np.ptp(x,axis=0)>0
    sd[~valid]=1
    z=((x-center)/sd)*valid
    mu=np.average(y,weights=weight)
    beta=np.linalg.solve((z.T*weight)@z+np.eye(x.shape[1]),(z.T*weight)@(y-mu))
    assert np.max(np.abs((z.T*weight)@(y-mu-z@beta)-beta))<1e-7
    pred=mu+((matrix(test)-center)/sd*valid)@beta
    return pred,float(beta[-1])


def forecast(issued,shift=0,remove=None,past=False):
    ready=[c for c in issued if c.x and c.block!=remove]
    pred={}
    slopes={}
    for block in sorted({c.block for c in ready}):
        train=[c for c in ready if c.block!=block and c.y is not None
               and (not past or c.block<block)]
        if len({c.block for c in train})<2:
            continue
        test=[c for c in ready if c.block==block]
        base,_=fit(train,test,None)
        extra,beta=fit(train,test,shift)
        slopes[block]=(len(train),len(test),beta)
        for c,b,z in zip(test,base,extra):
            pred[c.a]=(0.,pace(c.a)-pace(c.prior),float(b),float(z))
    return pred,slopes


def errors(cases,pred,alt=None):
    blocks=defaultdict(list)
    for c in cases:
        if c.a in pred and c.y is not None:
            y=c.y if alt is None else alt[c.a]
            blocks[c.block].append(np.abs(np.array(pred[c.a])-y))
    if not blocks:
        return [0,0]+['']*5
    means=np.array([np.mean(blocks[k],axis=0) for k in sorted(blocks)])
    u,v,b,z=map(float,means.mean(0))
    return [len(blocks),sum(map(len,blocks.values())),u,v,b,z,b-z]


def run(root,out):
    out.mkdir(exist_ok=True,parents=True)
    f,g,h=files(root)
    indices=[Index(read(table(f))),Index(read(table(g),True)),Index(read(book(h)))]
    panels=[collect(index) for index in indices]
    common=agreement(indices,panels)
    counts,folds,scores,removals,shifts=[],[],[],[],[]
    flow_head='issued no_recent prior_tie already_started incomplete ready no_mark tie returns bad_opening no_history scored distinct small'
    metrics='blocks cases repeat_mae copy_mae baseline_mae sign_mae gain_ms'
    for name,panel in zip(NAMES,panels):
        rows=list(panel.values())
        for val in (None,1,-1,0):
            f=flow([c for c in rows if val is None or sign(c.a)==val])
            counts.append([name,'all' if val is None else val,*[f[k] for k in flow_head.split()]])
            if name=='S19A' and val is None:
                assert f['issued']==2283 and f['returns']+f['tie']==149
        pred,coef=forecast(rows)
        full=[c for c in rows if c.y is not None]
        assert all(c.a in pred for c in full)
        scores.append([name,'all',*errors(full,pred)])
        for k in sorted({c.block for c in rows}):
            test=[c for c in full if c.block==k]
            folds.append([name,k,*coef.get(k,(0,0,'')),*errors(test,pred)])
        if name!='S19A':
            continue
        earlier,_=forecast(rows,past=True)
        calendar=[]
        for k in sorted({c.block for c in full if c.a in earlier}):
            calendar.append([k,*errors([c for c in full if c.block==k],earlier)])
        calendar.append(['all',*errors(full,earlier)])
        write(out,'calendar','held '+metrics,calendar)
        first={}
        for c in sorted(full,key=lambda c:(c.a.third,c.a.i)):
            first.setdefault(c.target,c)
        cuts={
            'same_rec':[c for c in full if c.a.rec==c.prior.rec==c.target.rec],
            'prior_ended':[c for c in full if c.prior.duration>0 and c.prior.t+c.prior.duration<=c.a.t],
            'robust_A':[c for c in full if abs(c.a.a-c.a.b)>4000],
            'unique_target':list(first.values())}
        for label,subset in cuts.items():
            scores.append([name,label,*errors(subset,pred)])
        stable=[panel[a] for a in common]
        for j,key in enumerate(NAMES):
            scores.append([name,'linked_'+key,*errors(stable,pred,{a:y[j] for a,y in common.items()})])
        for k in sorted({c.block for c in full}):
            reduced,_=forecast(rows,remove=k)
            removals.append([k,*errors(full,reduced)])
        for shift in range(-1,101):
            shifted,_=forecast(rows,shift)
            same=sum(c.shifts[shift+1]==sign(c.a) for c in full)
            shifts.append([shift,same,*errors(full,shifted)])
    write(out,'flow','release sign '+flow_head,counts)
    write(out,'folds','release held train issued_with_history sign_slope_ms '+metrics,folds)
    write(out,'scores','release sample '+metrics,scores)
    write(out,'deletions','omitted '+metrics,removals)
    write(out,'shifts','shift unchanged '+metrics,shifts)


if __name__=='__main__':
    run(*map(Path,sys.argv[1:]))
