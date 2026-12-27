"""How common is the glider's own ping (steady tone, 16 to 22 kHz) in each group of pieces? Reads pictures only. python -P ping.py"""
import numpy as np,pandas as pd,seg
R=[r for r in seg.shared() if r['src']=='glider'];hi=np.flatnonzero(seg.E[:-1]>=16000);o=[]
for r in R:
    X=np.asarray(r['X'][1],np.float32);Y=r['Y'];h=X[hi];low=X[(seg.E[:-1]>3000)&(seg.E[:-1]<14000)].max(0)
    b=(h.max(0)>=.8)&(h.max(0)>low+.3);d=np.diff(np.r_[0,b.astype(int),0]);a,e=np.flatnonzero(d==1),np.flatnonzero(d==-1);k=(e-a>=20)&(e-a<=80);a,e=a[k],e[k]   # .2 to .8 s, stands over everything lower
    w,q=(Y[0]==1).any(),(Y[1]==1).any();g=np.diff((a+e)/2)/100
    o.append(('both' if w and q else 'sperm whale' if w else 'dolphin' if q else 'unmarked',r['day'],len(a),(e-a).mean()/100 if len(a) else np.nan,np.median(g) if len(g) else np.nan,int(np.mean([hi[h[:,x:y].mean(1).argmax()] for x,y in zip(a,e)])) if len(a) else -1))
d=pd.DataFrame(o,columns='group day pings length gap band'.split());d.to_csv(seg.C/'ping.csv',index=False)
print(d.groupby('group').agg(pieces=('pings','size'),with_ping=('pings',lambda v:(v>0).mean()),with_3=('pings',lambda v:(v>=3).mean()),mean=('pings','mean'),length=('length','median'),gap=('gap','median')).round(2).to_string())
print('inside days that have both kinds, share of pieces with 3 or more');p=d[d.group.isin(['sperm whale','dolphin','unmarked'])].assign(y=lambda t:t.pings>=3).pivot_table(index='day',columns='group',values='y');print(p.dropna().mean().round(2).to_dict(),len(p.dropna()));print('by day, all groups',d.assign(y=d.pings>=3).groupby('day').y.mean().round(2).tolist());print('band kHz',(seg.E[d[d.band>=0].band.value_counts().index[:6]]/1000).round(1),d[d.band>=0].band.value_counts().tolist()[:6])
