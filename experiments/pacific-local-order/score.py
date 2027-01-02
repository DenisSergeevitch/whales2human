"""Reproduce the two frozen anonymous Pacific call-order audits."""
import argparse,csv,hashlib,json
from collections import Counter,defaultdict,deque
from datetime import datetime
from pathlib import Path
import numpy as np
EXPECTED={'times.csv':'8a3c75b2b22ca31cbd407d175183861f3b52398fb1b7198bf5cf2c0f97ddce01','pacific_coda_data.csv':'96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf'}
IC=['ICI'+str(i) for i in range(1,31)]
def load(root):
    root=Path(root)
    for n,h in EXPECTED.items(): assert hashlib.sha256((root/n).read_bytes()).hexdigest()==h,n
    with (root/'times.csv').open() as f:t=list(csv.DictReader(f))
    with (root/'pacific_coda_data.csv').open(encoding='utf-8-sig') as f:s=list(csv.DictReader(f))
    assert len(t)==16219 and len(s)==24237 and len({x['row'] for x in t})==len(t)
    roster=sorted({x['coda_type'] for x in s}-{'#N/A'}); assert len(roster)==100
    return t,s,roster
def sessions(raw,thin=True,omit=False):
    t,s,roster=raw; mapping={k:i for i,k in enumerate(roster)}
    doubled={r['time'][:10] for r in t if r['gaps']=='doubled'}
    data=defaultdict(list); exc=Counter()
    for order,r in enumerate(t):
        date=r['time'][:10]; y=int(date[:4]); a=s[int(r['row'])-1]
        assert a['coda_number']==r['coda_number']
        if date in doubled:exc['doubled_day']+=1;continue
        if y>=2013:exc['coarse_year']+=1;continue
        if r['note']=='year differs':exc['year_mismatch']+=1;continue
        assert date==a['date']
        if omit and r['note']=='click count differs':exc['click_count_mismatch']+=1;continue
        tt=datetime.fromisoformat(r['time']); sec=tt.hour*3600+tt.minute*60+tt.second
        data[date].append((sec,order,mapping.get(a['coda_type'],-1),int(a['nclicks']),np.array([float(a[c]) for c in IC])))
    out=[]
    for date,items in sorted(data.items()):
        kept=[]
        for c in sorted(items,key=lambda v:(v[0],v[1])):
            if thin and c[3]>=4 and any(c[0]-k[0]<=2 and c[3]==k[3] and np.max(np.abs(c[4]-k[4]))<=.001 for k in kept[-30:]):
                exc['thin']+=1;continue
            kept.append(c)
        stamps=defaultdict(list)
        for c in kept:stamps[c[0]].append(c[2])
        group=[];last=None
        for sec,types in sorted(stamps.items()):
            if last is not None and sec-last>300:out.append((date,group));group=[]
            group.append((sec,types));last=sec
        if group:out.append((date,group))
    exc.update({'retained':sum(len(v) for _,g in out for _,v in g),'sessions':len(out),'dates':len({d for d,g in out}), 'tied_stamps':sum(len(v)>1 for _,g in out for _,v in g),'untyped_rows':sum(v.count(-1) for _,g in out for _,v in g)})
    return out,dict(exc)
def vec(types,K=100):return np.bincount([v for v in types if v>=0],minlength=K)
def chance(c):
    n=int(c.sum()); return np.dot(c,c-1)/(n*(n-1)) if n>=2 else float('nan')
def bootstrap(day,seed=20261228):
    by=defaultdict(list)
    for d,v in day.items():by[d[:4]].append(v)
    y=sorted(by); totals=np.array([sum(by[k]) for k in y]); lengths=np.array([len(by[k]) for k in y])
    ix=np.random.default_rng(seed).integers(0,len(y),(10000,len(y)))
    z=totals[ix].sum(axis=1)/lengths[ix].sum(axis=1)
    return np.percentile(z,[2.5,97.5]).tolist()
def summary(gain,n):
    days=sorted(gain);yrs=sorted({d[:4] for d in days}); a=np.array([gain[d] for d in days])
    year={y:float(np.mean([gain[d] for d in days if d.startswith(y)])) for y in yrs}
    omit={y:float(np.mean([gain[d] for d in days if not d.startswith(y)])) for y in yrs if len(yrs)>1}
    largest=max(days,key=lambda d:n[d]); return {'mean':float(a.mean()),'positive_days':int((a>0).sum()),'positive_years':sum(v>0 for v in year.values()),'years':year,'year_boot95':bootstrap(gain),'omit_year':omit,'largest_date':largest,'largest_omitted_gain':float(np.mean([gain[d] for d in days if d!=largest]))}
