"""my own course score from bearing tracks: recording,station_day,whale,second,bearing(deg)"""
import numpy as np,pandas as pd,itertools,sys
def drift(t,b):
    """least-squares drift (deg/min) of an unwrapped bearing and its error"""
    y=np.degrees(np.unwrap(np.radians(b))); x=t/60.; x0=x-x.mean(); s=(x0*(y-y.mean())).sum()/(x0**2).sum(); r=y-y.mean()-s*x0; n=len(y); return s,np.sqrt((r**2).sum()/max(n-2,1)/(x0**2).sum()),y.mean()
def pairs(D,over=120,sep=12.,common=True,step=30):
    R=[]
    for (rec,day),g in D.groupby(['recording','station_day']):
        W={w:h.sort_values('second') for w,h in g.groupby('whale')}
        for a,b in itertools.combinations(W,2):
            A,B=W[a],W[b]; lo,hi=max(A.second.min(),B.second.min()),min(A.second.max(),B.second.max())
            if hi-lo<over: continue
            if common: A,B=A[(A.second>=lo)&(A.second<=hi)],B[(B.second>=lo)&(B.second<=hi)]
            if len(A)<4 or len(B)<4: continue
            sa,ea,ma=drift(A.second.values,A.bearing.values); sb,eb,mb=drift(B.second.values,B.bearing.values); d=(ma-mb+180)%360-180
            if abs(d)<sep: continue
            c=lambda s,e:np.clip(s/max(e,1e-6),-3,3)
            R.append((rec,day,a,b,d,sa,ea,sb,eb,np.cos(np.radians(d))*c(sa,ea)*c(sb,eb)))
    return pd.DataFrame(R,columns='recording day a b apart sa ea sb eb v'.split())
def score(P,B=4000,seed=1,unit='day'):
    s=lambda q:q.v.sum()/q.v.abs().sum(); g=P.groupby(unit).v.agg(['sum',lambda x:x.abs().sum()]).values; r=np.random.default_rng(seed); i=r.integers(len(g),size=(B,len(g))); b=g[i,0].sum(1)/g[i,1].sum(1); return s(P),*np.percentile(b,[2.5,97.5]),len(P),len(g)
if __name__=='__main__':
    D=pd.read_csv(sys.argv[1]); D=D[D.tilt==0]
    for c in (True,False):
        P=pairs(D,common=c); P['week']=(pd.to_datetime(P.recording.str.extract(r'\.(\d{8})')[0])-pd.Timestamp('1970-01-01')).dt.days//7; print('common part' if c else 'whole tracks',['%.3f'%x for x in score(P,unit='week')],'recordings with a pair',P.recording.nunique(),P.groupby(P.recording.str[:7]).agg(p=('v','size'),r=('recording','nunique')).to_dict())
    P.to_csv('pairs-table.csv',index=False); w=P.assign(w=P.v.abs()).groupby('recording').w.sum().sort_values(ascending=False); print('weight in heaviest 20/40/60/80 recordings',[round(w[:k].sum()/w.sum(),2) for k in (20,40,60,80)])
