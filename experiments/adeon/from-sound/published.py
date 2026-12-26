"""the author's tables in the shape score.py reads, to check score.py on numbers already published"""
import os,re; import numpy as np,pandas as pd
REPO=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); HERE=os.path.exists(f'{REPO}/heading-pairs.csv')      # inside the project, or in our own folder
FILES=[f'{REPO}/{f}' for f in ('corrected/heading-windows.csv','heading-pairs.csv','corrected/vertical-minutes.csv')] if HERE else [f'../data/pub-{k}.csv' for k in ('windows','pairs','minutes')]
def load(win=FILES[0],pairs=FILES[1],mins=FILES[2]):
    W,P,M=pd.read_csv(win),pd.read_csv(pairs),pd.read_csv(mins); st=lambda r:pd.to_datetime(re.search(r'\d{8}T\d{6}',r)[0],format='%Y%m%dT%H%M%S'); D=[];Z=[]
    keys=sorted(set(W.recording)|set(P.recording)|set(M.recording)); w={k:g for k,g in W.groupby('recording')}; p={k:g for k,g in P.groupby('recording')}; m={k:g for k,g in M.groupby('recording')}
    for k in keys:
        a,b,c=w.get(k),p.get(k),m.get(k); n=1+max([int(a.whale.max()) if a is not None else 0,int(b[['whale_a','whale_b']].values.max()) if b is not None else 0,int(c.whale.max()) if c is not None else 0]); day=(a if a is not None else c).station_day.iloc[0] if (a is not None or c is not None) else None
        if day is None: continue
        nw=int((a.windows.iloc[0] if a is not None else 2*c.minutes.iloc[0])); X=[np.full((nw,5),np.nan) for _ in range(n)]; far=[np.nan]*n
        if a is not None:
            for r in a.itertuples(): X[r.whale][r.window]=r.speed,r.error,r.bearing,r.range,r.depth
        mm=[np.full(int(c.minutes.iloc[0]) if c is not None else nw//2,np.nan) for _ in range(n)]
        if c is not None:
            for r in c.itertuples(): mm[r.whale][r.minute]=r.depth; far[r.whale]=r.range
        A=np.zeros((n,n),bool)
        if b is not None: A[b.whale_a,b.whale_b]=A[b.whale_b,b.whale_a]=True
        D.append(dict(name=k,station=day[:3],day=day,hour=(st(k)-pd.Timestamp('2018-01-01')).total_seconds()/3600,W=X,far=far,apart=A)); Z.append(mm)
    return D,Z
if __name__=='__main__':
    import score; f=lambda o:'%+.3f (%+.3f, %+.3f)'%(o['value'],o['lo'],o['hi'])
    D,Z=load()
    for only in (None,'ble'):
        d=[(a,b) for a,b in zip(D,Z) if only is None or a['station']==only]; E,Y=zip(*d); print('recordings',len(E),only or 'all sites')
        for h in score.HOW: o=score.rank(E,h); print(f'  {h:26s} real {f(o["real"])} strangers {f(o["strangers"])} less {f(o["less"])} n {o["n"]} rec {o["recs"]} days {o["real"]["days"]} eff {o["real"]["eff"]:.1f} heavy {o["real"]["heavy"]} {o["real"]["top"]:.0%}')
        s=score.shared(E,mins=Y); print('  depth real',f(s['real']),'n',s['n'],'days',s['real']['days'],'range removed',f(s['free']),'| matched',f(s['matched']),'strangers',f(s['strangers']),'less',f(s['less']),s['nless'],s['less']['days'],{str(k):[float(np.round(x)) for x in v] for k,v in sorted(s['scale'].items())})
