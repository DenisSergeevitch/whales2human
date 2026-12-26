"""after2.py : exploratory, after the score. The planned main number without the tracks of no whale that come back in the same host (interval within 3% with at least two other planted whales), and by weight"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); sys.argv=['x']
from score3 import *
i,y,xf,xh,pl=rows(); of,oh=others(); key=np.array([b[k] for k in i]); back=np.zeros(len(i),bool)
for h in set(key[~pl]):
    k=np.flatnonzero((key==h)&~pl); back[k]=[len({a[i[q]] for q in k if abs(y[q]-y[j])<.03 and a[i[q]]!=a[i[j]]})>=2 for j in k]
print((~pl).sum(),'tracks of no whale,',back.sum(),'come back'); w=1/2**xh; kn=cov(allm,of,known)
f=lambda k,w=None:ci(pct(cov(i[k],xf[k],y[k],None if w is None else w[k])-kn),n)
for n,k in (('planned',pl|~pl),('without those that come back',~back),('only planted whales',pl)): f(k); n='   the same, no-whale tracks weigh 1/(1 + whales of the host)'; f(k,np.where(pl,1,w))
for k,name in enumerate(G): t=(g[i]==k)&~pl; print(name,t.sum(),'none,',back[t].sum(),'come back; geometric mean interval of those that come back %.3f, of the others %.3f, of the hosts\' whales unmixed %.3f'%(np.exp(y[t&back].mean()) if (t&back).any() else np.nan,np.exp(y[t&~back].mean()),np.exp(np.mean([np.log(v['interval']) for r,gg,h in host if gg==name for v in U[r][h]['whales']] or [np.nan]))))
