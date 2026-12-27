"""T-2937: seven endpoints, date-held-out annotation-only forecast family."""
import hashlib
import json
import runpy
import sys
from pathlib import Path
from collections import Counter, defaultdict
import numpy as np
M=runpy.run_path(str(Path(__file__).with_name("cases.py")))
TASKS,TYPES=M["TASKS"],M["TYPES"]
B=199

def digest(cases):
    a=sorted((r["anchor"],r["target_id"]) for r in cases)
    return hashlib.sha256(json.dumps(a,separators=(",",":")).encode()).hexdigest()

def arrays(cases):
    X=np.asarray([r["base"] for r in cases],float)
    Z=np.asarray([r["extra"] for r in cases],float)
    dates=np.array([r["date"] for r in cases])
    u,di=np.unique(dates,return_inverse=True)
    D=np.array([(di==j)/sum(di==j) for j in range(len(u))])
    n=np.bincount(di)
    return X,Z,u,di,D,n

def operator(X,di):
    """Exact linear ridge prediction operator, no outcome values needed."""
    N=len(di);P=np.zeros((N,N))
    for d in sorted(set(di)):
        te=np.flatnonzero(di==d);tr=np.flatnonzero(di!=d)
        weeks=np.bincount(di[tr])
        if len(tr)<20 or sum(weeks>0)<4:raise ValueError("unsupported training fold")
        w=1/weeks[di[tr]];w=w/w.sum()
        mu=w@X[tr];sd=np.sqrt(w@((X[tr]-mu)**2));sd[sd<1e-12]=1
        A=(X[tr]-mu)/sd;C=(X[te]-mu)/sd
        G=np.sqrt(w[:,None])*A
        if A.shape[1]>len(tr):
            # dual exact ridge, centered intercept
            K=np.linalg.solve(G@G.T+.1*np.eye(len(tr)),np.diag(np.sqrt(w)))
            P[np.ix_(te,tr)]=C@G.T@K+w
        else:
            K=np.linalg.solve(A.T@(w[:,None]*A)+.1*np.eye(A.shape[1]),A.T*w)
            P[np.ix_(te,tr)]=C@K+w
    return P

def probabilities(P,Y):
    p=np.clip(P@Y,0,1);tot=p.sum(1,keepdims=True)
    return np.divide(p,tot,out=np.full_like(p,1/Y.shape[1]),where=tot>0)

def losses(P,Y,D):
    p=probabilities(P,Y)
    return D@np.sum((p-Y)**2,axis=1), float(np.mean(np.argmax(p,axis=1)==np.argmax(Y,axis=1)))

def binary_losses(P,y,D):
    return D@(2*(np.clip(P@y,0,1)-y)**2)

def shuffle_ops(X,Z,cases,di,number):
    blocks=defaultdict(list)
    for i,r in enumerate(cases):blocks[(r["date"],r["anchor_f"],r["phase"])].append(i)
    # deterministic block order
    block=[np.array(v,dtype=int) for _,v in sorted(blocks.items())]
    movable=np.zeros(len(cases),bool)
    for ix in block:
        if len(ix)>1 and np.any(Z[ix]!=Z[ix[0]]):movable[ix]=True
    rng=np.random.default_rng(2939+number)
    Q=np.empty((B,len(cases),len(cases)),float)
    for b in range(B):
        perm=np.arange(len(cases))
        for ix in block:perm[ix]=rng.permutation(ix)
        Q[b]=operator(np.column_stack((X,Z[perm])),di)
    return Q,movable

def coverage(n,labels,movable):
    return bool(n.sum()>=50 and len(n)>=8 and sum(labels>=10)>=2 and
                n.sum()-max(n)>=20 and len(n)-1>=4 and movable>=n.sum()/2)

def check(b0,b1,delta,shuffled,n,labels,movable,number):
    v=delta
    mean=float(np.mean(v));base=float(np.mean(b0));added=float(np.mean(b1))
    rng=np.random.default_rng(2932+number)
    bootstrap=rng.integers(0,len(v),(1999,len(v)))
    ci=np.quantile(v[bootstrap].mean(1),[.025,.975]).tolist()
    largest=int(np.argmax(n));without=float(np.delete(v,largest).mean())
    tail=(1+int(np.sum(shuffled>=mean)))/(B+1)
    rel=mean/base if base>0 else 0.
    gates=dict(coverage=coverage(n,labels,movable),gain=rel>=.02,ci=ci[0]>0,
               influence=without>0,adjusted_tail=min(1,7*tail)<=.05)
    return dict(baseline=base,added=added,gain=mean,relative_gain=rel,ci=ci,
                without_largest=without,tail=tail,adjusted_tail=min(1,7*tail),
                movable=int(movable),shuffle_q=np.quantile(shuffled,[.025,.5,.95,.975]).tolist(),
                gates=gates,positive=all(gates.values()))

