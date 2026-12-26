"""How much wider must a 95% interval over station-days be, when a few days hold most of the weight? (after the lesson of open #2716, own program)
Made-up days with the same weights and a true value of 0, of six types; the arms of the interval are multiplied by the factor that lets 95% of the worst type hold the truth."""
import numpy as np
from functools import lru_cache
def types(w,rng,N):
    for k in (1.,.5,0.):
        sd=np.sqrt(k+(1-k)*np.minimum(w.mean()/w,100.))
        for skew in (False,True):
            if skew: a=rng.normal(size=(N,len(w))); b=.4*a+np.sqrt(1-.16)*rng.normal(size=(N,len(w))); e=(a*b-.4)/np.sqrt(1.16)
            else: e=rng.normal(size=(N,len(w)))
            yield e*sd
def factor(w,N=1500,B=400,seed=5):
    w=np.asarray(w,float); w=w[w>0]; rng=np.random.default_rng(seed); worst=1.; n=len(w)
    if n<3: return np.inf
    for e in types(w,rng,N):
        q=rng.integers(n,size=(B,n)); K=np.zeros((B,n)); np.add.at(K,(np.arange(B)[:,None],q),1); x=(e@w)/w.sum(); v=(e*w)@K.T/(K@w); lo,hi=np.percentile(v,[2.5,97.5],axis=1)
        need=np.where(x>0,x/np.maximum(x-lo,1e-12),-x/np.maximum(hi-x,1e-12)); worst=max(worst,np.quantile(need,.95))
    return float(worst)
def wide(o,day,w):
    """boot() result -> interval with both arms widened"""
    _,k=np.unique(day,return_inverse=True); f=factor(np.bincount(k,w)); return o['value']-f*(o['value']-o['lo']),o['value']+f*(o['hi']-o['value']),f
if __name__=='__main__':
    import published,score,time; D,Z=published.load(); D=[d for d in D]; t=time.time()
    for h in (score.HOW[0],score.HOW[2]):
        o=score.rank(D,h); print(h,o['real']['value'],o['real']['lo'],o['real']['hi'],'eff',o['real']['eff'],'->',np.round(wide(o['real'],o['day'],o['w']),3)); print('  less',o['less']['value'],o['less']['lo'],o['less']['hi'],np.round(wide(o['less'],o['day'],o['w']),3),round(time.time()-t,1))
    s=score.shared(D,mins=Z); g=np.isfinite(s['met']); print('depth',np.round(wide(s['real'],s['day'],np.ones(s['n'])),3),'less',np.round(wide(s['less'],s['day'][g],np.ones(g.sum())),3))
