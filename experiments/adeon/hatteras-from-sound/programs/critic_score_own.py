"""critic: main numbers from the track tables, written from plan.md"""
import numpy as np,pandas as pd,itertools,sys
D='$ROOT/leads/2969/'
wrap=lambda a:(np.asarray(a,float)+180)%360-180
def fit(t,b):
    b=np.rad2deg(np.unwrap(np.deg2rad(b))); X=np.c_[np.ones(len(t)),(t-t.mean())/60]; c,_,_,_=np.linalg.lstsq(X,b,rcond=None); r=b-X@c
    s=max((r@r/max(len(t)-2,1))**.5,.05); return c[1],s*(2/(X[:,1]@X[:,1]))**.5,c[0]
def mkpairs(T):
    out=[]
    for rec,g in T.groupby('recording'):
        W={k:h.sort_values('second')[['second','bearing']].values.astype(float) for k,h in g.groupby('whale')}
        for a,b in itertools.combinations(sorted(W),2):
            A,B=W[a],W[b]; lo=max(A[0,0],B[0,0]); hi=min(A[-1,0],B[-1,0])
            if hi-lo<120: continue
            A=A[(A[:,0]>=lo)&(A[:,0]<=hi)]; B=B[(B[:,0]>=lo)&(B[:,0]<=hi)]
            if min(len(A),len(B))<4: continue
            ka,ea,ma=fit(*A.T); kb,eb,mb=fit(*B.T); ap=float(wrap(ma-mb))
            if abs(ap)<12: continue
            za,zb=np.clip(ka/ea,-3,3),np.clip(kb/eb,-3,3)
            out.append((rec,g.station_day.iloc[0],a,b,lo,hi,ap,float(wrap(ma)),float(wrap(mb)),ka,ea,kb,eb,za,zb,np.cos(np.deg2rad(ap))*za*zb))
    return pd.DataFrame(out,columns='rec day a b lo hi ap ba bb ka ea kb eb za zb v'.split())
def daysum(P): return P.groupby('day').v.agg(s='sum',w=lambda x:x.abs().sum())
def boot(G,n=20000,seed=77):
    i=np.random.default_rng(seed).integers(len(G),size=(n,len(G))); return np.percentile(G.s.values[i].sum(1)/np.maximum(G.w.values[i].sum(1),1e-12),[2.5,97.5])
def exact(G):
    s=G.s.values; x=np.array([s[0]])          # by symmetry fix the first sign
    for a in s[1:]: x=np.concatenate([x+a,x-a])
    return np.mean(np.abs(x)>=abs(s.sum())-1e-9)
def widen(w,N=2000,B=400,seed=11):
    """rule of the interval-width page: six kinds of made-up days (own reading: normal / skewed noise; day scatter equal, between, or as if weight were number of pairs)"""
    w=np.asarray(w,float); w=w[w>0]; n=len(w); r=np.random.default_rng(seed); F=[]
    idx=r.integers(n,size=(B,n)); K=np.zeros((B,n)); np.add.at(K,(np.arange(B)[:,None],idx),1)
    for mix in (0,.5,1):
        sd=np.sqrt(mix+(1-mix)*np.minimum(w.mean()/w,50))
        for kind in ('n','s'):
            e=r.normal(size=(N,n)) if kind=='n' else (r.exponential(size=(N,n))-1)
            e=e*sd; x=e@w/w.sum(); v=(e*w)@K.T/(K@w); lo,hi=np.percentile(v,[2.5,97.5],1); F.append(np.quantile(np.where(x>0,x/np.maximum(x-lo,1e-9),-x/np.maximum(hi-x,1e-9)),.95))
    return max(F),F
def line(n,P,w=False):
    G=daysum(P); s=G.s.sum()/G.w.sum(); lo,hi=boot(G); t=f'{n:<42}{s:+.3f} ({lo:+.3f} to {hi:+.3f}) {len(P)} pairs {len(G)} days {(G.s>0).sum()} >0 worth {G.w.sum()**2/(G.w**2).sum():.1f} exact signs p {exact(G):.4f}'
    if w: f,F=widen(G.w.values); t+=f' | widened x{f:.2f} ({s-f*(s-lo):+.2f} to {s+f*(hi-s):+.2f}) kinds {np.round(F,2)}'
    print(t,flush=True)
def strangers(T,P,n=2000,seed=9):
    W=[]
    for (r,d,k),g in T.groupby(['recording','station_day','whale']):
        g=g.sort_values('second')
        if len(g)>=4: q=fit(g.second.values.astype(float),g.bearing.values); W.append((r[:7],d,float(wrap(q[2])),np.clip(q[0]/q[1],-3,3)))
    W=pd.DataFrame(W,columns='dep day b z'.split()); rng=np.random.default_rng(seed); C=[]
    for p in P.itertuples():
        m=(W.dep==p.rec[:7])&(W.day!=p.day); C.append([np.flatnonzero(m&(np.abs(wrap(W.b-x))<=20)) for x in (p.ba,p.bb)])
    ok=[i for i,c in enumerate(C) if len(c[0]) and len(c[1])]; X=[]; z,b=W.z.values,W.b.values; P=P.reset_index(drop=True)
    for _ in range(n):
        v=[]
        for i in ok:
            k=rng.integers(2); j=rng.choice(C[i][k]); o=(P.bb[i],P.zb[i]) if k==0 else (P.ba[i],P.za[i]); v.append(np.cos(np.deg2rad(b[j]-o[0]))*z[j]*o[1])
        v=np.array(v); X.append(v.sum()/np.abs(v).sum())
    r=P.v[ok].sum()/P.v[ok].abs().sum(); print(f'   strangers: {len(ok)} pairs, middle {np.mean(X):+.3f}, 95% below {np.quantile(X,.95):+.3f}, p {(1+sum(np.array(X)>=r))/(n+1):.4f}',flush=True)
