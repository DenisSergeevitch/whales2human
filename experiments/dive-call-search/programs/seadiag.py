from seascan import *
import seascan;init();BK=seascan.BK;k,_=bank();d,C,S=tags();rg=np.random.default_rng(0)
# 2 marked calls: similarity at the marked start itself, call bank v decoy bank, by kind
c=pd.read_csv(H.parent/'dominica-remine/clean_calls.csv');F={os.path.basename(p):p for q,p in files() if q=='dominica'};o=[]
for f,g in c[c.file.isin(F)].groupby('file'):
    s=sf.info(F[f])
    if s.duration>400:continue
    x,sr=sf.read(F[f],dtype='float32',always_2d=True);E=np.ascontiguousarray(levels(x[:,0].copy(),sr),np.float32)
    for r in g.itertuples():
        t=np.array([float(v) for v in r.clicks_s.split()]);at=np.array([max(0,round((t[0]-1.3*WIN/32)/HOP)+j) for j in range(-3,4)],np.int64);sj=np.empty((7,2),np.float32);aj=np.empty((7,2),np.int32);Lj.scanj(ptr(E),N(len(E)),ptr(at),N(7),I(PER),I(KEEP),ptr(BK),I(2),I(462),ptr(sj),ptr(aj));m=sj.max(0);o.append((r.set,r.five,m[0],m[1]))
o=pd.DataFrame(o,columns=['set','five','call','decoy']);o['won']=o.call>o.decoy;print(o.groupby(['five','set']).agg(n=('won','size'),call=('call','median'),decoy=('decoy','median'),won=('won','mean')).round(2))

# 3 hits by gap evenness of the winning pattern: do even patterns alone make the Gulf and dolphin excess?
ev=np.array([np.diff(C[i]).std()/np.diff(C[i]).mean()<.25 for i in k]);D=pd.read_pickle(H/'sea_hits.pkl');D=D[D[['call','decoy']].max(axis=1)>=.55];D['won']=D.call>D.decoy;D['even']=ev[D.i];print('even patterns:',ev.sum(),'of',len(ev))
print(D.groupby('kind').agg(hits=('won','size'),won=('won','mean')).round(2).assign(even_share_of_wins=D[D.won].groupby('kind').even.mean().round(2)))
g=D[D.won&(D.kind=='gulf')];print('Gulf wins by day, busiest:',g.day.value_counts().head(8).to_dict(),'days',g.day.nunique())
g=D[D.kind=='gulf'];v=g.groupby('day').agg(w=('won','sum'),l=('won',lambda s:(~s).sum()));r=np.random.default_rng(0);b=[(lambda q:q.w.sum()/q.l.sum())(v.iloc[r.integers(0,len(v),len(v))]) for _ in range(2000)];print('Gulf wins/decoys',round(v.w.sum()/v.l.sum(),2),'days redrawn',np.quantile(b,[.025,.975]).round(2),'; without the 5 busiest days',(lambda q:round(q.w.sum()/q.l.sum(),2))(v.sort_values('w').iloc[:-5]))
