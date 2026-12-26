"""click tables -> array shape and vertical -> whales -> places -> one record a recording for score.py. Rules of plan.md, part 2."""
import re,json; import numpy as np,pandas as pd,finder,geom,positions
from scipy.optimize import least_squares
C=1500.; H0=868.
def good(t,d,res,S):
    g=res<25e-6; t,d=t[g],d[g]
    if len(t)<50: return t[:0],np.zeros((0,3))
    u,n=geom.direc(d,S); k=np.abs(n-1)<.15; return t[k],u[k]
def shape(L,maxper=3000,seed=1):
    """array shape from loud clicks of all recordings: L list of (t,d,res,cor,snr)"""
    rng=np.random.default_rng(seed); D=[]
    for t,d,res,cor,snr in L:
        g=np.flatnonzero((res<25e-6)&(cor>.6)&(snr>15)); D.append(d[rng.choice(g,maxper,replace=False) if len(g)>maxper else g])
    D=np.concatenate(D); S,_=geom.sym_fit(D,geom.S0); n=geom.direc(D,S)[1]; return S,float(np.mean(np.abs(n-1)<.10)),len(D)
def looks(Z,up,H,tol):
    """every 20 s of a track: middle direction of the click, of the echo, delay, weight"""
    A=[];n=0
    for k0,(t,u) in enumerate(Z):
        W,_=finder.whales(t,u,up,H,tolaz=tol,tolel=tol)
        for w in W:
            if not w['sure']: continue
            n+=len(w['t']); e=np.floor(w['t']/20.)
            for k in np.unique(e):
                m=e==k
                if m.sum()>=4: a=np.median(u[w['i'][m]],0); b=np.median(u[w['j'][m]],0); A.append((*a/np.linalg.norm(a),*b/np.linalg.norm(b),np.median(w['tau'][m]),min(m.sum(),20),k0))
    return n,np.array(A)
def resid(A,up,H):
    az1,e1=geom.angles(A[:,:3],up); az2,e2=geom.angles(A[:,3:6],up); p=finder.fix(A[:,6],np.radians(e1),H)[3]; return ((az2-az1+180)%360-180)*np.cos(np.radians(e2)),e2-p
def lean(A,up0,H):
    F=geom.frame(up0); mk=lambda p:(lambda v:v/np.linalg.norm(v))(F[2]+p[0]*F[0]+p[1]*F[1]); w=np.sqrt(A[:,7]/20); f=lambda p:np.concatenate([q*w for q in resid(A,mk(p),H)]); return mk(least_squares(f,np.zeros(2),loss='soft_l1',f_scale=2.).x)
def vertical(Z,H,start=(1.,0,0)):
    """the upright: click and echo lie in one upright plane and the echo comes from the height that its delay asks for"""
    up=np.array(start,float); up/=np.linalg.norm(up); h=[]
    for tol in (14.,10.,7.,6.,6.):
        n,A=looks(Z,up,H,tol)
        if len(A)<6: return None,None,h
        up=lean(A,up,H); a,b=resid(A,up,H); h.append((tol,n,len(A),round(float(np.median(np.abs(a))),2),round(float(np.median(np.abs(b))),2),round(float(np.degrees(np.arccos(np.clip(up[0],-1,1)))),2)))
    return up,A,h
def repeats(a,b,span=2.,wide=.004,share=.25):
    """does one track repeat the clicks of the other at a constant lag?"""
    if min(len(a),len(b))<8: return True
    i=np.searchsorted(b,a-span); j=np.searchsorted(b,a+span); L=np.sort(np.concatenate([b[p:q]-x for x,p,q in zip(a,i,j)]+[np.zeros(0)]))
    return len(L)>0 and (np.searchsorted(L,L+wide,side='right')-np.arange(len(L))).max()>=share*min(len(a),len(b))
def recording(t,u,up,H,dur,off=0.,bent=False,mis=5.):
    """all whales of one recording that keep the rules, and which of them make a pair"""
    W,(az,el,sel)=finder.whales(t,u,up,H,off); K=[]
    for w in W:
        p=finder.place(w,az,el,H)
        if finder.full(p) and abs(p['misfit'])<=mis: K.append((w,p))
    V=[positions.whale(w['t'],az[w['i']],el[w['i']],w['tau'],H,dur,bent) for w,_ in K]; n=len(K); A=np.zeros((n,n),bool)
    for a in range(n):
        for b in range(a):
            x,y=K[a][0],K[b][0]; lo,hi=max(x['t'][0],y['t'][0]),min(x['t'][-1],y['t'][-1])
            if hi-lo<20: continue
            p,q=(x['t']>=lo)&(x['t']<=hi),(y['t']>=lo)&(y['t']<=hi)
            if min(p.sum(),q.sum())<8: continue
            m=lambda w,s:np.angle(np.exp(1j*np.radians(az[w['i'][s]])).mean())
            if abs(np.degrees(np.angle(np.exp(1j*(m(x,p)-m(y,q))))))<5: continue
            A[a,b]=A[b,a]=not repeats(np.unique(x['t'][p]),np.unique(y['t'][q]))
    return dict(W=[v[0] for v in V],far=[v[1] for v in V],drift=[v[2] for v in V],apart=A,info=[p for _,p in K],tracks=[w['t'] for w,_ in K],shorter=len(W)-n)
def stamp(name): return (pd.to_datetime(re.search(r'\d{8}T\d{6}',name)[0],format='%Y%m%dT%H%M%S')-pd.Timestamp('2018-01-01')).total_seconds()/3600
def tag(name,st='ble'): return dict(name=name,station=st,day=st+re.search(r'\d{8}',name)[0],hour=stamp(name))
def nights(names,gap=3.):
    """dates that belong together because the recordings run on over midnight UTC (gaps under 3 h): date -> first date. The unit of all draws and of 'other days'"""
    n=sorted(names,key=stamp); D=lambda x:re.search(r'\d{8}',x)[0]; first={}
    for a,b in zip([None]+n[:-1],n):
        d=D(b)
        if d not in first: first[d]=first[D(a)] if a and stamp(b)-stamp(a)<gap else d
    return first
def join(L,names):
    """records of recordings with the date (as on the pages) kept in 'date' and the joined dates in 'day'"""
    f=nights(names)
    for d in L: d['date']=d['station']+re.search(r'\d{8}',d['name'])[0]; d['day']=d['station']+f.get(d['date'][3:],d['date'][3:])
    return L
