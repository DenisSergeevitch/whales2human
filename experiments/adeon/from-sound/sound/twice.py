"""critic's point 3: is one whale taken for two? For every pair: the share of clicks that come again in the other track at a lag that may drift steadily (up to 3 ms/s, within 2 s), in pieces of 60 s.
Control: the same with one track moved by 7, 11, 17 and 29 s, where no click can be repeated. Counts only. usage: twice.py stem k n"""
import sys,pickle,glob; import numpy as np,final
from numba import njit
SLOPE=np.arange(-3,3.01,.1)*1e-3
@njit(cache=True)
def best(a,b,slopes,span,wide):
    """largest number of clicks of a with a partner in b on one line of lag"""
    m=0; L=np.empty(len(a)*64); T=np.empty(len(a)*64); n=0; j0=0
    for i in range(len(a)):
        while j0<len(b) and b[j0]<a[i]-span: j0+=1
        j=j0
        while j<len(b) and b[j]<=a[i]+span and n<len(L): L[n]=b[j]-a[i]; T[n]=a[i]; n+=1; j+=1
    if n<2: return 0
    c=T[:n].mean()
    for s in slopes:
        x=np.sort(L[:n]-s*(T[:n]-c)); p=0
        for q in range(n):
            while x[q]-x[p]>wide: p+=1
            m=max(m,q-p+1)
    return m
def share(a,b,off=0.):
    b=b+off; lo,hi=max(a[0],b[0]),min(a[-1],b[-1]); n=m=0
    for s in np.arange(lo,hi,60.):
        x,y=a[(a>=s)&(a<s+60)],b[(b>=s)&(b<s+60)]
        if min(len(x),len(y))<10: continue
        n+=best(x,y,SLOPE,2.,.004); m+=min(len(x),len(y))
    return n/m if m else np.nan
if __name__=='__main__':
    D=final.load(sys.argv[1])[int(sys.argv[2])::int(sys.argv[3])]; O=[]
    for d in D:
        for a,b in np.argwhere(np.triu(d['apart'],1)):
            x,y=(np.unique(d['tracks'][k]) for k in (a,b)); O.append((d['name'],a,b,share(x,y),*(share(x,y,o) for o in (7.,11.,17.,29.))))
    pickle.dump(O,open(f'dev/twice-{sys.argv[2]}.pkl','wb')); print(len(O),'pairs')
