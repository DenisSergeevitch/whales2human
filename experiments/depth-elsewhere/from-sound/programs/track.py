"""my own array calibration, vertical, tracks, echoes, whale depths. All rules as in plan.md"""
import numpy as np
from numba import njit
C=1500.
def sym_fit(D,S0,ridge=1.,it=12,tol=.10):
    """ellipsoid d'Sd=1 through delay triplets, pulled softly to S0; returns S and share on it"""
    q=lambda D:np.c_[D[:,0]**2,D[:,1]**2,D[:,2]**2,2*D[:,0]*D[:,1],2*D[:,0]*D[:,2],2*D[:,1]*D[:,2]]
    v=lambda S:np.array([S[0,0],S[1,1],S[2,2],S[0,1],S[0,2],S[1,2]]); m=lambda p:np.array([[p[0],p[3],p[4]],[p[3],p[1],p[5]],[p[4],p[5],p[2]]])
    k=(3000.)**2; Q=q(D)*k; p0=v(S0)/k; p=p0.copy(); t=.3
    for i in range(it):
        r=np.sqrt(np.clip(Q@p,1e-9,None))-1; g=np.abs(r)<t; t=max(tol,t*.75)
        # balance directions: weight by inverse density of coarse direction cells
        u=D[g]@root(m(p)*k).T; c=np.floor((u+1.5)*6).astype(int); key=c[:,0]*400+c[:,1]*20+c[:,2]; _,inv,cnt=np.unique(key,return_inverse=True,return_counts=True); w=1/np.sqrt(cnt[inv])
        lam=ridge*np.sqrt(w.sum())*.05; A=np.r_[Q[g]*w[:,None]**.5,lam*np.eye(6)]; b=np.r_[w**.5,lam*p0]; p=np.linalg.lstsq(A,b,rcond=None)[0]
    r=np.sqrt(np.clip(Q@p,1e-9,None))-1; return m(p)*k,np.mean(np.abs(r)<tol)
def root(S):
    w,V=np.linalg.eigh(S); return V@np.diag(np.sqrt(np.clip(w,1e-12,None)))@V.T
S0=np.eye(3)*(C/.5)**2
def direc(D,S): 
    u=-D@root(S).T; n=np.linalg.norm(u,axis=1); return u/n[:,None],n
def frame(up):
    """rows: x,y,up. x = second array axis laid flat"""
    z=up/np.linalg.norm(up); x=np.array([0,1.,0]); x=x-z*(x@z); x/=np.linalg.norm(x); return np.array([x,np.cross(z,x),z])
def angles(u,up):
    v=u@frame(up).T; return np.degrees(np.arctan2(v[:,1],v[:,0])),np.degrees(np.arcsin(np.clip(v[:,2],-1,1)))
@njit(cache=True)
def support(t,u,win,cosr):
    n=len(t); o=np.zeros(n,np.int64); a=0
    for i in range(n):
        while t[i]-t[a]>win: a+=1
        j=a
        while j<n and t[j]-t[i]<=win:
            if j!=i and u[i,0]*u[j,0]+u[i,1]*u[j,1]+u[i,2]*u[j,2]>cosr: o[i]+=1
            j+=1
    return o
@njit(cache=True)
def pairs(t,az,el,sel,H,taumax,tolaz,tolel,c,rot=0.):
    I=[];J=[];n=len(t)
    for i in range(n):
        if not sel[i] or el[i]<-3: continue
        s1=np.sin(np.radians(el[i])); j=i+1
        while j<n and t[j]-t[i]<=taumax:
            tau=t[j]-t[i]
            if tau>=.008 and el[j]>el[i]:
                den=2*c*tau+4*H*s1
                if den>0:
                    R=(4*H*H-(c*tau)**2)/den; z=H-R*s1
                    if R>0 and z>0:
                        e2=np.degrees(np.arcsin(min(1.,(H+z)/(R+c*tau)))); da=abs((az[j]-az[i]-rot+180)%360-180)*np.cos(np.radians(el[j]))
                        if abs(e2-el[j])<tolel and da<tolaz: I.append(i); J.append(j)
            j+=1
    return I,J
