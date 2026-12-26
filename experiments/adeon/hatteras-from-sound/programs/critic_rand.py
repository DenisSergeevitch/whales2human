import sys; sys.path.insert(0,'$ROOT/leads/2969/critic'); import numpy as np
r=np.random.default_rng(3)
def loose(t,h=2.,lo=.35,rel=.15): return sum(any(np.any(np.abs((t[t>x]-x)-g)<=rel*g) for g in x-t[(t<x)&(x-t<=h)&(x-t>=lo)]) for x in t)
def strict(t):
    q=t[np.r_[True,np.diff(t)>.12]]; i=np.diff(q); ok=(i>.35)&(i<2); return int((ok[1:]&ok[:-1]&(np.abs(np.diff(i))<.2*i[1:])).sum()) if len(i)>1 else 0
for m in (40,60,80,100): X=[np.sort(r.uniform(0,60,m)) for _ in range(1000)]; print(m,'random clicks a minute, all one direction: loose >=10 in %.1f%%, consecutive in %.1f%%'%(100*np.mean([loose(t)>=10 for t in X]),100*np.mean([strict(t)>=10 for t in X])))