def task_a(sessions,strict=False,single_pool=False):
    stats=defaultdict(list); excluded=Counter()
    for d,g in sessions:
        if len(g)<2:continue
        X=[vec(t) for _,t in g];times=[t for t,_ in g];tot=sum(X);sc=chance(tot)
        pool=[v if not single_pool or len(t)==1 else np.zeros(100,dtype=int) for v,(_,t) in zip(X,g)]
        # For singleton-pool sensitivity condition all comparisons on singleton row slots.
        if single_pool:sc=chance(sum(pool))
        blocks={}
        for w in [15,30,60,120]:
            for o in (0,w//3,2*w//3):
                ids=[(t-times[0]+o)//w for t in times];counts=defaultdict(lambda:np.zeros(100,dtype=int))
                for i,v in zip(ids,pool):counts[i]+=v
                blocks[w,o]=(ids,counts)
        for i in range(len(g)-1):
            delta=times[i+1]-times[i]
            if not 1<=delta<=10:excluded['gap']+=1;continue
            if strict and (len(g[i][1])!=1 or len(g[i+1][1])!=1):excluded['tie']+=1;continue
            a,b=X[i],X[i+1]
            if not a.sum() or not b.sum():excluded['untyped']+=1;continue
            obs=np.dot(a,b)/(a.sum()*b.sum());vals=[obs,sc]
            for w in (15,30,60,120):
                parts=[]
                for o in (0,w//3,2*w//3):
                    ids,c=blocks[w,o]; x,y=ids[i:i+2];u,v=c[x],c[y]
                    parts.append(chance(u) if x==y else np.dot(u,v)/(u.sum()*v.sum()))
                vals.append(float(np.mean(parts)))
            stats[d].append(vals)
    keep={d:np.mean(v,axis=0) for d,v in sorted(stats.items()) if len(v)>=20}
    assert keep
    n={d:len(stats[d]) for d in keep};names=['observed','session','local15','local30','local60','local120'];V=np.array(list(keep.values()))
    gain={k:summary({d:float(v[0]-v[i]) for d,v in keep.items()},n) for i,k in enumerate(names) if i}
    G=gain['local30'];gate=G['mean']>=.03 and G['positive_days']>=.75*len(keep) and G['year_boot95'][0]>0 and min(G['omit_year'].values())>0 and G['largest_omitted_gain']>0
    return {'days':len(keep),'steps':sum(n.values()),'below_floor_days':sum(len(v)<20 for v in stats.values()),'below_floor_steps':sum(len(v) for v in stats.values() if len(v)<20),'exclusions':dict(excluded),'score':dict(zip(names,V.mean(axis=0).tolist())),'gain':gain,'verdict':'supported' if gate else 'not supported','byday':{d:{'n':n[d],**dict(zip(names,v.tolist()))} for d,v in keep.items()}}
def cases(sessions,horizon=60,nonoverlap=False):
    dct=defaultdict(list);exc=Counter()
    for d,g in sessions:
        history=deque();hist=np.zeros(100,dtype=int);last_target=-1
        for i,(t,lst) in enumerate(g):
            while history and history[0][0]<t-horizon:
                hist-=history.popleft()[1]
            if i+1<len(g):
                s,l2=g[i+1]
                if not 1<=s-t<=10:exc['gap']+=1
                elif len(lst)!=1 or len(l2)!=1:exc['tie']+=1
                elif lst[0]<0 or l2[0]<0:exc['untyped']+=1
                elif nonoverlap and t<=last_target:exc['overlap']+=1
                else:
                    dct[d].append((lst[0],l2[0],hist.copy(),t,s))
                    last_target=s
            v=vec(lst);hist+=v;history.append((t,v))
    eligible={d:v for d,v in sorted(dct.items()) if len(v)>=20}
    exc['below_floor_days']=sum(len(v)<20 for v in dct.values());exc['below_floor_cases']=sum(len(v) for v in dct.values() if len(v)<20)
    rows=[(d,*c) for d,l in eligible.items() for c in l]
    return np.array([x[0] for x in rows]),np.array([x[1] for x in rows]),np.array([x[2] for x in rows]),np.array([x[3] for x in rows]),dict(exc)
def norm(x):return x/x.sum(axis=1,keepdims=True)
def repeat(q,a,alpha):
    p=q.copy();p[np.arange(len(a)),a]*=np.exp(alpha);return norm(p)
def fit(d,a,b,h):
    n=Counter(d);w=np.array([len(d)/(len(n)*n[k]) for k in d])
    p=(np.bincount(b,weights=w,minlength=100)+1)/(len(d)+100)
    q=norm(h+4*p)
    i=np.arange(len(d));alphas=np.arange(-10,51)/10
    # Algebraically identical repeat boost normalization for all grid values.
    z=q[i,a];base=q[i,b];score=[-np.dot(w,np.log(base)+x*(a==b)-np.log1p(z*np.expm1(x))) for x in alphas]
    alpha=float(alphas[np.argmin(score)]);R=repeat(q,a,alpha)
    C=np.zeros((100,100));E=C.copy();np.add.at(C,(a,b),w);np.add.at(E,a,w[:,None]*R)
    D=np.clip((C+5)/(E+5),.25,4);S=np.clip((C+C.T+5)/(E+E.T+5),.25,4);np.fill_diagonal(D,1);np.fill_diagonal(S,1)
    return p,alpha,D,S
def task_b(sessions,horizon=60,nonoverlap=False,extra=False,case_arrays=None):
    d,a,b,h,exc=cases(sessions,horizon,nonoverlap) if case_arrays is None else case_arrays;n=Counter(d);year=np.array([x[:4] for x in d]);years=sorted(set(year));names=['P','R','J','F','V']
    losses=np.zeros((len(d),5));closs=np.full((len(d),5),np.nan);alphas={}
    for y in years:
        tr=year!=y;te=~tr;p,alpha,D,S=fit(d[tr],a[tr],b[tr],h[tr]);alphas[y]=alpha
        q=norm(h[te]+4*p);A=a[te];B=b[te];i=np.arange(len(A));r=repeat(q,A,alpha)
        probs=[q,r,norm(r*S[A]),norm(r*D[A]),norm(r*D.T[A])]
        for j,P in enumerate(probs):
            losses[te,j]=-np.log(P[i,B]);closs[te,j]=np.where(A!=B,-np.log(P[i,B]/(1-P[i,A])),np.nan)
    byday={k:losses[d==k].mean(axis=0) for k in sorted(n)}
    cday={k:np.nanmean(closs[d==k],axis=0) for k in sorted(n) if np.any((d==k)&(a!=b))}
    sc=dict(zip(names,np.mean(list(byday.values()),axis=0).tolist()));cs=dict(zip(names,np.mean(list(cday.values()),axis=0).tolist()))
    gain=summary({k:float(v[2]-v[3]) for k,v in byday.items()},n)
    gate=len(years)>=4 and min(sc[k]-sc['F'] for k in ['J','R','V'])>=.01 and gain['positive_years']>=.75*len(years) and gain['year_boot95'][0]>0 and min(gain['omit_year'].values())>0 and gain['largest_omitted_gain']>0 and cs['J']>cs['F']
    result={'cases':len(d),'days':len(n),'years':len(years),'no_context':int((h.sum(axis=1)==0).sum()),'repeats':int((a==b).sum()),'nonrepeat_cases':int((a!=b).sum()),'nonrepeat_days':len(cday),'score':sc,'conditional_nonrepeat':cs,'gain_J_minus_F':gain,'alpha':alphas,'verdict':'supported' if gate else 'not supported','exclusions':exc,'byday':{k:{'n':n[k],**dict(zip(names,v.tolist()))} for k,v in byday.items()}}
    if extra:return result,(d,a,b,h,losses)
    return result
def run(root):
    raw=load(root); s,inv=sessions(raw)
    A=task_a(s);B=task_b(s)
    print('A',A['days'],A['steps'],A['score'],A['verdict'],flush=True)
    print('B',B['days'],B['cases'],B['score'],B['verdict'],flush=True)
    s0,i0=sessions(raw,thin=False);sm,im=sessions(raw,omit=True)
    return {'inventory':inv,'A':A,'B':B,'sensitivity':{'A_singleton':task_a(s,True),'A_singleton_pool':task_a(s,True,True),'A_no_thin':task_a(s0),'A_omit_mismatch':task_a(sm),'B_30s':task_b(s,30),'B_120s':task_b(s,120),'B_no_thin':task_b(s0),'B_omit_mismatch':task_b(sm),'B_nonoverlap':task_b(s,nonoverlap=True)},'sensitivity_inventory':{'no_thin':i0,'omit_mismatch':im}}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('input_dir');p.add_argument('--output',required=True);a=p.parse_args()
    Path(a.output).write_text(json.dumps(run(a.input_dir),sort_keys=True,indent=2,allow_nan=False)+'\n')
