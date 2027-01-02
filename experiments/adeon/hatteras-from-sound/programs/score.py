"""everything that is scored from our own tracks, before the page's table is opened. usage: score.py stem [part]   parts: main turn twice"""
import sys,os,itertools,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,pandas as pd,chain,widen,turning,twins
from chain import turn
DEV='hat20180707'
def value(P): return P.v.sum()/P.v.abs().sum() if len(P) and P.v.abs().sum()>0 else np.nan
def days(P): return P.groupby('day').v.agg(s='sum',w=lambda x:x.abs().sum())
def drawn(G,n=10000,seed=1): i=np.random.default_rng(seed).integers(len(G),size=(n,len(G))); s,w=G.s.values,G.w.values; q=s[i].sum(1)/np.maximum(w[i].sum(1),1e-12); return np.percentile(q,[2.5,97.5])
def signs(G):
    """share of all sign patterns of the day sums at least as far from 0, two-sided; all of them up to 20 days, else 400,000 at random"""
    s=G.s.values; n=len(s); t=abs(s.sum())-1e-9
    if n<=20:
        x=np.zeros(1)
        for a in s: x=np.concatenate([x+a,x-a])
        return float(np.mean(np.abs(x)>=t))
    r=np.random.default_rng(3); return float(np.mean([np.mean(np.abs(r.choice([-1.,1.],size=(20000,n))@s)>=t) for _ in range(20)]))
def strangers(T,P,n=2000,seed=2):
    """one whale of each pair, the side by chance, is replaced by a whale the same recorder heard on another day within 20 degrees of its bearing"""
    W=[]
    for (r,d,w),g in T.sort_values('second').groupby(['recording','station_day','whale']):
        if len(g)<4: continue
        k,e,m,_=chain.drift(g.second.values.astype(float),g.bearing.values); W.append((r[:7],d,float(turn(m)),np.clip(k/e,-3,3)))
    W=pd.DataFrame(W,columns='dep day b z'.split()); C=[]
    for r in P.itertuples(): f=lambda b:np.flatnonzero((W.dep==r.recording[:7])&(W.day!=r.day)&(np.abs(turn(W.b-b))<=20)); C.append((f(r.ba),f(r.bb)))
    ok=np.array([len(a)>0 and len(b)>0 for a,b in C]); Q=P[ok].reset_index(drop=True); C=[c for c,k in zip(C,ok) if k]; real=value(Q); rng=np.random.default_rng(seed); z,b=W.z.values,W.b.values; X=[]
    for _ in range(n):
        side=rng.integers(2,size=len(Q)); p=np.array([rng.choice(C[i][k]) for i,k in enumerate(side)]); keep=np.where(side==0,Q.zb,Q.za); kb=np.where(side==0,Q.bb,Q.ba); v=np.cos(np.radians(b[p]-kb))*z[p]*keep; X.append(v.sum()/np.abs(v).sum())
    return dict(real=real,middle=float(np.mean(X)),top=float(np.quantile(X,.95)),p=(1+np.sum(np.array(X)>=real))/(n+1),pairs=int(ok.sum()))
def line(name,P,wide=False):
    if not len(P): print(f'{name:<46} no pair'); return
    G=days(P); lo,hi=drawn(G); s=value(P); t=f'{name:<46}{s:+.3f} ({lo:+.3f} to {hi:+.3f}) {len(P)} pairs, {len(G)} days, {(G.s>0).sum()} above 0, worth {G.w.sum()**2/(G.w**2).sum():.1f}; signs p {signs(G):.4f}'
    if wide: f=widen.factor(G.w.values); t+=f'; widened x{f:.2f} ({s-f*(s-lo):+.3f} to {s+f*(hi-s):+.3f})'
    print(t,flush=True)
def report(T,P):
    line('all our pairs',P,True); q=strangers(T,P); print('  whales of other days instead:',{k:round(v,4) for k,v in q.items()})
    for d,g in P.groupby(P.recording.str[:7]): line('  '+d,g,True)
    F=pd.read_csv('data/list/hat-order.csv').drop_duplicates('recording'); pin=set(F[F.set.eq('A')&F.sha256.notna()].station_day); line("  the page's 13 days",P[P.day.isin(pin)],True); line('  other days',P[~P.day.isin(pin)])
    a=P.apart.abs()
    for n,m in (('12 to 20 degrees apart',a<20),('20 degrees or more',a>=20),('20 to 30',(a>=20)&(a<30)),('30 degrees or more',a>=30),('same side (under 90)',a<90),('across (90 or more)',a>=90)): line('  '+n,P[m],n=='20 degrees or more')
    G=days(P); G2=G.drop(G.w.nlargest(2).index); line('  without the two heaviest days',P[P.day.isin(G2.index)]); E=(G.s/G.w); i=np.random.default_rng(1).integers(len(E),size=(10000,len(E))); print('  every day the same: %+.3f (%+.3f to %+.3f)'%(E.mean(),*np.percentile(E.values[i].mean(1),[2.5,97.5])))
