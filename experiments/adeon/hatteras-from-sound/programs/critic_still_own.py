"""critic: is the still source of 3 October an outside source, or something that turns with the recorder (own sound)? Every AMAR381 recording, high band; own flow code of oct3.py. And the noise slope at 30 deg or more in recordings that carry the score"""
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): from oct3 import *
R=[]
for r in sorted(allr):
    N=np.load(D+f'data/clk/{r}.noise.npy'); t=(np.arange(len(N))+.5)*30
    for n,(lo,hi) in dict(low=(40,150),mid=(150,400),high=(400,900)).items():
        o=dirn(N,J[r[:7]],lo,hi); k=o[:,1]>.4
        if k.sum()>=8: m=fit(t[k],o[k,0]); R.append((r,n,round(float(wrap(m[2])),1),round(m[0],3),round(m[1],3),round(float(np.median(o[k,1])),2)))
R=pd.DataFrame(R,columns='recording band dir drift err strength'.split()); R.to_csv(D+'critic/noise_own.csv',index=False)
h=R[(R.band=='high')&R.recording.str.startswith('AMAR381')]; q=h[(h.err<.2)&(h.drift.abs()<.15)]; print('high band, still (|drift|<0.15, err<0.2):'); print(q.to_string())
P=pd.read_csv(D+'critic/pairs-planned.csv'); P['w']=P.v.abs(); X=[]
for rec,g in P.groupby('rec'):
    T1=T[T.recording==rec]; use=set(g.a)|set(g.b); lo,hi=g.lo.min(),g.hi.max(); K=[]
    N=np.load(D+f'data/clk/{rec}.noise.npy'); t=(np.arange(len(N))+.5)*30
    for w in use:
        h=T1[(T1.whale==w)&(T1.second>=lo)&(T1.second<=hi)].sort_values('second')
        if len(h)>=4: a=fit(h.second.values.astype(float),h.bearing.values); K.append((a[0],a[1],a[2]))
    K=np.array(K); ww=1/(K[:,1]**2+.09); kw=(K[:,0]*ww).sum()/ww.sum(); best=None
    for n,(a,b) in dict(low=(40,150),mid=(150,400),high=(400,900)).items():
        o=dirn(N,J[rec[:7]],a,b); k=(o[:,1]>.4)&(t>=lo)&(t<=hi)
        if k.sum()<4: continue
        m=fit(t[k],o[k,0]); off=np.abs(wrap(K[:,2]-m[2])).min()
        if m[1]<.5 and off>=30 and (best is None or m[1]<best[1]): best=(m[0],m[1],n,off)
    if best: X.append((rec,'hat'+rec[8:16],g.w.sum(),kw,best[0],best[1],best[2],best[3]))
X=pd.DataFrame(X,columns='rec day weight whales noise err band off'.split()); print(X.sort_values('weight',ascending=False).round(2).to_string())
def lad(x,y): c=np.arange(-3,3.01,.05); return c[np.argmin([np.abs(y-k*x-np.median(y-k*x)).sum() for k in c])]
u=X.day.unique(); r=np.random.default_rng(2); G={d:X[X.day==d] for d in u}; b=[]
for _ in range(2000): Z=pd.concat([G[d] for d in r.choice(u,len(u))]); b.append(lad(Z.whales.values,Z.noise.values))
print('pair recordings, noise 30 deg or more from their whales:',len(X),'on',len(u),'days, slope %+.2f (%+.2f to %+.2f)'%(lad(X.whales.values,X.noise.values),*np.percentile(b,[2.5,97.5])))
A=pd.concat([pd.read_csv(f) for f in sorted(glob.glob(D+'out/first/h-na-?.csv'))]); B=A[(A.en<.5)&(A.ew<.4)&(A.off>=30)].sort_values('en').drop_duplicates('recording'); 
heavy={'hat20181003','hat20181004','hat20181005','hat20180628','hat20180630'}; has=set(P.rec)
for n,m in (('all',B.kw==B.kw),('five heaviest days',B.day.isin(heavy)),('recordings with a pair',B.recording.isin(has)),('recordings without a pair',~B.recording.isin(has))): b=B[m]; print('any recording, noise 30+ off:',n,len(b),'slope %+.2f'%lad(b.kw.values,b.kn.values))