def report(n,T,pin=None):
    T=T[T.station_day!='hat20180707']; P=mkpairs(T); print('=====',n,T.groupby(['recording','whale']).ngroups,'whales',T.recording.nunique(),'recordings',T.station_day.nunique(),'days'); line('all',P,True); strangers(T,P)
    for d,g in P.groupby(P.rec.str[:7]): line(d,g)
    if pin is not None:
        for m,k in (('page days',P.day.isin(pin)),('other days',~P.day.isin(pin))): 
            if k.any(): line(m,P[k])
    a=P.ap.abs(); line('12-20',P[a<20]); line('20 and up',P[a>=20],True); G=daysum(P); h=G.w.nlargest(2).index; line('without 2 heaviest '+' '.join(h),P[~P.day.isin(h)])
    e=(G.s/G.w).values; q=np.random.default_rng(5).integers(len(e),size=(20000,len(e))); print('   every day the same %+.3f (%+.3f to %+.3f)'%(e.mean(),*np.percentile(e[q].mean(1),[2.5,97.5])))
    D_=(P.ka-P.kb).abs()>2*np.hypot(P.ea,P.eb); print('   rates differ',D_.sum(),'of',len(P)); X=P[a>=90].assign(v=P.za*P.zb); 
    if len(X): line('plain product 90 up',X)
    return P,T
def frame(T,M):
    M=M.copy(); M['b']=np.nan
    for dep in M.recording.str[:7].unique():
        m=M[M.recording.str[:7]==dep]; X=T.merge(m,on=['recording','second'],suffixes=('','_m')); best=(-1,)
        for mir in (1,-1):
            h=np.histogram(wrap(X.bearing-mir*X.bearing_m),np.arange(-180,181,1))[0]; s=np.convolve(np.r_[h[-3:],h,h[:3]],np.ones(5),'same')[3:-3]; k=s.argmax()
            if s[k]>best[0]: best=(s[k],mir,k-179.5)
        _,mir,rot=best; e=wrap(X.bearing-mir*X.bearing_m-rot); rot+=np.median(e[np.abs(e)<4]); print('frame',dep,mir,round(rot,1)); M.loc[m.index,'b']=wrap(mir*m.bearing+rot)
    return M
def match(T,M,P):
    M=frame(T,M); key=set(zip(P.rec,P.a))|set(zip(P.rec,P.b)); R={}; kd=[]; G=dict(list(M.groupby('recording')))
    for (r,w),g in T.groupby(['recording','whale']):
        if (r,w) not in key: continue
        c=[]
        for k,h in (G[r].groupby('whale') if r in G else []):
            j=g.merge(h,on='second',suffixes=('','_m')); 
            if len(j)<3: continue
            d=np.median(wrap(j.bearing-j.b)); md=np.median(np.abs(wrap(j.bearing-j.b)))
            if md<=6: c.append((len(j)*(1 if md<=3 else .5),-md,k,d,j))
        if c:
            _,_,k,d,j=max(c,key=lambda q:q[:2]); R[(r,w)]=(k,d)
            if len(j)>=4: x=fit(j.second.values.astype(float),j.bearing.values); y=fit(j.second.values.astype(float),j.b.values); kd.append((x[0],x[1],y[0],y[1]))
    kd=np.array(kd); cl=(np.abs(kd[:,0])>3*kd[:,1])&(np.abs(kd[:,2])>3*kd[:,3]); print(f'scored whales {len(key)} found {len(R)} within 3 deg {sum(abs(v[1])<3 for v in R.values())}; drift same sign {(np.sign(kd[cl,0])==np.sign(kd[cl,2])).sum()} of {cl.sum()}, r {np.corrcoef(kd[:,0],kd[:,2])[0,1]:.3f} n {len(kd)}'); return R
if __name__=='__main__':
    H=pd.read_csv(D+'data/theirs/far-first-test.csv.gz'); H=H[(H.tilt==0)&H.station_day.str.startswith('hat')]
    PH,H=report('page',H); pin=set(PH.day)
    for n,f in (('planned','out/first/h-tracks.csv.gz'),('stricter','out/second/s-tracks.csv.gz')):
        P,T=report(n,pd.read_csv(D+f),pin); R=match(H,T,PH); ix={(r,min(a,b),max(a,b)):i for i,r,a,b in zip(P.index,P.rec,P.a,P.b)}; I=set(); ok=[]
        for r in PH.itertuples():
            a,b=R.get((r.rec,r.a)),R.get((r.rec,r.b)); i=ix.get((r.rec,min(a[0],b[0]),max(a[0],b[0]))) if a and b else None; ok.append(i is not None); I|={i}-{None}
        line('common, our bearings',P.loc[sorted(I)],True); line('common, theirs',PH[ok]); line('only ours',P.drop(index=sorted(I))); P.to_csv(D+f'critic/pairs-{n}.csv',index=False)