def turned(T,P,J):
    """a turning recorder or a steady error of all directions"""
    a=P.apart.abs(); y=P.assign(v=P.za*P.zb); line('plain product, same side',y[a<90]); line('plain product, across',y[a>=90]); D=(P.ka-P.kb).abs(); e=np.hypot(P.ea,P.eb); print(f'rates differ by more than two errors in {(D>2*e).sum()} of {len(P)} pairs (5% by chance)')
    lo=np.where(P.ka.abs()<P.kb.abs(),'a','b'); sm=np.where(lo=='a',P.ka.abs(),P.kb.abs()); se=np.where(lo=='a',P.ea,P.eb); bg=np.where(lo=='a',P.kb.abs(),P.ka.abs()); be=np.where(lo=='a',P.eb,P.ea); still=(sm+2*se<bg-2*be); sh=still&(sm+2*se<.5*(bg-2*be)); print(f'one whale surely slower than the other: {still.sum()} pairs; surely less than half as fast {sh.sum()}')
    w=P[P.both>=6]; print(f'rests about the lines go together: r {w.ruv.sum()/np.sqrt(w.ruu.sum()*w.rvv.sum()):+.3f} in {len(w)} pairs'); g=w.groupby('day')[['ruv','ruu','rvv']].sum(); i=np.random.default_rng(1).integers(len(g),size=(4000,len(g))); q=g.values[i].sum(1); print('   days drawn again: %+.3f to %+.3f'%tuple(np.percentile(q[:,0]/np.sqrt(q[:,1]*q[:,2]),[2.5,97.5])))
    R=[]
    for rec,g in P.groupby('recording'):
        j=J[rec[:7]]; N=np.load(f'data/clk/{rec}.noise.npy'); lo,hi=g.lo.min(),g.hi.max(); s=(np.arange(len(N))+.5)*30; k=(s>=lo)&(s<=hi)
        use=set(g.a)|set(g.b); W=[]
        for w,h in T[(T.recording==rec)&T.whale.isin(use)].sort_values('second').groupby('whale'):
            h=h[(h.second>=lo)&(h.second<=hi)]
            if len(h)>=4: c=chain.drift(h.second.values.astype(float),h.bearing.values); W.append((c[0],c[1]))
        W=np.array(W); ww=1/(W[:,1]**2+.3**2); wm=(W[:,0]*ww).sum()/ww.sum()
        for band,(a,b) in dict(low=(40,150),mid=(150,400),high=(400,900)).items():
            o=turning.flow(N,np.array(j['S']),np.array(j['up']),a,b); q=k&(o[:,2]>.4)
            if q.sum()<4: continue
            kk,ee,_,_=chain.drift(s[q],o[q,0]); R.append((rec,g.day.iloc[0],band,wm,kk,ee,float(np.median(o[q,2])),float(np.median(np.abs(o[q,1]))),int(q.sum())))
    R=pd.DataFrame(R,columns='recording day band whales noise error strength height windows'.split()); return R
def noise(R):
    """the drift of the noise against the common drift of the whales: slope 1 for a recorder that turns, 0 if it stands still. The best-measured band of each recording; the slope of least absolute distances, days drawn again"""
    B=R.sort_values('error').drop_duplicates('recording'); B=B[B.error<.5]; x,y=B.whales.values,B.noise.values; f=lambda x,y:(lambda c:c[np.argmin([np.abs(y-k*x-np.median(y-k*x)).sum() for k in c])])(np.arange(-3,3.01,.05)); d=B.day.values; u=np.unique(d); rng=np.random.default_rng(1); q=[]
    for _ in range(2000): i=np.concatenate([np.flatnonzero(d==k) for k in rng.choice(u,len(u))]); q.append(f(x[i],y[i]))
    lo,hi=np.percentile(q,[2.5,97.5]); print(f'noise between the clicks: {len(B)} recordings on {len(u)} days with a direction (error under 0.5 degrees a minute); slope on the drift of the whales {f(x,y):+.2f} ({lo:+.2f} to {hi:+.2f}); 1 = the recorder turns, 0 = it does not'); s=(B.whales.abs()>.4)&(B.noise.abs()+2*B.error<.5*B.whales.abs()); print(f'   noise surely moves less than half as fast as whales that move over 0.4 degrees a minute: {s.sum()} of {(B.whales.abs()>.4).sum()} recordings, on {B[s].day.nunique()} days'); return B
def twice(P,C):
    q=[twins.tie(C[f'{r.recording}|{r.a}'][:,0],C[f'{r.recording}|{r.b}'][:,0]) for r in P.itertuples()]; P=P.assign(share=[x[0] for x in q],moved=[x[1] for x in q],half=[x[2] for x in q],told=[twins.told(*x) for x in q]); print('one whale in two directions:',len(P),'pairs, told',P.told.value_counts().to_dict(),'; cannot be told',int(P.share.isna().sum())); line('  without the told ones',P[P.told=='']); return P
if __name__=='__main__':
    stem=sys.argv[1]; T=pd.read_csv(stem+'-tracks.csv.gz'); T=T[T.tilt=='main'] if T.tilt.dtype==object else T; T=T[T.station_day!=DEV]; P=chain.pairs(T); J=json.load(open(stem+'-array.json')); print(T.groupby(['recording','whale']).ngroups,'whales in',T.recording.nunique(),'recordings on',T.station_day.nunique(),'days')
    part=sys.argv[2] if len(sys.argv)>2 else 'main'
    if part=='main': P.to_csv(stem+'-pairs.csv',index=False); report(T,P)
    if part=='turn': R_=turned(T,P,J); R_.to_csv(stem+'-noise.csv',index=False); noise(R_)
    if part=='twice': twice(P,np.load(stem+'-trains.npz')).to_csv(stem+'-twice.csv',index=False)
