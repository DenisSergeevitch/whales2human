"""Fit the slowness s (s per km) of the hush. calls: list of days, each a list of tracks (t[], x, y in km)."""
import numpy as np
EDGE=np.arange(-70,95,5.);SG=np.arange(0,1.51,.05)
def cases(day,lo=10,hi=45):
    out=[]  # call id, distance, u of listener calls, due per second
    n=0
    for a,(ta,xa,ya) in enumerate(day):
        for t in ta:
            n+=1
            if ((ta>t-320)&(ta<t+320)).sum()>7:continue
            for b,(tb,xb,yb) in enumerate(day):
                d=np.hypot(xa-xb,ya-yb)
                if a==b or not lo<=d<=hi:continue
                z=np.abs(tb-t);w=(z<320).sum()
                if not 1<=w<=7 :continue
                far=((z>=120)&(z<300)).sum()/360.
                if far==0:continue
                u=tb-t;out.append((n,d,u[(u>=0)&(u<90)],far))
    return out
UB=np.arange(0,90.1,3.);DB=np.arange(10,45.1,5.);UM=(UB[1:]+UB[:-1])/2;DM=(DB[1:]+DB[:-1])/2
SG=np.arange(0,1.51,.05)
# where each cell (distance, time) falls in the moved shape, for every s
IDX=np.array([np.clip(((UM[None]-s*DM[:,None])+72)//3,0,54).astype(int) for s in SG])
HOT=np.zeros((len(SG),55,len(DM),len(UM)))
for i in range(len(SG)):
    for a in range(len(DM)):HOT[i,IDX[i,a],a,np.arange(len(UM))]=1
HOT=HOT.reshape(len(SG),55,-1)
def table(cs):
    """calls and due by distance and time since the caller called"""
    O=np.zeros((len(DM),len(UM)));E=O.copy()
    for _,d,u,due in cs:
        k=min(int((d-10)//5),len(DM)-1);O[k]+=np.histogram(u,UB)[0];E[k]+=due*3
    return O,E
def ll(O,E,it=25):
    """rate = own pace x f(time since the call) x h(distance) x g(time - s x distance); f takes all that is tied to the moment of the call"""
    n=len(SG);A=np.ones((n,1,len(UM)));H=np.ones((n,len(DM),1));G=np.ones((n,55));o=O.ravel()
    Og=HOT@o;e=np.maximum(E,1e-9)
    for _ in range(it):
        g=np.einsum('sg,sgc->sc',G,HOT).reshape(n,*O.shape);m=e*g*H;A=O.sum(0)[None,None]/np.maximum(m.sum(1,keepdims=True),1e-9)
        m=e*g*A;H=O.sum(1)[None,:,None]/np.maximum(m.sum(2,keepdims=True),1e-9)
        m=(e*A*H).reshape(n,-1);G=(Og+2)/(np.einsum('sgc,sc->sg',HOT,m)+2)
    g=np.einsum('sg,sgc->sc',G,HOT).reshape(n,*O.shape);m=e*g*A*H;return (O*np.log(np.maximum(m,1e-9))-m).sum((1,2))
def fit(T,n=100,seed=1):
    O=np.array([t[0] for t in T]);E=np.array([t[1] for t in T]);g=np.random.default_rng(seed);L=ll(O.sum(0),E.sum(0));b=[]
    for _ in range(n):i=g.integers(0,len(T),len(T));b.append(SG[ll(O[i].sum(0),E[i].sum(0)).argmax()])
    return SG[L.argmax()],*np.quantile(b,[.025,.975]),2*(L.max()-L[0]),O.sum((0,2)).sum()/E.sum()
def pairs(cs):
    """calls heard by two or more listeners at least 10 km apart in distance"""
    by={}
    for c in cs:by.setdefault(c[0],[]).append(c)
    return [c for v in by.values() if len(v)>1 and max(x[1] for x in v)-min(x[1] for x in v)>=10 for c in v]
