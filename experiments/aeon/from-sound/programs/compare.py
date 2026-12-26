"""the page's bearing table against my tracks. usage: compare.py mine.csv table.csv.gz files.csv [score]"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,pandas as pd,course
D=lambda a,b:(np.asarray(a,float)-np.asarray(b,float)+180)%360-180
M=pd.read_csv(sys.argv[1]); F=pd.read_csv(sys.argv[3]); T=pd.read_csv(sys.argv[2]); T=T[(T.tilt==0)&T.recording.isin(F.recording)] if 'tilt' in T else T[T.recording.isin(F.recording)]; T=T.copy(); dep=F.set_index('recording').deployment; T['deployment']=T.recording.map(dep)
def line(g,sec='second',b='bearing'):
    x=g[sec].values; y=np.unwrap(np.radians(g[b].values)); p=np.polyfit(x-x.mean(),y,1); r=y-np.polyval(p,x-x.mean()); return np.degrees(p[0])*60,np.degrees(np.sqrt((r**2).sum()/max(len(x)-2,1)/((x-x.mean())**2).sum()))*60
def near(a,b):
    """share of common steps and typical distance of two tracks at the same seconds"""
    j=a.merge(b,on='second',suffixes=('','_m')); return (len(j),np.nan) if not len(j) else (len(j),np.median(np.abs(D(j.bearing,j.b))))
rows=[]
for dp,t in T.groupby('deployment'):
    m=M[M.deployment==dp]; best=None; X=t.merge(m,on=['recording','second'],suffixes=('','_m'))
    for mir in (-1,1):
        for rot in range(-180,180):
            d=np.abs(D(X.bearing,mir*X.bearing_m+rot)); s=np.where(d<6,1-d/6,0).sum()/max(1,len(t))
            if best is None or s>best[0]: best=(s,mir,rot)
    d=D(X.bearing,best[1]*X.bearing_m+best[2]); off=np.median(d[np.abs(d)<6]); m=m.assign(b=(best[1]*m.bearing+best[2]+off+180)%360-180); print(dp,'turn: mirror %d %+.1f'%(best[1],best[2]+off),'score %.2f'%best[0])
    for (r,w),g in t.groupby(['recording','whale']):
        c=[(near(g,h),k,h) for k,h in m[m.recording==r].groupby('whale')]; c=[(q,k,h) for q,k,h in c if q[0]>=3 and q[1]<=6]; o=dict(deployment=dp,recording=r,whale=w,steps=len(g),bearing=np.median(g.bearing),drift=line(g)[0],drift_se=line(g)[1],found=bool(c))
        if c: q,k,h=min(c,key=lambda q:-q[0][0]+q[0][1]); d,se=line(h.assign(bearing=h.b)); j=g.merge(h,on='second',suffixes=('','_m')); o|=dict(mine=k,common=q[0],off=np.median(D(j.bearing,j.b)),drift_m=d,se_m=se,drift_c=line(j)[0] if len(j)>3 else np.nan,drift_mc=line(j,b='b')[0] if len(j)>3 else np.nan)
        rows.append(o)
    M.loc[m.index,'b']=m.b
R=pd.DataFrame(rows); R.to_csv(sys.argv[1].replace('.csv','-match.csv'),index=False)
def rep(R,n):
    f=R[R.found]; k=f[(np.abs(f.drift)>3*f.drift_se)&(np.abs(f.drift_m)>3*f.se_m)]
    print(f'{n}: table whales {len(R)}, found {len(f)} ({len(f)/len(R):.0%}), bearing within 3 deg {np.mean(np.abs(f.off)<3):.0%}, drift r {np.corrcoef(f.drift.clip(-20,20),f.drift_m.clip(-20,20))[0,1]:.2f} (common part {f[["drift_c","drift_mc"]].dropna().corr().iloc[0,1]:.2f}), same sign {np.mean(np.sign(k.drift)==np.sign(k.drift_m)):.0%} of {len(k)} clear ones')
rep(R,'ALL'); [rep(g,k) for k,g in R.groupby('deployment')]
got=set(zip(R.recording[R.found],R.mine[R.found])); n=M.groupby(['recording','whale']).ngroups; print('my whales',n,'of them not in the table',n-len(got))
