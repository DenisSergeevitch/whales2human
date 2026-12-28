"""days.py, same arguments as before.py: after the vote. Day by day round a gale of 12.5 m/s, and the loss before gales by year"""
import sys,numpy as np,before as b
rng=np.random.default_rng(3); K=300
def table(i,k,by=None):
    S,P,V=b.SET[i]; R=np.zeros((8 if by is None else by.max()+1,2))
    for s in range(len(S)):
        Z=b.ZN[i,12.5,s]; v=V[s]; p=np.roll(P[s],k); cls=np.digitize(v,(5,7.5,10)); e=b.expect(p,v,Z[3],cls); ok=(cls<3)&np.isfinite(e)&np.isfinite(p)
        if by is None:
            st=np.array([g[0] for g in Z[4]]); en=np.array([g[1] for g in Z[4]]); h=np.arange(len(v)); j=np.searchsorted(st,h,'right'); nx=np.where(j<len(st),st[np.minimum(j,len(st)-1)]-h,10**6); pv=np.where(j>0,h-en[np.maximum(j-1,0)],10**6)
            for d in range(4):
                m=ok&(pv>72)&(nx>24*d)&(nx<=24*(d+1)) if d<3 else ok&(pv>72)&(nx>72)&(nx<=120); R[3-d]+=p[m].sum(),e[m].sum()
                m=ok&(nx>72)&(pv>24*d)&(pv<=24*(d+1)) if d<3 else ok&(nx>72)&(pv>72)&(pv<=120); R[4+d]+=p[m].sum(),e[m].sum()
        else: m=ok&Z[0]; np.add.at(R[:,0],by[m],p[m]); np.add.at(R[:,1],by[m],e[m])
    return R
for i,n in ((0,'2010 to 2017'),(1,'2018 to 2020')):
    N=len(b.SET[i][2][0]); r=table(i,0); q=np.array([(lambda t:t[:,0]/t[:,1]-1)(table(i,rng.integers(1080,N-1080))) for _ in range(K)]); print(n,'days round a gale:',' '.join('%s %+.0f (%.0f)'%(a,100*(x[0]/x[1]-1),100*e) for a,x,e in zip(('-5,-4','-3','-2','-1','+1','+2','+3','+4,+5'),r,q.std(0))),'%, error in brackets')
    by=(np.arange(N)+(2904 if i==0 else 2880))//8766; r=table(i,0,by); print('   by year:',' '.join('%d %+.0f%% (usual %.0f)'%((2010 if i==0 else 2018)+j,100*(x[0]/x[1]-1),x[1]) for j,x in enumerate(r) if x[1]>5))
