"""the page's table of bearings against our tracks, HAT only. Written before the table was opened; it expects the columns recording, whale, second, bearing, tilt.
usage: compare.py stem table.csv.gz"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,pandas as pd,chain,score
from chain import turn
def frames(T,M):
    """one turn, perhaps mirrored, for each recorder: their axes are not ours"""
    M=M.copy(); M['b']=np.nan
    for dep,m in M.groupby(M.recording.str[:7]):
        X=T[T.recording.str.startswith(dep)].merge(m,on=['recording','second'],suffixes=('','_m')); best=None
        if not len(X): continue
        for mir in (1,-1):
            for rot in range(-180,180):
                s=np.clip(1-np.abs(turn(X.bearing-mir*X.bearing_m-rot))/6,0,1).sum()
                if best is None or s>best[0]: best=(s,mir,rot)
        _,mir,rot=best; e=turn(X.bearing-mir*X.bearing_m-rot); rot+=np.median(e[np.abs(e)<5]); M.loc[m.index,'b']=turn(mir*m.bearing+rot); print(f'{dep}: turned by {rot:.1f} degrees, mirror {mir}')
    return M
def match(T,M):
    R=[]; G=dict(list(M.groupby('recording')))
    for (rec,w),g in T.sort_values('second').groupby(['recording','whale']):
        o=dict(recording=rec,whale=w,windows=len(g),bearing=float(g.bearing.median()),found=False); c=[]
        for k,h in (G[rec].groupby('whale') if rec in G else []):
            j=g.merge(h,on='second',suffixes=('','_m')); d=turn(j.bearing-j.b)
            if len(j)>=3 and np.median(np.abs(d))<=6: c.append((len(j),-float(np.median(np.abs(d))),k,float(np.median(d)),j))
        if c:
            n,_,k,off,j=max(c,key=lambda q:(q[0]*(1 if -q[1]<=3 else .5),q[1])); o|=dict(found=True,mine=k,common=n,off=off)
            if n>=4: a=chain.drift(j.second.values.astype(float),j.bearing.values); b=chain.drift(j.second.values.astype(float),np.degrees(np.unwrap(np.radians(j.b.values)))); o|=dict(drift=a[0],e=a[1],drift_m=b[0],e_m=b[1])
        R.append(o)
    return pd.DataFrame(R)
def tell(X,name):
    f=X[X.found]; c=f.dropna(subset=['drift']); k=c[(c.drift.abs()>3*c.e)&(c.drift_m.abs()>3*c.e_m)]; print(f"{name}: {len(X)} whales, found {len(f)} ({len(f)/len(X):.0%}), within 3 degrees {(f.off.abs()<3).sum()} ({(f.off.abs()<3).sum()/len(X):.0%} of all); drift over the common windows: same sign {(np.sign(k.drift)==np.sign(k.drift_m)).sum()} of {len(k)} clear in both, r {np.corrcoef(c.drift,c.drift_m)[0,1]:.3f} ({len(c)} whales), rank r {c.drift.corr(c.drift_m,method='spearman'):.3f}")
if __name__=='__main__':
    stem,tab=sys.argv[1:3]; T=pd.read_csv(tab); T=T[(T.tilt==0)] if 'tilt' in T else T; F=pd.read_csv('data/list/hat-order.csv').drop_duplicates('recording'); T=T[T.recording.isin(F.recording)].copy(); T['station_day']=T.recording.map(chain.day_of); M=pd.read_csv(stem+'-tracks.csv.gz'); M=M[(M.station_day!=score.DEV)]; T=T[T.station_day!=score.DEV]
    PT=chain.pairs(T); print('the page\'s table in our score program:'); score.line('  HAT',PT,True); M=frames(T,M); X=match(T,M); key=set(zip(PT.recording,PT.a))|set(zip(PT.recording,PT.b)); X['scored']=[k in key for k in zip(X.recording,X.whale)]
    tell(X[X.scored],'whales of scored pairs'); [tell(g,'   '+d) for d,g in X[X.scored].groupby(X.recording.str[:7])]; tell(X,'all their whales'); X.to_csv(stem+'-match.csv',index=False)
    ch=[]
    for s in range(1,9):                                        # chance: their whales on another recording of the recorder
        mp={}
        for dep,h in F[F.recording.isin(M.recording)].groupby(F.recording.str[:7]): r=sorted(h.recording); mp|=dict(zip(r,np.roll(r,-s*7%len(r))))
        t=T[[k in key for k in zip(T.recording,T.whale)]].copy(); t['recording']=t.recording.map(mp); t=t[t.recording.notna()]; t['whale']=t.whale.astype(str)+'_'+t.station_day; x=match(t,M); ch.append((x.found.mean(),(x.off.abs()<3).sum()/len(x)))
    print('chance, 8 other recordings each: found %.0f%%, within 3 degrees %.0f%%'%tuple(100*np.mean(ch,0)))
    W={(r.recording,r.whale):r.mine for r in X[X.found].itertuples()}; ME=chain.pairs(M); ix={(r,min(a,b),max(a,b)):i for i,(r,a,b) in enumerate(zip(ME.recording,ME.a,ME.b))}; I=[]; OK=[]
    for r in PT.itertuples():
        a,b=W.get((r.recording,r.a)),W.get((r.recording,r.b)); i=None if a is None or b is None or a==b else ix.get((r.recording,min(a,b),max(a,b))); OK.append(i is not None); I+=[i] if i is not None else []
    CP=ME.iloc[sorted(set(I))]; print('their pairs',len(PT),', also pairs of ours',sum(OK)); score.line('ours, the common pairs',CP,True); score.line('theirs, the common pairs',PT[OK],True); n=ME.drop(index=sorted(set(I))); score.line('ours, pairs they do not have',n); got=set(zip(X[X.found].recording,X[X.found].mine)); print('our whales',M.groupby(['recording','whale']).ngroups,'without a partner in their table',M.groupby(['recording','whale']).ngroups-len(got)); CP.to_csv(stem+'-common.csv',index=False); PT.assign(also=OK).to_csv(stem+'-theirs.csv',index=False)