def synthetic_decisions(l0,l1,shuffle_loss,y,D,di,n,movable,number,keep_dates):
    """Full decision per draw; same folds, output intervals and shuffle family."""
    n=n[keep_dates];d0=l0[keep_dates];d1=l1[keep_dates];v=d0-d1
    a=v.mean(0);base=d0.mean(0)
    keep_rows=keep_dates[di]
    labels1=y[keep_rows].sum(0);labels0=sum(keep_rows)-labels1
    cover=(sum(n)>=50 and len(n)>=8 and sum(n)-max(n)>=20 and len(n)-1>=4
           and sum(movable[keep_rows])>=sum(n)/2)
    c=cover & (labels1>=10)&(labels0>=10)
    rng=np.random.default_rng(2932+number)
    ix=rng.integers(0,len(n),(1999,len(n)))
    low=np.quantile(v[ix].mean(1),.025,axis=0)
    without=np.delete(v,int(np.argmax(n)),axis=0).mean(0)
    sh=d0.mean(0)[None,:]-shuffle_loss[:,keep_dates,:].mean(1)
    tail=(1+np.sum(sh>=a,axis=0))/(B+1)
    g=np.array([c,(base>0)&(a>=.02*base),low>0,without>0,7*tail<=.05])
    hit=np.all(g,axis=0)
    return dict(pass_count=int(hit.sum()),fail_count=int(len(hit)-hit.sum()),errors=0,
                gates={k:int(z.sum()) for k,z in zip(["coverage","gain","ci","influence","adjusted_tail"],g)})

def simulate(P0,P1,Q,X,Z,D,di,n,movable,number):
    rng=np.random.default_rng(2946+number)
    def zz(x):
        return np.clip((x-x.mean())/(x.std() or 1),-1,1)
    z0=zz(X[:,1]);z1=zz(Z[:,0 if TASKS[number]=="repair" else 1])
    keep=np.ones(len(n),bool);drop=keep.copy();drop[np.argmax(n)]=False
    out={}
    for effect in (0,.10,.20):
        p=np.clip(.5+.1*z0[:,None]+.05*rng.normal(size=(len(n),100))[di]+effect*z1[:,None],.05,.95)
        y=(rng.random(p.shape)<p).astype(float)
        l0=binary_losses(P0,y,D);l1=binary_losses(P1,y,D)
        sl=np.array([binary_losses(q,y,D) for q in Q])
        out[str(effect)]={"full":synthetic_decisions(l0,l1,sl,y,D,di,n,movable,number,keep),
                          "drop_largest":synthetic_decisions(l0,l1,sl,y,D,di,n,movable,number,drop)}
    return out

def task_score(cases,number,simulate_and_shuffle=True):
    count=len(cases);days=len({r["date"] for r in cases})
    out=dict(cases=count,dates=days,groups=len({r["group"] for r in cases}),case_sha256=digest(cases))
    if count<20 or days<6:
        out["verdict"]="insufficient coverage, not scored";return out
    X,Z,u,di,D,n=arrays(cases)
    try:
        P0=operator(X,di);P1=operator(np.column_stack((X,Z)),di)
    except ValueError as e:
        out["verdict"]=str(e);return out
    if simulate_and_shuffle:
        Q,mov=shuffle_ops(X,Z,cases,di,number)
        out["simulation"]=simulate(P0,P1,Q,X,Z,D,di,n,mov,number)
        print(json.dumps({"task":TASKS[number],"simulation":out["simulation"]}),file=sys.stderr,flush=True)
    # Measured labels only used after synthetic decision simulations for this task.
    K=len(TYPES) if TASKS[number] in ("content","adaptation") else 2
    y=np.array([r["y"] for r in cases]);Y=np.eye(K)[y];lab=np.bincount(y,minlength=K)
    b0,acc0=losses(P0,Y,D);b1,acc1=losses(P1,Y,D);gain=b0-b1
    out.update(targets=lab.tolist(),baseline_accuracy=acc0,added_accuracy=acc1,
               date_scores=[[str(u[i]),int(n[i]),float(b0[i]),float(b1[i]),float(gain[i]),np.bincount(y[di==i],minlength=K).tolist()] for i in range(len(u))],
               wins=int(sum(gain>0)),largest_date=str(u[np.argmax(n)]))
    if TASKS[number]=="repair":
        out["observed_other_marker_counts"]={str(k):int(v) for k,v in Counter(r["contrast"] for r in cases).items()}
    if simulate_and_shuffle:
        sh=np.array([np.mean(b0-losses(q,Y,D)[0]) for q in Q])
        out.update(check(b0,b1,gain,sh,n,lab,int(sum(mov)),number))
        out["verdict"]="candidate annotation forecast" if out["positive"] else ("failed forecast gate" if out["gates"]["coverage"] else "descriptive only; coverage gate fails")
    else:
        out.update(baseline=float(b0.mean()),added=float(b1.mean()),gain=float(gain.mean()),relative_gain=float(gain.mean()/b0.mean()) if b0.mean()>0 else 0)
        out["verdict"]="sensitivity only"
    return out

def run(path):
    runs,c,chosen=M["load"](path);rows,abstain=M["build"](runs)
    other,sc,_=M["load"](path,True);sens,sa=M["build"](other)
    result=dict(source_sha256=M["SHA"],selection=c,chosen_tags=chosen,case_exclusions=abstain,
                vocabulary=TYPES,endpoints={},sensitivity_selection=sc,sensitivity_exclusions=sa)
    # All endpoint simulations performed before their own actual scores; no adaptation outcomes used.
    for k,t in enumerate(TASKS):
        result["endpoints"][t]=task_score(rows[t],k)
        result["endpoints"][t]["exclude_sw061b00"]=task_score(sens[t],k,False)
    print(json.dumps(result,indent=2,sort_keys=True,allow_nan=False))
if __name__=="__main__":run(sys.argv[1])
