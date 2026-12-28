"""Shared parts: the start of the ascent, made-up seas, and the Cox model of the plan.
The made-up seas use only the spread of ascent minutes and the spacing of buzz minutes."""
import numpy as np, pandas as pd, sys
from scipy import stats
def ascent(d):
    m=len(d)-2
    while m-1>=0 and d[m-1]-d[m]>=20: m-=1
    return m
def load(T,sea):
    D=[]
    for dv,x in T[T.sea==sea].groupby('dive',sort=False):
        A=ascent(x.depth.values); bm=np.flatnonzero((x.nbuzz.values>0)&(x.k.values<=A))
        D.append((x.unit.iloc[0],A,bm))
    units=sorted({d[0] for d in D}); u=np.array([units.index(d[0]) for d in D])
    A=np.array([d[1] for d in D]); first=np.array([d[2][0] if len(d[2]) else -1 for d in D])
    gaps=[np.diff(d[2]) for d in D]
    H=90; n=np.array([(A>=t).sum() for t in range(H)]); e=np.bincount(A,minlength=H)[:H]
    h=np.where(n>0,e/np.maximum(n,1),1); h=np.convolve(h,np.ones(5)/5,'same'); h[np.arange(H)>A.max()]=1
    h[:A.min()]=0
    return dict(u=u,first=first,gaps=gaps,h=h,H=H)
def world(S,rng,hr=1,frail=0,drift=0,miss=0,cons=0,hsd=0):
    u=S['u'];nd=len(u);H=S['H']; K=u.max()+1
    fu=np.exp(rng.normal(0,frail,K)); du=rng.normal(0,drift,K); hu=hr*np.exp(rng.normal(0,hsd,K)) if hsd else np.full(K,float(hr))
    G=np.full((nd,H),-1); R=np.zeros((nd,H)); A=np.zeros(nd,int)
    for i in range(nd):
        same=np.flatnonzero((u==u[i])&(S['first']>=0)); 
        if len(same)==0: same=np.flatnonzero(S['first']>=0)
        j=rng.choice(same); pool=S['gaps'][j]
        if len(pool)<3: pool=np.concatenate([S['gaps'][k] for k in same]+[[3]])
        z=du[u[i]]+rng.normal(0,drift) if drift else 0
        b=np.zeros(H,bool); t=S['first'][j]
        while t<H:
            b[int(t)]=1; t+=max(1,round(rng.choice(pool)*np.exp(-z)+(rng.random()-.5 if z else 0)))
        g=-1; hz=S['h']*fu[u[i]]*np.exp(-z); a=H-1; gg=np.full(H,-1)
        for t in range(H):
            g=0 if b[t] else (g+1 if g>=0 else -1); gg[t]=g
        lag=np.concatenate([[-1,-1],gg[:-2]])
        p=np.where(S['h']>=1,1,1-(1-np.minimum(hz,.95))**np.where(lag>=3,hu[u[i]],1))
        a=int(np.argmax(rng.random(H)<p)); A[i]=a
        if cons: b[max(a-cons,0):a+1]=0
        if miss: b&=rng.random(H)>miss
        g=-1;c=0;f=0
        for t in range(H):
            if b[t]: g=0;c+=1; f=f or t+1
            elif g>=0: g+=1
            G[i,t]=g; R[i,t]=c/(t+2-f) if f else 0
    return u,A,G,R
def cox(u,A,X,ok,strat,guard=2):
    """X nd x H x p, covariate read at A-guard. Breslow, strata, cluster-robust by unit, t with K-1 df."""
    nd,H,p=X.shape; st=u if strat else np.zeros(nd,int)
    ev=[]
    for i in range(nd):
        t=A[i]-guard
        if t<0 or not ok[i,t]: continue
        r=np.flatnonzero((st==st[i])&(A>=A[i])&ok[:,t])
        if len(r)<2: continue
        ev.append((i,t,r))
    if len(ev)<10: return np.nan,np.nan,1.
    L=max(len(e[2]) for e in ev); M=np.zeros((len(ev),L,p)); W=np.zeros((len(ev),L),bool); C=np.zeros((len(ev),p)); id_=np.zeros((len(ev),L),int)
    for q,(i,t,r) in enumerate(ev): M[q,:len(r)]=X[r,t]; W[q,:len(r)]=1; C[q]=X[i,t]; id_[q,:len(r)]=r
    b=np.zeros(p)
    for it in range(25):
        w=np.exp(np.clip(M@b,-20,20))*W; w/=w.sum(1,keepdims=True)
        mu=np.einsum('ql,qlp->qp',w,M); D=M-mu[:,None]; I=np.einsum('ql,qlp,qlr->pr',w,D,D)+1e-6*np.eye(p)
        U=(C-mu).sum(0); s=np.linalg.solve(I,U); b=b+np.clip(s,-1,1)
        if np.abs(s).max()<1e-6: break
    dj=np.zeros((nd,p)); 
    for q,(i,t,r) in enumerate(ev): dj[i]+=C[q]-mu[q]
    # Lin-Wei correction
    np.add.at(dj,id_.ravel(),-(w[...,None]*D*W[...,None]).reshape(-1,p))
    K=len(np.unique(u[np.concatenate([e[2] for e in ev])])); g=np.zeros((u.max()+1,p)); np.add.at(g,u,dj); V=np.linalg.inv(I); V=V@(g.T@g)@V*K/(K-1)
    se=V[0,0]**.5
    return b[0],se,2*stats.t.sf(abs(b[0]/se),K-1)

def wide(u,A,X,ok,guard=2):
    """Main score with the wider of sandwich and jackknife error. Returns b, se, p, df, leave-one-out values."""
    b,se,p=cox(u,A,X,ok,1,guard)
    if not np.isfinite(b): return b,np.nan,1.,1,np.array([0.])
    # units with a comparison at an ascent
    t=np.maximum(A-guard,0); I=np.arange(len(u)); ks=[]
    for k in np.unique(u):
        m=np.flatnonzero(u==k)
        if any(A[i]>=guard and ok[i,t[i]] and ((A[m]>=A[i])&ok[m,t[i]]).sum()>1 for i in m): ks.append(k)
    lo=[]
    for k in ks:
        m=u!=k; lo.append(cox(np.unique(u[m],return_inverse=True)[1],A[m],X[m],ok[m],1,guard)[0])
    lo=np.array(lo); K=len(ks); jk=((K-1)/K*((lo-lo.mean())**2).sum())**.5; s=max(se,jk)
    return b,s,2*stats.t.sf(abs(b/s),K-1),K-1,lo
