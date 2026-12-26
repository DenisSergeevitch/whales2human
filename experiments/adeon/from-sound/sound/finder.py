"""Clicks of one recording -> whales with a surface echo. Second version of the tracker of the Savannah Deep / Wilmington rebuild (old/track.py), with four repairs:
 1 a click is used once: as a direct sound or as an echo, by one whale;
 2 the clicks that agree on one steady delay must be a share of all clicks from that direction (SHARE);
 3 they must agree in height too: direct clicks within DE degrees, echoes within EE;
 4 and in bearing within DA degrees.
off: seconds added to every delay sought. With off = 0 echoes are real; with some seconds no echo can exist and every whale found is false."""
import numpy as np
from numba import njit
from geom import *            # sym_fit, root, direc, frame, angles, support (unchanged)
P0=dict(tolaz=8.,tolel=6.,win=15.,eps=.0015,minpt=6,share=.2,da=3.,de=3.,ea=8.,ee=4.,gap=12.,sup=5,one=True,mintrace=10,mincl=40,mindur=90.,zmin=150.,rmax=4000.,join=180.)
SL=np.arange(-3,3.01,.25)*1e-3
def adiff(a,b): return np.abs((a-b+180)%360-180)
@njit(cache=True)
def pairs(t,az,el,sel,H,taumax,tolaz,tolel,c,rot,off):
    """every later click that can be the surface echo of an earlier one: right bearing, right height for its delay"""
    I=[];J=[];n=len(t); j0=0
    for i in range(n):
        while j0<n and t[j0]<t[i]+off: j0+=1
        if not sel[i] or el[i]<-3: continue
        s1=np.sin(np.radians(el[i])); j=max(j0,i+1)
        while j<n and t[j]-t[i]-off<=taumax:
            tau=t[j]-t[i]-off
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
def ridge(T,tau,I,J,az,el,t,sel,win,eps,slopes,da,de,ea,ee):
    """for each pair: how many other pairs of the same direction lie on a straight line of delay through it, its slope, and how many clicks came from there"""
    n=len(T); best=np.zeros(n,np.int64); sl=np.zeros(n); den=np.zeros(n,np.int64); a=0; ns=len(slopes); cnt=np.zeros(ns,np.int64); last=np.zeros(ns); q0=0; N=len(t)
    for p in range(n):
        i=I[p]; ii=J[p]
        while T[p]-T[a]>win: a+=1
        cnt[:]=0; last[:]=-1.; j=a
        while j<n and T[j]-T[p]<=win:
            dl=tau[j]-tau[p]
            if abs(dl)<=.0031*win+eps and abs((az[I[j]]-az[i]+180)%360-180)<da and abs(el[I[j]]-el[i])<de and abs(el[J[j]]-el[ii])<ee and abs((az[J[j]]-az[ii]+180)%360-180)*np.cos(np.radians(el[ii]))<ea:
                dt=T[j]-T[p]
                for k in range(ns):
                    if abs(dl-slopes[k]*dt)<eps and T[j]!=last[k]: cnt[k]+=1; last[k]=T[j]
            j+=1
        k=cnt.argmax(); best[p]=cnt[k]; sl[p]=slopes[k]
        while t[q0]<T[p]-win: q0+=1
        j=q0; m=0; prev=-1.
        while j<N and t[j]<=T[p]+win:
            if sel[j] and abs((az[j]-az[i]+180)%360-180)<da and abs(el[j]-el[i])<de and t[j]-prev>.1: m+=1; prev=t[j]
            j+=1
        den[p]=max(m,1)
    return best,sl,den
