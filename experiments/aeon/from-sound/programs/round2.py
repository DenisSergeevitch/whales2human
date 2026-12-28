"""numbers for the repaired post. after an outside review, so exploratory where the plan is not quoted. usage: round2.py"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
print('== 1 plan rows')
def rep(f,n): k=f[(f.drift.abs()>3*f.drift_se)&(f.drift_m.abs()>3*f.se_m)]; print(f'{n}: found {int(f.found.sum())} of {len(f)}, within 3 deg {int((f.off.abs()<3).sum())} of {int(f.found.sum())}, drift r {f[f.found][["drift","drift_m"]].clip(-20,20).corr().iloc[0,1]:.3f}, same sign {int((np.sign(k.drift)==np.sign(k.drift_m)).sum())} of {len(k)}')
X['inpair']=[(r,w) in inpair for r,w in zip(X.recording,X.whale)]; rep(X,'all sampled whales'); rep(X[X.inpair],'whales of table pairs'); print('  whales of table pairs, one track for one whale:',sum(k in uni for k in inpair),'of',len(inpair))
for d,g in X.groupby('deployment'): rep(g,'  '+d)
print('== 2 both matchings: score with and without the pairs the table lacks')
W=X[X.found]; mp={(r.recording,int(r.mine)):r.whale for r in W.itertuples()}; sh=np.array([(r,frozenset((mp.get((r,a)),mp.get((r,b))))) in tp for r,a,b in zip(PM1.recording,PM1.a,PM1.b)])
print('the planned comparison, a shared pair marked as in after.py (a track that stands for two whales counts for one of them)')
for w in ('Thu','Mon'): show(PM1[sh],'  pairs the table has too',w); show(PM1[~sh],'  pairs the table lacks',w); show(PM1,'  all my pairs',w)
nt=len(set(zip(M.recording,M.whale)))
for n,mp in (('first matching (a track may stand for several whales)',first),('one track for one whale',uni)):
    bk={}
    for (r,w),m in mp.items(): bk.setdefault((r,m),[]).append(w)
    sh=np.array([any((r,frozenset((x,y))) in tp for x in bk.get((r,a),[]) for y in bk.get((r,b),[])) for r,a,b in zip(PM1.recording,PM1.a,PM1.b)]); kn=np.array([((r,a) in bk)+((r,b) in bk) for r,a,b in zip(PM1.recording,PM1.a,PM1.b)]); print(n,': whales with a track',len(mp),', tracks with a whale',len(bk),', tracks without',nt-len(bk))
    show(PM1[sh],'  pairs the table has too'); show(PM1[~sh],'  pairs the table lacks'); show(PM1,'  all my pairs'); show(PM1[kn<2],'  pairs with a track without a partner'); print('  of the lacking pairs, both tracks with a partner:',int(((kn==2)&~sh).sum()))
print('== 5 one change at a time, on the same pairs')
inv={}
for (r,w),m in uni.items(): inv[(r,m)]=w
j=M.assign(tw=[inv.get((r,w)) for r,w in zip(M.recording,M.whale)]).dropna(subset=['tw']); j['tw']=j.tw.astype(int); s=j.merge(T[['recording','whale','second','bearing']].rename(columns={'whale':'tw','bearing':'tb'}),on=['recording','tw','second'])
a=course.pairs(s.assign(whale=s.tw,bearing=s.tb)); b=course.pairs(s.assign(whale=s.tw,bearing=s.b)); c=course.pairs(j.assign(whale=j.tw,bearing=j.b)); full=course.pairs(T)
K=lambda P:pd.MultiIndex.from_arrays([P.recording,[f'{min(x,y)}-{max(x,y)}' for x,y in zip(P.a,P.b)]]); G=[P[P.recording.isin(g1)].assign(k=K(P[P.recording.isin(g1)])).set_index('k') for P in (full,a,b,c)]; both=G[0].index
for q in G[1:]: both=both.intersection(q.index)
def joint(L,w,B=4000,seed=1):
    """scores of several sets of pairs on weeks drawn together; differences of neighbours"""
    u=np.unique(np.concatenate([WK[w](P.recording).values for P in L])); m=[]
    for P in L: i=np.searchsorted(u,WK[w](P.recording).values); m.append(np.c_[np.bincount(i,P.v,len(u)),np.bincount(i,P.v.abs(),len(u))])
    i=np.random.default_rng(seed).integers(len(u),size=(B,len(u))); return [(x[i,0].sum(1)/x[i,1].sum(1)) for x in m]
L=[G[0].loc[both].reset_index(drop=True),G[1].loc[both].reset_index(drop=True),G[2].loc[both].reset_index(drop=True),G[3].loc[both].reset_index(drop=True)]
two=PM1[[((r,x) in inv) and ((r,y) in inv) for r,x,y in zip(PM1.recording,PM1.a,PM1.b)]]; L=[PT]+L+[two,PM1]; N=['your table, all its pairs','your table, only the pairs of the next lines','... and only the half minutes in which my track is there too','... with my directions','... with my whole tracks','and my other pairs of two of your whales','and my pairs with a track that has no partner']
for w in ('Thu','Mon'):
    q=joint(L,w)
    for k,(n,P) in enumerate(zip(N,L)): print(f'[{w}] {n}: {val(P):+.4f}, {len(P)} pairs'+('' if not k else f'; change {val(P)-val(L[k-1]):+.4f} ({np.nanpercentile(q[k]-q[k-1],2.5):+.4f} to {np.nanpercentile(q[k]-q[k-1],97.5):+.4f})'))
print('== 6 shortest track'); n=M.groupby(['recording','whale']).size(); print('tracks by number of steps',n.value_counts().sort_index().head(4).to_dict()); k=set(n[n>=5].index); show(course.pairs(M[[x in k for x in zip(M.recording,M.whale)]]).query('recording in @g1'),'five steps or more')
print('== 7 Wilkinson Basin'); w=X[X.deployment.str.contains('AMAR504')]; print('clear drifts in the table, plain error',int((w.drift.abs()>3*w.drift_se).sum()),'of',len(w))
c2=0
for (r,k),h in T[T.recording.str.startswith('AMAR504')].groupby(['recording','whale']): h=h.sort_values('second'); t=(h.second.values-h.second.mean())/60; y=np.degrees(np.unwrap(np.radians(h.bearing))); s_=(t*y).sum()/(t@t); rr=y-y.mean()-s_*t; c2+=abs(s_)>3*np.sqrt(2*max((rr@rr)/(len(t)-2),.05**2)/(t@t))
print('  error as in far.py',c2); q=PM1[PM1.recording.str.startswith('AMAR504')]; bk=set((r,m) for (r,_),m in first.items()); fr={}
for (r,w_),m in first.items(): fr.setdefault((r,m),[]).append(w_)
sh=[any((r,frozenset((x,y))) in tp for x in fr.get((r,a_),[]) for y in fr.get((r,b_),[])) for r,a_,b_ in zip(q.recording,q.a,q.b)]; print('  my pairs there: %d, %+.4f; the pairs that the table has too: %d, %+.4f'%(len(q),val(q),sum(sh),val(q[sh]))); t4=PT[PT.recording.str.startswith('AMAR504')]; print('  table: %d, %+.4f'%(len(t4),val(t4)))
print('== 8 the season 2024-25, 85 km inside, both weeks')
for w in ('Mon','Thu'):
    for n,D in (('table',PT),)+tuple((f,course.pairs(load(f+'.csv'))) for f in ('mine','strict3','strict6','loose3','strict3-faint','first-loud')): D=D[D.recording.isin(g1)]; show(D[D.recording.map(dep)=='aeon2-ecs-AMAR507'],'  '+n,w); 
print('== 9 all places, both weeks')
for w in ('Mon','Thu'):
    for n,D in (('table',PT),)+tuple((f,course.pairs(load(f+'.csv'))) for f in ('mine','strict3','strict6','loose3','strict3-faint','first-loud')): show(D[D.recording.isin(g1)],'  '+n,w)
print('== 10 one rule at a time, weeks drawn together')
R={f:(lambda Q:Q[Q.recording.isin(g1)])(course.pairs(load(f+'.csv'))) for f in ('mine','strict3','strict6','loose3','strict3-faint','first-loud')}
for a_,b_,n in (('strict3','strict6','later run, a track may move 6 degrees from step to step and not 3'),('strict3','loose3','later run, my rule for steady and not theirs'),('strict3','strict3-faint','later run without the loudness limit'),('mine','first-loud','first run with the loudness limit'),('mine','strict3','first run to later run, all rules together')):
    for w in ('Thu','Mon'): q=joint([R[a_],R[b_]],w); print(f'[{w}] {n}: {val(R[a_]):+.4f} to {val(R[b_]):+.4f}, change {val(R[b_])-val(R[a_]):+.4f} ({np.nanpercentile(q[1]-q[0],2.5):+.4f} to {np.nanpercentile(q[1]-q[0],97.5):+.4f})')
print('== 11 the whole gap, another order of the steps, and the first run by place')
p217=L[1]; no=PM1[[not(((r,x) in inv) and ((r,y) in inv)) for r,x,y in zip(PM1.recording,PM1.a,PM1.b)]]; p2=pd.concat([p217,no],ignore_index=True)
for w in ('Thu','Mon'):
    for n,a_,b_ in (('whole gap, your table to my first run',PT,PM1),('the 283 pairs with a track without a partner added first, to your 217 pairs',p217,p2)):
        q=joint([a_,b_],w); print(f'[{w}] {n}: {val(a_):+.4f} to {val(b_):+.4f}, change {val(b_)-val(a_):+.4f} ({np.nanpercentile(q[1]-q[0],2.5):+.4f} to {np.nanpercentile(q[1]-q[0],97.5):+.4f})')
    for d,g in PM1.groupby(PM1.recording.map(dep)): show(g,'  first run, '+d,w)
z=X[X.found&(X.deployment=='aeon2-ecs-AMAR507')]; R3=[]
for r,w_,m in zip(z.recording,z.whale,z.mine.astype(int)):
    a_=T[(T.recording==r)&(T.whale==w_)].set_index('second').bearing; b_=M[(M.recording==r)&(M.whale==m)].set_index('second').b; c=a_.index.intersection(b_.index).sort_values(); R3.append(course.drift(c.values.astype(float),a_[c].values)[:2]+course.drift(c.values.astype(float),b_[c].values)[:2])
R3=np.array(R3,float); k=(np.abs(R3[:,0])>3*R3[:,1])&(np.abs(R3[:,2])>3*R3[:,3]); print('2024-25, drifts on the half minutes that both tracks have: r %.3f, same sign %d of %d'%(np.corrcoef(np.clip(R3[:,0],-20,20),np.clip(R3[:,2],-20,20))[0,1],(np.sign(R3[k,0])==np.sign(R3[k,2])).sum(),k.sum()))
g_=M.sort_values('second').groupby(['recording','whale']).second.agg(lambda s:s.diff().max()>30); print('first tracks with a missing half minute',int(g_.sum()),'of',len(g_))
print('== 12 the gap in two parts: the same 217 pairs by the table and by my whole tracks, and my further pairs')
mine217=L[4]; key=lambda P:set((r,min(x,y),max(x,y)) for r,x,y in zip(P.recording,P.a,P.b)); back={(r,w):m for (r,w),m in uni.items()}; s217=set((r,)+tuple(sorted((back[(r,x)],back[(r,y)]))) for r,x,y in zip(mine217.recording,mine217.a,mine217.b))
rest=PM1[[(r,min(x,y),max(x,y)) not in s217 for r,x,y in zip(PM1.recording,PM1.a,PM1.b)]]; print('further pairs',len(rest),', alone %+.4f'%val(rest))
for w in ('Thu','Mon'):
    for n,a_,b_ in (('the 217 pairs, your tracks to mine',p217,mine217),('my 314 further pairs added to my 217',mine217,pd.concat([mine217,rest],ignore_index=True)),('my 314 further pairs added to your 217',p217,pd.concat([p217,rest],ignore_index=True))):
        q=joint([a_,b_],w); print(f'[{w}] {n}: {val(a_):+.4f} to {val(b_):+.4f}, change {val(b_)-val(a_):+.4f} ({np.nanpercentile(q[1]-q[0],2.5):+.4f} to {np.nanpercentile(q[1]-q[0],97.5):+.4f})')
