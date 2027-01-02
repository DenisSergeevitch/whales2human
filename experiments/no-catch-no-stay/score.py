"""Score of the plan. Usage: python3 score.py MINUTES.csv"""
import sys, numpy as np, pandas as pd
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from model import ascent, cox, wide
from gate import feats, T
H=T.k.max()+3
def state_start(x):
    """First minute of the last run of the study team's state Ascent."""
    a=np.flatnonzero(x.state.values=='Ascent')
    if not len(a): return -1
    m=a[-1]
    while m-1 in a: m-=1
    return m
def load(sea,new=None,state=False,quiet=False,before=False):
    x=T[T.sea==sea]; x=x if new is None else x[x.new==new]; x=x[~x.dist.astype(bool)] if quiet else x; x=x[~x.after.astype(bool)] if before else x
    if state: x=x[x.dive.isin([d for d,g in x.groupby('dive',sort=False) if state_start(g)>=0])]
    us=sorted(x.unit.unique()); g=list(x.groupby('dive',sort=False)); n=len(g)
    z=dict(u=np.array([us.index(x.unit.iloc[0]) for _,x in g]),names=us,A=np.zeros(n,int),b=np.zeros((n,H),bool))
    for c in ('d','rc','pi','no'): z[c]=np.zeros((n,H))
    for i,(_,x) in enumerate(g):
        L=len(x); v=x.depth.values; z['A'][i]=state_start(x) if state else ascent(v); z['b'][i,:L]=x.nbuzz.values>0
        for c,q in (('d','depth'),('rc','rc'),('pi','pitch'),('no','noon')): z[c][i,:L]=x[q].fillna(1).values
    z['G']=np.full((n,H),-1); z['R']=np.zeros((n,H))
    for i in range(n):
        s=-1;c=0;f=0
        for t in range(H):
            if z['b'][i,t]:
                s=0;c+=1; f=f or t+1
            elif s>=0: s+=1
            z['G'][i,t]=s; z['R'][i,t]=c/(t+2-f) if f else 0
    z['F']=feats(z['d']); z['ok']=(z['G']>=0)&(z['d']>=100)
    return z
def fit(z,cue=None,ok=None,guard=2,strat=1,extra=(),keep=None):
    cue=(z['G']>=3)*1. if cue is None else cue; ok=z['ok'] if ok is None else ok
    X=np.stack([cue,z['R']]+z['F']+list(extra),2); u,A=z['u'],z['A']
    if keep is not None:
        u=np.unique(u[keep],return_inverse=True)[1]; A,X,ok=A[keep],X[keep],ok[keep]
    if strat: return wide(u,A,X,ok,guard)[:4]
    b,se,p=cox(u,A,X,ok,strat,guard=guard); return b,se,p,u.max()
def show(name,r):
    from scipy import stats
    b,se,p,df=r; q=stats.t.ppf(.975,df); print(f'  {name:58s} hazard x{np.exp(b):.2f} ({np.exp(b-q*se):.2f} to {np.exp(b+q*se):.2f}), p {p:.4f}')
def forecast(z,ok):
    from scipy.special import expit
    i,t=np.nonzero(ok&(np.arange(H)[None]<=z['A'][:,None]-2)); y=(z['A'][i]==t+2)*1.; u=z['u'][i]
    X0=np.stack([t,t**2,z['R'][i,t]]+[f[i,t] for f in z['F']],1); c=(z['G'][i,t]>=3)*1.
    out={}
    for nm,X in (('constant',X0[:,:0]),('without the cue',X0),('with the cue',np.c_[X0,c])):
        ll=np.zeros(len(y))
        for k in np.unique(u):
            tr=u!=k; m,s=X[tr].mean(0),X[tr].std(0); s=np.where(s>1e-9,s,1); Z=np.c_[np.ones(len(X)),(X-m)/s]; b=np.zeros(Z.shape[1]); b[0]=np.log(y[tr].mean()/(1-y[tr].mean())); P=np.eye(len(b)); P[0,0]=0
            for _ in range(30):
                p=expit(Z[tr]@b); g=Z[tr].T@(y[tr]-p)-P@b; I=(Z[tr].T*(p*(1-p)))@Z[tr]+P; st=np.linalg.solve(I,g); b+=st
                if abs(st).max()<1e-8: break
            p=np.clip(expit(Z@b),1e-9,1-1e-9); ll[~tr]=-(y*np.log(p)+(1-y)*np.log(1-p))[~tr]
        out[nm]=np.array([ll[u==k].mean() for k in np.unique(u)])
    d=out['without the cue']-out['with the cue']; r=np.random.default_rng(1); bs=[d[r.integers(0,len(d),len(d))].mean() for _ in range(2000)]
    print('  forecast, log loss:',', '.join(f'{k} {v.mean():.4f}' for k,v in out.items()),f'| gain of the cue {d.mean():+.5f} ({np.quantile(bs,.025):+.5f} to {np.quantile(bs,.975):+.5f}); {len(y)} moments, {int(y.sum())} ascents')
