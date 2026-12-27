"""two unrelated whales SEP degrees apart, thousands of times, on the level of single clicks (no sound): does the finder with the pair rule prefer whales that drift alike?
usage: close_world.py lo hi n seed   drifts normal with 1 degree a minute, 5 to 19 minutes, clicks every 0.45 to 1.05 s, error of a click 1.2 degrees and a slow one of 0.8 that lasts 20 s"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,pandas as pd,chain,track,world
def one(rng,seps,sd=1.,find=None):
    """true tracks and the pair rule on them, and the finder's"""
    D=1139.; sep=rng.uniform(*seps)*rng.choice([-1,1]); T=[];B=[];q=[]; mid=None; lo=rng.uniform(0,600); L=rng.uniform(240,D-lo)
    for k in (0,1):
        s0,s1=max(0,lo-rng.uniform(0,200)),min(D,lo+L+rng.uniform(0,200)); ici=rng.uniform(.45,1.05); s=np.cumsum(ici*rng.lognormal(0,.05,int(D/ici*1.2))); s=s[(s>s0)&(s<s1)]; s=s[np.sin(s/rng.uniform(10,30)+rng.uniform(0,6.3))>-.8]; w=rng.normal(0,sd); f=lambda x,w=w,k=k:k*sep+w*(x-lo-L/2)/60
        az=f(s)+world.wander(rng,s)+rng.normal(0,1.2,len(s)); T.append(s); B.append(np.c_[az,rng.normal(8,3)+rng.normal(0,1.2,len(s))]); c=np.arange(0,D+1,30.); n=np.array([((s>=x-30)&(s<x+30)).sum() for x in c]); q+=[(k,x,f(x)+rng.normal(0,.5)) for x,m in zip(c,n) if m>=12]
    t=np.concatenate(T); b=np.radians(np.concatenate(B)); o=np.argsort(t); t,b=t[o],b[o]; u=np.stack([np.cos(b[:,1])*np.cos(b[:,0]),np.cos(b[:,1])*np.sin(b[:,0]),np.sin(b[:,1])],1)@track.frame(np.array([1.,0,0])); z=dict(t=t,d=-u/3000.,res=np.zeros(len(t)),snr=np.full(len(t),30.),dur=D)
    return q,z
if __name__=='__main__':
    lo,hi,n,seed=float(sys.argv[1]),float(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); rng=np.random.default_rng(seed); A=[];B=[]; up=np.array([1.,0,0])
    for i in range(n):
        q,z=one(rng,(lo,hi)); A+=[(i,i,*x) for x in q]; R,_=chain.whales(z,track.S0,up); B+=[(i,i,w,s,b) for w,s,b,_ in R]
    for name,X in (('true bearings',A),('finder',B)):
        P=chain.pairs(pd.DataFrame(X,columns='recording station_day whale second bearing'.split())); a=P.apart.abs()
        for x,y in ((12,20),(20,30),(30,60)):
            g=P[(a>=x)&(a<y)]
            if len(g)<30: continue
            v=g.v.values; r=np.random.default_rng(1).integers(len(v),size=(500,len(v))); print(f"true distance {lo:.0f}-{hi:.0f}, {name}, pairs {x} to {y}: {v.sum()/np.abs(v).sum():+.2f} +- {np.std(v[r].sum(1)/np.abs(v[r]).sum(1)):.2f} ({len(g)} pairs of {n})")