@njit(cache=True)
def ridge(t,tau,az,win,eps,slopes,daz):
    """for each (time, lag) point the best count of points on a straight line through it, and that slope"""
    n=len(t); best=np.zeros(n,np.int64); sl=np.zeros(n); a=0; ns=len(slopes); cnt=np.zeros(ns,np.int64)
    for i in range(n):
        while t[i]-t[a]>win: a+=1
        cnt[:]=0; j=a
        last=np.full(ns,-1.)
        while j<n and t[j]-t[i]<=win:
            if abs((az[j]-az[i]+180)%360-180)<daz:
                dt=t[j]-t[i]; dl=tau[j]-tau[i]
                if abs(dl)<=.0031*win+eps:
                    for k in range(ns):
                        if abs(dl-slopes[k]*dt)<eps and t[j]!=last[k]: cnt[k]+=1; last[k]=t[j]
            j+=1
        k=cnt.argmax(); best[i]=cnt[k]; sl[i]=slopes[k]
    return best,sl
@njit(cache=True)
def link(t,tau,az,sl,gap,eps,daz):
    """join points forward in time when lag continues along the slope"""
    n=len(t); p=np.arange(n)
    def find(x):
        while p[x]!=x: p[x]=p[p[x]]; x=p[x]
        return x
    for i in range(n):
        j=i+1
        while j<n and t[j]-t[i]<=gap:
            dt=t[j]-t[i]
            if abs((az[j]-az[i]+180)%360-180)<daz and (abs(tau[j]-tau[i]-sl[i]*dt)<eps+.0004*dt or abs(tau[j]-tau[i]-sl[j]*dt)<eps+.0004*dt):
                a=find(i); b=find(j)
                if a!=b: p[max(a,b)]=min(a,b)
            j+=1
    return np.array([find(i) for i in range(n)])
@njit(cache=True)
def trace(t,tau,az,sl,n,seed,free,gap,eps,daz,direc):
    """follow one line of delay from a seed, forward (1) or back (-1). returns indices"""
    N=len(t); out=[seed]; tc=t[seed];x=tau[seed];s=sl[seed];b=az[seed]; i=seed
    while True:
        j=i+direc; best=-1;bd=1e9;tb=0.
        while 0<=j<N and abs(t[j]-tc)<=gap:
            if best>=0 and t[j]!=tb: break
            if t[j]!=tc and free[j]:
                dt=t[j]-tc; q=abs(tau[j]-x-s*dt)
                if q<eps+.0004*abs(dt) and abs((az[j]-b+180)%360-180)<daz and q<bd: best=j;bd=q;tb=t[j]
            j+=direc
        if best<0: break
        dt=t[best]-tc; p=x+s*dt; x=p+.4*(tau[best]-p); s=min(.003,max(-.003,.9*s+.1*sl[best])); b=b+.2*((az[best]-b+180)%360-180); tc=t[best]; i=best; out.append(best)
    return out
SL=np.arange(-3,3.01,.25)*1e-3
def ends(w,az,el,k=20.):
    f=w['t']<=w['t'][0]+k; g=w['t']>=w['t'][-1]-k; m=lambda x,q:np.degrees(np.arctan2(np.median(np.sin(np.radians(x[q]))),np.median(np.cos(np.radians(x[q])))))
    A=az[w['i']]; return (m(A,f),np.median(w['tau'][f]),m(A,g),np.median(w['tau'][g]))
