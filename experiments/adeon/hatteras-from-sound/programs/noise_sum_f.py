import numpy as np
def f(x,y): c=np.arange(-3,3.01,.05); return c[np.argmin([np.abs(y-k*x-np.median(y-k*x)).sum() for k in c])]
def boot(B,n=1000):
    x,y,d=B.kw.values,B.kn.values,B.day.values; u=np.unique(d); I={k:np.flatnonzero(d==k) for k in u}; r=np.random.default_rng(1); q=[f(x[i],y[i]) for i in (np.concatenate([I[k] for k in r.choice(u,len(u))]) for _ in range(n))]; return np.percentile(q,[2.5,97.5]).round(2)