for sea,nm,new in (('N','NORWAY, THE NEW DATES ALONE',1),('N','NORWAY, THE OLD DATES ALONE',0),('N','NORWAY, ALL DATES (decides)',None),('D','DOMINICA',None)):
    z=load(sea,new); ok=z['ok']&(z['rc']>0) if sea=='N' else z['ok']; u,A,G=z['u'],z['A'],z['G']; n=len(u); I=np.arange(n)
    at=np.where(A>=2,ok[I,np.maximum(A-2,0)],False); used=[]; cu=[];ex=[]
    for i in np.flatnonzero(at):
        r=(u==u[i])&(A>=A[i])&ok[:,A[i]-2]
        if r.sum()>1: used.append(i); cu.append(G[i,A[i]-2]>=3); ex.append((G[r,A[i]-2]>=3).mean())
    used=np.array(used); print(f'{nm}: {n} dives, {at.sum()} with an ascent at risk, {len(used)} with a dive to compare, {len(set(u[used]))} units; cue at the ascent {sum(cu)}, expected {sum(ex):.1f}')
    m=fit(z,ok=ok); show('MAIN',m); s=np.sign(m[0])
    lo=[fit(z,ok=ok,keep=u!=k)[0] for k in range(u.max()+1)]; j=[int(np.argmin(lo)),int(np.argmax(lo))]
    print(f'  without one unit: x{np.exp(min(lo)):.2f} (without {z["names"][j[0]]}) to x{np.exp(max(lo)):.2f} (without {z["names"][j[1]]})')
    show('cue one minute earlier (guard 2)',fit(z,ok=ok,guard=3)); show('cue two minutes earlier',fit(z,ok=ok,guard=4))
    rise=z['F'][3]*100; show('not yet rising (< 10 m in 3 min)',fit(z,ok=ok&(rise>-10)))
    pr=np.full((n,H),np.nan); 
    for i in range(1,n):
        if u[i]==u[i-1]: pr[i]=(G[i-1]>=3)
    show('cue of the previous dive, same minute',fit(z,cue=np.nan_to_num(pr),ok=ok&~np.isnan(pr)&(np.arange(H)[None]<=np.r_[0,A[:-1]][:,None])))
    show('dose min(G,5), per minute',fit(z,cue=np.clip(G,0,5)*1.,ok=ok)); show('risk sets of the whole sea',fit(z,ok=ok,strat=0))
    show('cue and clock only, no other feature',(lambda q:q[:4])(wide(u,A,((G>=3)*1.)[...,None],ok)))
    if sea=='N':
        for t_,kw in (('ascent by the study teams\' states',dict(state=True)),('without dives after other sounds',dict(quiet=True))):
            y=load(sea,new,**kw); r=fit(y,ok=y['ok']&(y['rc']>0)); show(t_,r); print(f'      {len(y["A"])} dives')
    if sea=='N' and new==0:
        w=z['no']*np.pi/12; show('with pitch and hour',fit(z,ok=ok,extra=[z['pi'],np.sin(w),np.cos(w)])); show('without the clicking rule',fit(z))
    cu=np.array(cu)*1.;ex=np.array(ex)
    v=np.bincount(u[used],ex*(1-ex)); print('  heaviest units:',', '.join(f'{z["names"][k]} {v[k]/v.sum():.0%}' for k in np.argsort(-v)[:4]))
    print('  unit: cue at ascent - expected:',', '.join(f'{z["names"][k]} {cu[u[used]==k].sum():.0f}-{ex[u[used]==k].sum():.1f}' for k in sorted(set(u[used]))))
    forecast(z,ok)
