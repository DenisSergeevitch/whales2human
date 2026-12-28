"""the page's score, written again after looking up its definitions in elsewhere.py: usual = one line per site on recorder, distance, distance squared, cos and sin of the bearing, divided by its spread;
every whale weighs one (a recording with n whales in pairs weighs n); no mean taken off; strangers: three or more of the site, within 700 m, three calendar days away. usage: score2.py table.csv"""
import numpy as np,pandas as pd,sys
def prep(d,ref=None):
    d=d.reset_index(drop=True).copy(); R=d if ref is None else ref.reset_index(drop=True); f=lambda q:pd.Series(q.deployment.str[:3]); d['site']=f(d); R=R.assign(site=f(R)); d['res']=np.nan; R=R.assign(res=np.nan)
    for s in R.site.unique():
        dep=sorted(R.deployment[R.site==s].unique()); X=lambda q:np.c_[np.stack([(q.deployment==p).values*1. for p in dep],1),q.range/1e3,(q.range/1e3)**2,np.cos(np.radians(q.bearing)),np.sin(np.radians(q.bearing))]; r=R[R.site==s]; b=np.linalg.lstsq(X(r),r.depth.values,rcond=None)[0]; v=r.depth.values-X(r)@b; R.loc[r.index,'res']=v/v.std(); m=d.site==s; d.loc[m,'res']=(d.depth[m].values-X(d[m])@b)/v.std()
    dd=lambda q:pd.to_datetime(q.file.str[:8]).values.astype('datetime64[D]').astype(int); P=lambda q:np.c_[q.range*np.cos(np.radians(q.bearing)),q.range*np.sin(np.radians(q.bearing))]; t,tr,x,xr=dd(d),dd(R),P(d),P(R); s=np.full(len(d),np.nan)
    for i in range(len(d)):
        m=(R.site.values==d.site[i])&(np.abs(tr-t[i])>=3)&(np.hypot(*(xr-x[i]).T)<700)
        if m.sum()>=3: s[i]=d.res[i]-R.res.values[m].mean()
    d['less']=s; return d
def pairs(d):
    O=[]
    for _,g in d.groupby(['deployment','file'],sort=False):
        k=g.index.values; i,j=np.triu_indices(len(k),1); i,j=k[i],k[j]; ok=np.abs((d.bearing.values[i]-d.bearing.values[j]+180)%360-180)>=15
        if ok.any(): i,j=i[ok],j[ok]; O.append(np.c_[i,j,np.full(len(i),len(np.unique(np.r_[i,j]))/len(i))])
    O=np.concatenate(O); return O[:,0].astype(int),O[:,1].astype(int),O[:,2]
def alike(d,col,P,B=4000,seed=0,equal=False,col2=None):
    i,j,w=P; a=d[col].values; m=np.isfinite(a[i])&np.isfinite(a[j]); i,j,w=i[m],j[m],w[m]; w=np.ones(len(w)) if equal else w; u,k=np.unique((d.deployment+d.file.str[:8]).values[i],return_inverse=True); c=np.bincount(k,w*a[i]*a[j]); v=np.bincount(k,w*(a[i]**2+a[j]**2)/2); q=np.random.default_rng(seed).integers(len(u),size=(B,len(u))); lo,hi=np.percentile(c[q].sum(1)/v[q].sum(1),[2.5,97.5]); return c.sum()/v.sum(),lo,hi,len(i),len(u)
def show(d,name,ref=None,only=None):
    d=prep(d,ref)
    if only is not None: d=d[[k in only for k in zip(d.deployment,d.file)]].reset_index(drop=True)
    P=pairs(d); f=lambda q:'%+.2f (%+.2f to %+.2f), %d pairs, %d days'%q; print(f'{name}: {len(d)} whales | plain {f(alike(d,"res",P))} | less strangers {f(alike(d,"less",P))} | plain, every pair weighs the same {f(alike(d,"res",P,equal=True))}',flush=True); return d
if __name__=='__main__':
    c=['deployment','file','depth','range','bearing']; A=pd.read_csv('../../repo/experiments/depth-elsewhere/elsewhere.csv')[c]; smp=pd.read_csv('sample.csv'); G=set(zip(*smp[smp.group=='pairs'][['deployment','file']].values.T)); show(A,'published table'); show(A,'published table, 70 recordings',only=G)
    M=pd.read_csv(sys.argv[2]); F=M[M.md.notna()]; show(F[c],'table whales that I found, depths of the table',ref=A,only=G)
    E=pd.read_csv(sys.argv[1]); E['bearing']=E.b
    W=F.assign(depth=F.md,range=F.mr,bearing=F.mb)[c]; show(W,'the same whales, my depths, usual from the table',ref=A,only=G); show(W,'the same whales, my depths, usual from my whales',ref=E[c],only=G)
    def one(E,w=8):
        k=[]
        for _,g in E.groupby(['deployment','file']):
            g=g.sort_values('n',ascending=False); s=[]
            for r in g.itertuples():
                if all(abs((r.b-b+180)%360-180)>=w for b in s): s.append(r.b); k.append(r.Index)
        return E.loc[sorted(k)]
    for n,q in {'my whales alone':E,'my whales, echo elevation fits within 2 deg':E[E.misfit.abs()<=2],'my whales, 100 echoes or more':E[E.n>=100],'my whales, 200 echoes or more':E[E.n>=200],'my whales, one a direction (8 deg)':one(E),'my whales that the table has':E[E.known],'my whales that the table lacks':E[~E.known]}.items(): show(q[c],n,only=G)
