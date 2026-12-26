"""how much does counting error hide? usage: sim.py counts.csv trials  (counts.csv: recording,table,mine = whales more than 90 deg from the caller of the set)"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,pandas as pd,sets
R,bouts,bear=sets.tables(); S=sets.make(list(R.recording),bouts); o=sets.rows(S,bouts,bear); M=max(1+len(c) for *_,c in o); X=np.full((len(o),M),np.nan)
for i,(r,x,c) in enumerate(o): X[i,:1+len(c)]=[x]+c
wk=np.array([hash((r.split('.')[0],(pd.to_datetime(r.split('.')[1][:8])-pd.Timestamp('1970-01-01')).days//7)) for r,_,_ in o]); _,wk=np.unique(wk,return_inverse=True)
def fit(X,y):
    """conditional logit by Newton steps, interval from weeks as independent groups"""
    b=0.; ok=~np.isnan(X); Z=np.where(ok,X,0); 
    for _ in range(30):
        p=np.exp(np.clip(b*Z,-50,50))*ok; p/=p.sum(1,keepdims=True); m=(p*Z).sum(1); v=(p*Z**2).sum(1)-m**2; g=Z[np.arange(len(y)),y]-m; st=np.clip(g.sum()/max(v.sum(),1e-9),-1,1); b+=st
        if abs(st)<1e-7: break
    G=np.bincount(wk,g); se=np.sqrt((G**2).sum()*len(G)/(len(G)-1))/v.sum(); return np.exp(b),np.exp(b-1.96*se),np.exp(b+1.96*se)
print('table, interval from weeks: x%.3f (%.2f to %.2f)'%fit(X,np.zeros(len(X),int)))
if len(sys.argv)>1:
    C=pd.read_csv(sys.argv[1]).dropna(); N=int(sys.argv[2]); rng=np.random.default_rng(11); pool={k:C.mine[np.abs(C.table-k)<=(0 if (C.table==k).sum()>=15 else 1 if (np.abs(C.table-k)<=1).sum()>=10 else 9)].values for k in range(0,20)}; shift=lambda k:pool[k] if (C.table==k).sum()>=15 else np.clip(pool[k]+k-C.table[np.isin(C.mine,pool[k])].mean().round(),0,None)
    ok=~np.isnan(X)
    for err in (False,True):
        for true in (1.,1.15,1.25,1.5):
            res=[]
            for _ in range(N):
                T=X.copy()
                if err:
                    for k in np.unique(X[ok]): m=ok&(X==k); T[m]=rng.choice(pool[int(k)],m.sum())
                p=np.where(ok,true**np.where(ok,T,0),0); p/=p.sum(1,keepdims=True); y=(rng.random((len(X),1))>p.cumsum(1)).sum(1).clip(0,ok.sum(1)-1); res.append(fit(X,y))
            res=np.array(res); print(f'true x{true:.2f}, counting error {"as measured" if err else "none"}: middle x{np.median(res[:,0]):.2f}, called "no audience effect" {np.mean((res[:,2]<1.25)&(res[:,1]<=1)):.1%}, "audience effect" {np.mean(res[:,1]>1):.0%}')