def adiff(a,b): return abs((a-b+180)%360-180)
def whales(t,u,up,H,tolaz=8.,tolel=6.,c=C,win=15.,minpt=8,mincl=25,mindur=40.):
    """tracks of clicks with a surface echo. W: kept, each with flag 'sure'"""
    az,el=angles(u,up); sup=support(t,u,8.,np.cos(np.radians(4.))); sel=sup>=5
    I,J=pairs(t,az,el,sel,H,2*H/c+.02,tolaz,tolel,c); I=np.array(I,int);J=np.array(J,int)
    if len(I)<mincl: return [],(az,el,sel)
    def ridges(I,J):
        T=t[I];tau=t[J]-t[I];o=np.lexsort((tau,T)); I,J,T,tau=I[o],J[o],T[o],tau[o]; return (I,J,T,tau)+ridge(T,tau,az[I],win,.0015,SL,8.)
    ch=[]  # chance level: echoes looked for in five wrong directions
    for rot in (60.,120.,180.,240.,300.):
        a,b=pairs(t,az,el,sel,H,2*H/c+.02,tolaz,tolel,c,rot)
        if len(a)>50: ch.append(np.quantile(ridges(np.array(a,int),np.array(b,int))[4],.99))
    I,J,T,tau,n,sl=ridges(I,J); minpt=max([minpt]+ch); k=n>=minpt; I,J,T,tau,sl,n=I[k],J[k],T[k],tau[k],sl[k],n[k]
    if len(I)<10: return [],(az,el,sel)
    free=np.ones(len(I),bool); A=az[I]; W=[]
    for q in np.argsort(-n,kind='stable'):
        if not free[q]: continue
        o=np.array(trace(T,tau,A,sl,n,q,free,12.,.0015,6.,-1)[::-1]+trace(T,tau,A,sl,n,q,free,12.,.0015,6.,1)[1:]); free[q]=False
        lo=np.interp(T,T[o],tau[o]); near=(T>=T[o[0]]-.5)&(T<=T[o[-1]]+.5)&(np.abs(tau-lo)<.004); near[near]=adiff(A[near],np.interp(T[near],T[o],np.degrees(np.unwrap(np.radians(A[o])))))<10; free[near]=False
        if len(o)>=10: W.append(dict(i=I[o],j=J[o],t=T[o],tau=tau[o],sure=True))
    # rivals: same clicks explained by another delay. The richer one must have half as many again in the shared time
    W.sort(key=lambda w:-len(w['t'])); K=[]
    for w in W:
        U=[v['i'][(v['t']>=w['t'][0])&(v['t']<=w['t'][-1])] for v in K]; ok=not(len(U) and np.isin(w['i'],np.concatenate(U)).mean()>.5)
        for v in K:
            a,b=max(w['t'][0],v['t'][0]),min(w['t'][-1],v['t'][-1])
            if b-a<.3*(w['t'][-1]-w['t'][0]) : continue
            x=w['i'][(w['t']>=a)&(w['t']<=b)]; y=v['i'][(v['t']>=a)&(v['t']<=b)]; sh=len(np.intersect1d(x,y))
            if sh<.3*min(len(x),len(y)): continue
            if len(y)<1.5*len(x) and len(x)>=mincl: v['sure']=False
            ok=False
        if ok: K.append(w)
    # join pieces of one whale
    K.sort(key=lambda w:w['t'][0]); out=[]
    for w in K:
        e=ends(w,az,el); best=None
        for v in out:
            gap=w['t'][0]-v['t'][-1]
            if not -5<=gap<=180: continue
            f=ends(v,az,el)
            if adiff(f[2],e[0])<6+.03*max(gap,0) and abs(f[3]-e[1])<.006+.0015*max(gap,0): best=v if best is None or v['t'][-1]>best['t'][-1] else best
        if best is None: out.append(w)
        else:
            for k in ('i','j','t','tau'): best[k]=np.concatenate([best[k],w[k]])
            o=np.argsort(best['t'],kind='stable')
            for k in ('i','j','t','tau'): best[k]=best[k][o]
            best['sure']&=w['sure']
    return [w for w in out if len(w['t'])>=mincl and w['t'][-1]-w['t'][0]>=mindur],(az,el,sel)
def smooth(t,y,w):
    """running middle value"""
    a=np.searchsorted(t,t-w/2);b=np.searchsorted(t,t+w/2,side='right'); return np.array([np.median(y[i:j]) for i,j in zip(a,b)])
def place(w,az,el,H,c=C):
    t=w['t']; e=np.radians(smooth(t,el[w['i']],20.)); e2=smooth(t,el[w['j']],20.); s=np.sin(e); ct=c*w['tau']
    R=(4*H*H-ct**2)/(2*ct+4*H*s); z=H-R*s; r=R*np.cos(e); p2=np.degrees(np.arcsin(np.clip((H+z)/(R+ct),-1,1)))
    a=np.radians(az[w['i']]); b=np.degrees(np.arctan2(np.median(np.sin(a)),np.median(np.cos(a))))
    zs=smooth(t,z,20.); keep=np.ones(len(t),bool); k=0  # opening descent: depth grows faster than 0.5 m/s over 60 s
    while t[-1]-t[k]>60:
        m=np.searchsorted(t,t[k]+60)
        if m>=len(t) or (zs[m]-zs[k])/(t[m]-t[k])<=.5: break
        k+=1
    keep[:k]=False
    if keep.sum()<10: keep[:]=True
    return dict(depth=float(np.median(z[keep])),depth_all=float(np.median(z)),range=float(np.median(r[keep])),bearing=b,elev=float(np.median(np.degrees(e))),misfit=float(np.median(e2-p2)),n=len(t),t0=t[0],t1=t[-1],tau=float(np.median(w['tau'])),cut=float(t[k]-t[0]),sure=bool(w['sure']))
