import io,contextlib,sys; sys.path.insert(0,'$ROOT/leads/2969/critic')
with contextlib.redirect_stdout(io.StringIO()): from oct3 import *
import score_own as so
# 1 pairs with and without a track that lies on low noise (40-150, 150-400 Hz), own flow code
for nm,f in (('planned','out/first/h-tracks.csv.gz'),('stricter','out/second/s-tracks.csv.gz')):
    X=pd.read_csv(D+f); X=X[X.station_day!='hat20180707']; on=set(); n=0
    for r,g in X.groupby('recording'):
        N=np.load(D+f'data/clk/{r}.noise.npy'); t=(np.arange(len(N))+.5)*30; O=[dirn(N,J[r[:7]],*b) for b in ((40,150),(150,400))]
        for w,h in g.sort_values('second').groupby('whale'):
            s=h.second.values.astype(float); b=np.degrees(np.unwrap(np.radians(h.bearing))); has=False
            for o in O:
                k=(t>=s[0])&(t<=s[-1])&(o[:,1]>.4)
                if k.sum()>=4:
                    has=True
                    if np.median(np.abs(wrap(o[k,0]-np.interp(t[k],s,b))))<15: on.add((r,w))
            n+=has
    P=so.mkpairs(X); m=np.array([(r,a) in on or (r,b) in on for r,a,b in zip(P.rec,P.a,P.b)]); print(nm,'tracks with a noise direction',n,'within 15 deg',len(on)); so.line('without a track on noise',P[~m]); so.line('with one',P[m])
# 2 the page's widening rule, own writing, nine seeds, 4000 worlds, 2000 draws, median
def factor(w,seed):
    r=np.random.default_rng(seed); K=np.random.default_rng(100+seed).multinomial(len(w),np.ones(len(w))/len(w),size=2000)*w; K=K/np.maximum(K.sum(1,keepdims=True),1e-12); F=[]
    for own in (1,.5,0):
        for sk in (0,1):
            e=r.normal(size=(4000,len(w))); 
            if sk: e=(e*(.4*e+np.sqrt(.84)*r.normal(size=e.shape))-.4)/np.sqrt(1.16)
            e=e*np.sqrt(own+(1-own)*np.minimum(w.mean()/w,100)); m=e@w/w.sum(); lo,hi=np.percentile(e@K.T,[2.5,97.5],1); F.append(np.quantile(np.where(m>0,m/np.maximum(m-lo,1e-12),m/np.minimum(m-hi,-1e-12)),.95))
    return max(F)
H=pd.read_csv(D+'data/theirs/far-first-test.csv.gz'); H=H[(H.tilt==0)&H.station_day.str.startswith('hat')]
SA=pd.read_csv(D+'critic/tracks-swap-A.csv'); SB=pd.read_csv(D+'critic/tracks-swap-B.csv')
for nm,P in (('page HAT',so.mkpairs(H)),('planned',pd.read_csv(D+'critic/pairs-planned.csv')),('stricter',pd.read_csv(D+'critic/pairs-stricter.csv')),('swap A',so.mkpairs(SA)),('swap B',so.mkpairs(SB))):
    G=so.daysum(P); s=G.s.sum()/G.w.sum(); lo,hi=so.boot(G); F=[factor(G.w.values,k) for k in range(5,14)]; f=np.median(F); print(f'{nm}: x{f:.2f} ({min(F):.2f}-{max(F):.2f}) -> {s-f*(s-lo):+.3f} to {s+f*(hi-s):+.3f}; low end over seeds {s-max(F)*(s-lo):+.3f} to {s-min(F)*(s-lo):+.3f}',flush=True)
# 3 how often does the high band point to -40..-30 at AMAR381, by day
Q=pd.read_csv(D+'critic/noise_own.csv'); q=Q[(Q.band=='high')&Q.recording.str.startswith('AMAR381')&(Q.err<.5)]; z=q[(q.dir>-40)&(q.dir<-28)]; print('AMAR381 high band with a direction',len(q),'; at -40 to -28:',len(z),z.recording.str[8:16].value_counts().to_dict())
def lad(x,y): c=np.arange(-3,3.01,.05); return c[np.argmin([np.abs(y-k*x-np.median(y-k*x)).sum() for k in c])]
A=pd.concat([pd.read_csv(f) for f in sorted(glob.glob(D+'out/first/h-na-?.csv'))]); B=A[(A.en<.5)&(A.ew<.4)&(A.off>=30)].sort_values('en').drop_duplicates('recording'); has=set(pd.read_csv(D+'critic/pairs-planned.csv').rec)
for nm,b in (('with a pair',B[B.recording.isin(has)]),('without a pair',B[~B.recording.isin(has)])):
    u=b.day.unique(); r=np.random.default_rng(1); G={d:b[b.day==d] for d in u}; q=[(lambda Z:lad(Z.kw.values,Z.kn.values))(pd.concat([G[d] for d in r.choice(u,len(u))])) for _ in range(1000)]; print('noise 30+ off, recordings',nm,len(b),len(u),'days slope %+.2f (%+.2f to %+.2f)'%(lad(b.kw.values,b.kn.values),*np.percentile(q,[2.5,97.5])))
