"""score of the Gulf rebuild. usage: after.py mine.csv mine-match.csv"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,pandas as pd,course
M=pd.read_csv(sys.argv[1]); X=pd.read_csv(sys.argv[2]); F=pd.read_csv('sample.csv'); T=pd.read_csv('../../repo/experiments/aeon/inner-tracks.csv.gz'); T=T[(T.tilt==0)&T.recording.isin(F.recording)]
wk=lambda P:P.assign(week=(pd.to_datetime(P.recording.str.extract(r'(\d{8})')[0])-pd.Timestamp('1970-01-01')).dt.days//7)
M['station_day']=M.deployment+M.recording.str.extract(r'(\d{8})')[0]
def show(P,n):
    if len(P)<5: print(n,'only',len(P),'pairs'); return
    s=course.score(wk(P),unit='week'); print(f'{n}: {s[0]:+.3f} ({s[1]:+.3f} to {s[2]:+.3f}), {s[3]} pairs, {s[4]} weeks, same way {np.mean(P.v>0):.0%}')
G=set(F[F.group==F.group.iloc[0]].recording) if 'group' in F else None; print(F.groupby('group').size().to_dict() if 'group' in F else '')
pt=course.pairs(T); show(pt,'table, sampled recordings, all its pairs'); pm=course.pairs(M); show(pm,'my tracks alone, all recordings')
g1=set(pd.read_csv('pairs-table.csv').recording); show(pm[pm.recording.isin(g1)],'my tracks alone, the recordings of group 1'); show(pm[~pm.recording.isin(g1)],'my tracks alone, group 2')
W=X[X.found]; mp={(r.recording,int(r.mine)):r.whale for r in W.itertuples()}; bk={(r.recording,r.whale):int(r.mine) for r in W.itertuples()}
pm['ta']=[mp.get((r.recording,r.a)) for r in pm.itertuples()]; pm['tb']=[mp.get((r.recording,r.b)) for r in pm.itertuples()]; tp={(r.recording,frozenset((r.a,r.b))) for r in pt.itertuples()}
own=np.array([(r.recording,frozenset((r.ta,r.tb))) in tp for r in pm.itertuples()]); show(pm[own],'my tracks, pairs that the table has too'); show(pm[~own],'my tracks, pairs that the table lacks'); both=pm.ta.notna()&pm.tb.notna(); print('of the pairs the table lacks, both whales in the table:',int((both&~own).sum()),'; one whale new:',int((~both).sum()))
fnd=np.array([(r.recording,r.a) in bk and (r.recording,r.b) in bk for r in pt.itertuples()]); show(pt[fnd],'table, pairs whose two whales I found'); show(pt[~fnd],'table, pairs with a whale I did not find')
# strangers: one whale of each pair replaced by a whale of the same recorder, another day, bearing within 20 degrees
S=[]
for (dep,rec,w),h in M.groupby(['deployment','recording','whale']):
    h=h.sort_values('second'); s,e,m=course.drift(h.second.values,h.bearing.values); S.append((dep,rec,w,s,e,m%360))
S=pd.DataFrame(S,columns='dep rec w s e m'.split()); S['day']=S.rec.str.extract(r'(\d{8})')[0]; S['c']=np.clip(S.s/S.e.clip(1e-6),-3,3); ix={(r.rec,r.w):i for i,r in enumerate(S.itertuples())}; rng=np.random.default_rng(4)
Q=pm[pm.recording.isin(g1)]; pa=np.array([ix[(r.recording,r.a)] for r in Q.itertuples()]); pb=np.array([ix[(r.recording,r.b)] for r in Q.itertuples()]); swap=lambda i:np.where((S.dep.values==S.dep.values[i])&(S.day.values!=S.day.values[i])&(np.abs((S.m.values-S.m.values[i]+180)%360-180)<=20)&(S.rec.values!=S.rec.values[i]))[0]
cand=[(swap(a),swap(b)) for a,b in zip(pa,pb)]; ok=np.array([len(x)>0 or len(y)>0 for x,y in cand]); v=lambda a,b:np.cos(np.radians(S.m.values[a]-S.m.values[b]))*S.c.values[a]*S.c.values[b]; real=v(pa[ok],pb[ok]); obs=real.sum()/np.abs(real).sum(); dr=[]
for _ in range(2000):
    a,b=pa[ok].copy(),pb[ok].copy()
    for k,(x,y) in enumerate([c for c,o in zip(cand,ok) if o]):
        side=rng.random()<.5
        if (side and len(x)) or not len(y): a[k]=rng.choice(x)
        else: b[k]=rng.choice(y)
    q=v(a,b); dr.append(q.sum()/np.abs(q).sum())
dr=np.array(dr); print(f'strangers: whole tracks {obs:+.3f} on {ok.sum()} of {len(ok)} pairs; draws middle {np.median(dr):+.3f}, 95% {np.percentile(dr,2.5):+.3f} to {np.percentile(dr,97.5):+.3f}; mine beats {np.mean(obs>dr):.1%}')
pm.to_csv(sys.argv[1].replace('.csv','-pairs.csv'),index=False)
