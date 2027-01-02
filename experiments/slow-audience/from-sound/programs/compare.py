"""the page's slow clicks and whale counts against mine. usage: compare.py prefix[,prefix] year[,year] [sets]"""
import sys,os,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,pandas as pd,sets
D=lambda a,b:np.abs((np.asarray(a,float)-np.asarray(b,float)+180)%360-180)
P=sys.argv[1].split(','); Y=[int(y) for y in sys.argv[2].split(',')]; A,B,C=[pd.concat([pd.read_csv(f'{p}-{n}.csv') for p in P],ignore_index=True) for n in ('rec','rows','whales')]
R,tb,ta=sets.tables(Y); BT=pd.concat([pd.read_csv(f'{sets.W}slow-listeners/{y}-bouts.csv') for y in Y]); BT=BT[BT.recording.isin(A.recording)].reset_index(drop=True); rec=lambda s:s.str.split('.').str[0]
TURN={}; B['b']=np.nan; C['b']=np.nan
for dep in sorted(set(rec(A.recording))):
    bt=BT[rec(BT.recording)==dep]; mb=B[rec(B.recording)==dep]; mc=C[rec(C.recording)==dep]; best=None
    pr=[(x,y) for r in A.recording[rec(A.recording)==dep] for x in ta.get(r,[]) for y in mc.bearing[mc.recording==r]]+[(x,y) for r,x in zip(bt.recording,bt.bearing) for y in mb.bearing[mb.recording==r]]; X,Z=np.array(pr).T
    for mir in (-1,1):
        for rot in range(-180,180):
            d=D(X,mir*Z+rot); s=np.where(d<8,1-d/8,0).sum()
            if best is None or s>best[0]: best=(s,mir,rot)
    d=(X-best[1]*Z-best[2]+180)%360-180; off=np.median(d[np.abs(d)<8])
    for q in (B,C): i=rec(q.recording)==dep; q.loc[i,'b']=(best[1]*q.bearing[i]+best[2]+off+180)%360-180
    TURN[dep]=(best[1],float(best[2]+off))
    print(dep,'turn: mirror %d %+.1f, pairs of bearings within 8 deg %d of %d'%(best[1],best[2]+off,(np.abs(d)<8).sum(),len(d)))
json.dump(TURN,open(P[0]+'-turn.json','w')); A=A.set_index('recording'); mine={r:g for r,g in B.groupby('recording')}; cnt={r:g.b.tolist() for r,g in C.groupby('recording')}
def hit(r,b,e,az,tol=8.):
    g=mine.get(r); 
    if g is None: return -1
    k=(D(g.b,az)<=tol)&(g.begin<e+10)&(g.end>b-10); return int(g.index[k][0]) if k.any() else -1
BT['mine']=[hit(*x) for x in zip(BT.recording,BT.begin,BT.end,BT.bearing)]; BT['others']=[sum(D(b,x)>90 for x in ta.get(r,[])) for r,b in zip(BT.recording,BT.bearing)]; f=BT.mine>=0; g=B.loc[BT.mine[f]]
print(f'listed rows {len(BT)}, found {f.sum()} ({f.mean():.0%}); gap within 10% {np.mean(np.abs(g.gap.values/BT.gap[f].values-1)<.1):.0%}; clicks middle ratio {np.median(g.n.values/BT.clicks[f].values):.2f}')
BT['mbegin']=[B.begin.get(i,np.nan) for i in BT.mine]; BT['mend']=[B.end.get(i,np.nan) for i in BT.mine]; BT.to_csv(P[0]+'-listed.csv',index=False)
print('found by number of others in the table',{f'{a}-{b}':f'{f[(BT.others>=a)&(BT.others<=b)].sum()}/{((BT.others>=a)&(BT.others<=b)).sum()}' for a,b in ((0,1),(2,2),(3,9))}); print('listed rows not found:'); print(BT[~f][['recording','begin','end','clicks','gap','scatter','bearing','snr','low','others']].to_string())
E=B[~B.index.isin(BT.mine[f])].copy(); E['listed']=E.recording.isin(tb); E['whales']=[len(ta.get(r,[])) for r in E.recording]; free=[r for r in A.index if r not in tb]; n=E[~E.listed].recording.nunique()
print(f'recordings without a listed row {len(free)}, with a row of mine {n} ({n/max(len(free),1):.0%}); chance rows in them {A.chance[free].sum():.1f}; extra rows in recordings with a listed one {E.listed.sum()}'); print(E[['recording','begin','end','n','gap','scatter','bearing','b','snr','low','listed','whales']].round(2).to_string())
j=pd.DataFrame([(r,len(ta.get(r,[])),len(cnt.get(r,[])),r in tb) for r in A.index],columns='recording table mine slow'.split()); print('whales a recording: table %.2f, mine %.2f, r %.2f, middle difference %+.0f'%(j.table.mean(),j.mine.mean(),j.table.corr(j.mine),(j.mine-j.table).median())); print(pd.crosstab(j.table.clip(upper=6),j.mine.clip(upper=8)))
T=[(r,b) for r in A.index for b in ta.get(r,[])]; fw=np.mean([any(D(cnt.get(r,[999]),b)<8) if cnt.get(r) else False for r,b in T]); fm=np.mean([any(D(ta[r],b)<8) if ta.get(r) else False for r in A.index for b in cnt.get(r,[])]); print(f'table whales with one of mine within 8 deg {fw:.0%} of {len(T)}; my whales with one of the table {fm:.0%} of {len(C)}')
j.to_csv(P[0]+'-counts.csv',index=False); B.to_csv(P[0]+'-rows-turned.csv',index=False); C.to_csv(P[0]+'-whales-turned.csv',index=False)