@njit(cache=True)
def trace(T,tau,I,J,az,el,sl,seed,free,gap,eps,da,de,ee,direc):
    """follow one line of delay from a seed, forward (1) or back (-1)"""
    N=len(T); out=[seed]; tc=T[seed];x=tau[seed];s=sl[seed];b=az[I[seed]];e=el[I[seed]];g=el[J[seed]]; i=seed
    while True:
        j=i+direc; best=-1;bd=1e9;tb=0.
        while 0<=j<N and abs(T[j]-tc)<=gap:
            if best>=0 and T[j]!=tb: break
            if T[j]!=tc and free[j]:
                dt=T[j]-tc; q=abs(tau[j]-x-s*dt)
                if q<eps+.0004*abs(dt) and abs((az[I[j]]-b+180)%360-180)<da+1 and abs(el[I[j]]-e)<de+1 and abs(el[J[j]]-g)<ee+1 and q<bd: best=j;bd=q;tb=T[j]
            j+=direc
        if best<0: break
        dt=T[best]-tc; p=x+s*dt; x=p+.4*(tau[best]-p); s=min(.003,max(-.003,.9*s+.1*sl[best])); b=b+.2*((az[I[best]]-b+180)%360-180); e+=.2*(el[I[best]]-e); g+=.2*(el[J[best]]-g); tc=T[best]; i=best; out.append(best)
    return out
def ends(w,az,el,k=20.):
    f=w['t']<=w['t'][0]+k; g=w['t']>=w['t'][-1]-k; m=lambda x,q:np.degrees(np.arctan2(np.median(np.sin(np.radians(x[q]))),np.median(np.cos(np.radians(x[q])))))
    A=az[w['i']]; E=el[w['i']]; return m(A,f),np.median(w['tau'][f]),m(A,g),np.median(w['tau'][g]),np.median(E[f]),np.median(E[g])
def whales(t,u,up,H,off=0.,c=C,**kw):
    q={**P0,**kw}; az,el=angles(u,up); sup=support(t,u,8.,np.cos(np.radians(4.))); sel=sup>=q['sup']; none=([],(az,el,sel)); tm=2*H/c+.02
    def lines(rot):
        I,J=pairs(t,az,el,sel,H,tm,q['tolaz'],q['tolel'],c,rot,off); I=np.array(I,int);J=np.array(J,int)
        if len(I)<q['mintrace']: return None
        T=t[I];tau=t[J]-T-off;o=np.lexsort((tau,T)); I,J,T,tau=I[o],J[o],T[o],tau[o]
        return (I,J,T,tau)+ridge(T,tau,I,J,az,el,t,sel,q['win'],q['eps'],SL,q['da'],q['de'],q['ea'],q['ee'])
    L=lines(0.)
    if L is None: return none
    I,J,T,tau,n,sl,den=L; lim=q['minpt']
    for rot in (60.,120.,180.,240.,300.):       # chance: echoes looked for in five wrong directions
        r=lines(rot)
        if r is not None and len(r[0])>50: lim=max(lim,np.quantile(r[4],.99))
    k=(n>=lim)&(n>=q['share']*den); I,J,T,tau,sl,n=I[k],J[k],T[k],tau[k],sl[k],n[k]
    if len(I)<q['mintrace']: return none
    free=np.ones(len(I),bool); W=[]; A=az[I]
    for s in np.argsort(-n,kind='stable'):
        if not free[s]: continue
        f=lambda d:trace(T,tau,I,J,az,el,sl,s,free,q['gap'],q['eps'],q['da'],q['de'],q['ee'],d)
        o=np.array(f(-1)[::-1]+f(1)[1:]); free[s]=False
        lo=np.interp(T,T[o],tau[o]); near=(T>=T[o[0]]-.5)&(T<=T[o[-1]]+.5)&(np.abs(tau-lo)<.004); near[near]=adiff(A[near],np.interp(T[near],T[o],np.degrees(np.unwrap(np.radians(A[o])))))<10; free[near]=False
        if len(o)>=q['mintrace']: W.append(dict(i=I[o],j=J[o],t=T[o],tau=tau[o],sure=True))
    W.sort(key=lambda w:-len(w['t'])); K=[]; used=np.zeros(len(t),bool)
    for w in W:                                  # rivals: the same clicks explained by another delay
        ok=True
        if q['one']:
            k=~(used[w['i']]|used[w['j']])
            if k.mean()<.5: ok=False
        for v in K:
            a,b=max(w['t'][0],v['t'][0]),min(w['t'][-1],v['t'][-1])
            if b-a<.3*(w['t'][-1]-w['t'][0]): continue
            x=w['i'][(w['t']>=a)&(w['t']<=b)]; y=v['i'][(v['t']>=a)&(v['t']<=b)]; sh=len(np.intersect1d(x,y))
            if sh<.3*min(len(x),len(y)): continue
            if len(y)<1.5*len(x) and len(x)>=25: v['sure']=False
            ok=False
        if not ok: continue
        if q['one']:
            w={**w,**{z:w[z][k] for z in ('i','j','t','tau')}}
            if len(w['t'])<q['mintrace']: continue
            used[w['i']]=True; used[w['j']]=True
        K.append(w)
    K.sort(key=lambda w:w['t'][0]); out=[]       # join pieces of one whale
    for w in K:
        e=ends(w,az,el); best=None
        for v in out:
            gap=w['t'][0]-v['t'][-1]
            if not -5<=gap<=q['join']: continue
            f=ends(v,az,el)
            if adiff(f[2],e[0])<4+.03*max(gap,0) and abs(f[5]-e[4])<4+.03*max(gap,0) and abs(f[3]-e[1])<.006+.0015*max(gap,0): best=v if best is None or v['t'][-1]>best['t'][-1] else best
        if best is None: out.append(w)
        else:
            for k in ('i','j','t','tau'): best[k]=np.concatenate([best[k],w[k]])
            o=np.argsort(best['t'],kind='stable')
            for k in ('i','j','t','tau'): best[k]=best[k][o]
            best['sure']&=w['sure']
    return [w for w in out if len(w['t'])>=20 and np.ptp(w['t'])>=30],(az,el,sel)
