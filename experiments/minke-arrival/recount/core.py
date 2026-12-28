import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from load import *
W=320
def cases(t,x,y,tr,maxn=7,dlo=10,dhi=45):
    """returns per-case arrays + flat (case index, lag)"""
    o=np.lexsort((t,tr)); t,x,y,tr=t[o],x[o],y[o],tr[o]
    st=np.r_[0,np.flatnonzero(np.diff(tr))+1]; en=np.r_[st[1:],len(t)]
    n=np.zeros(len(t),int)
    for s,e in zip(st,en):
        n[s:e]=np.searchsorted(t[s:e],t[s:e]+W,'right')-np.searchsorted(t[s:e],t[s:e]-W)
    slow=np.flatnonzero(n<=maxn); slow=slow[np.argsort(t[slow],kind='stable')]; ts=t[slow]
    A=[];B=[];D=[];L=[];H=[]
    for b,(s,e) in enumerate(zip(st,en)):
        if e-s<2 or t[e-1]-t[s]<2*W: continue
        i=slow[np.searchsorted(ts,t[s]+W):np.searchsorted(ts,t[e-1]-W,'right')]
        i=i[tr[i]!=tr[s]]
        if not len(i): continue
        T=t[s:e]
        l=np.searchsorted(T,t[i]-W); h=np.searchsorted(T,t[i]+W,'right')
        d=np.hypot(np.interp(t[i],T,x[s:e])-x[i],np.interp(t[i],T,y[s:e])-y[i])
        k=(h-l<=maxn)&(d>=dlo)&(d<dhi)
        A.append(i[k]);B.append(np.full(k.sum(),b));D.append(d[k]);L.append(s+l[k]);H.append(s+h[k])
    A,B,D,L,H=map(np.concatenate,(A,B,D,L,H))
    m=H-L; c=np.repeat(np.arange(len(A)),m)
    j=np.arange(m.sum())-np.repeat(np.cumsum(m)-m,m)+np.repeat(L,m)
    lag=t[j]-t[A[c]]
    ab=np.abs(lag); base=np.bincount(c[(ab>=120)&(ab<=300)],minlength=len(A))/362.  # integer seconds: 181 per side
    return dict(A=A,B=B,D=D,day=(t[A]//86400).astype(int),base=base,c=c,lag=np.rint(lag).astype(int),tA=t[A],j=j,t=t,x=x,y=y,tr=tr,n=n)
def shift(t,tr,rng):
    return t+np.rint(rng.uniform(-900,900,tr.max()+1))[tr]