def smooth(t,y,w):
    """running middle value"""
    a=np.searchsorted(t,t-w/2);b=np.searchsorted(t,t+w/2,side='right'); return np.array([np.median(y[i:j]) for i,j in zip(a,b)])
def fix(tau,e,H,c=C):
    """straight path, depth, horizontal distance, height of the echo from delay (s) and height of the direct sound (radians)"""
    s=np.sin(e); ct=c*tau; R=(4*H*H-ct**2)/(2*ct+4*H*s); z=H-R*s; return R,z,R*np.cos(e),np.degrees(np.arcsin(np.clip((H+z)/(R+ct),-1,1)))
def place(w,az,el,H,c=C):
    t=w['t']; R,z,r,p2=fix(w['tau'],np.radians(smooth(t,el[w['i']],20.)),H,c); e2=smooth(t,el[w['j']],20.); a=np.radians(az[w['i']])
    return dict(depth=float(np.median(z)),range=float(np.median(r)),bearing=np.degrees(np.arctan2(np.median(np.sin(a)),np.median(np.cos(a)))),elev=float(np.median(el[w['i']])),misfit=float(np.median(e2-p2)),n=len(t),t0=t[0],t1=t[-1],tau=float(np.median(w['tau'])),sure=bool(w['sure']))
def full(p,q=P0): return p['n']>=q['mincl'] and p['t1']-p['t0']>=q['mindur'] and p['depth']>=q['zmin'] and p['range']<=q['rmax'] and p['sure']
@njit(cache=True)
def _run(y,a,b):
    o=np.empty(len(a))
    for i in range(len(a)): o[i]=np.median(y[a[i]:b[i]])
    return o
def smooth(t,y,w):
    """running middle value (the same as above, faster)"""
    return _run(np.ascontiguousarray(y,dtype=np.float64),np.searchsorted(t,t-w/2),np.searchsorted(t,t+w/2,side='right'))
