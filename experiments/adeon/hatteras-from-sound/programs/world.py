"""made-up recordings, heard sample by sample at 8 kHz by four hydrophones, then read by the same programs as the real ones.
kind: none (every whale its own course), same (one course for all of a recording, 20 degrees scatter), turn (none, and the recorder turns by up to some degrees a minute), twice (one whale is also heard from a second direction 12 to 40 degrees away, a steady lag behind), close (none, with a pair 12 to 20 degrees apart in every recording)
usage: world.py kind seed first n outdir"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,clicks
from numba import njit
C=1500.; H=296.; FS=8000
@njit(cache=True)
def add(x,s,a,f,sg):
    """one click: a short tone burst with a second, weaker pulse 4 ms later, at time s (seconds, any fraction of a sample)"""
    n=len(x)
    for p,g in ((0.,1.),(.004,.4)):
        c=(s+p)*FS; i0=int(c-14); 
        for i in range(max(0,i0),min(n,i0+29)):
            t=(i-c)/FS; x[i]+=g*a*np.exp(-.5*(t/sg)**2)*np.cos(6.283185307*f*t)
def rot(a): c,s=np.cos(a),np.sin(a); return np.array([[c,-s],[s,c]])
def wander(rng,s,sd=.8,last=20.):
    """a slow error of the direction, 0.8 degrees that last about 20 s, as reported for these recorders"""
    q=np.arange(0,s[-1]+10,5.); k=np.exp(-5/last); e=rng.normal(0,1,len(q)); 
    for i in range(1,len(q)): e[i]=k*e[i-1]+np.sqrt(1-k*k)*e[i]
    return sd*np.interp(s,q,e)
def make(kind,seed,dur=1139.):
    rng=np.random.default_rng([seed,dict(none=0,same=1,turn=2,twice=3,close=4)[kind]]); N=int(dur*FS); X=rng.normal(0,1.,(4,N)).astype('f4')
    lean=rng.normal(0,np.radians(3),2); up=np.array([1.,*lean]); up/=np.linalg.norm(up); a=np.array([0,1.,0]); a-=up*(a@up); a/=np.linalg.norm(a); M=np.stack([a,np.cross(up,a),up]); hyd=.5*np.vstack([np.eye(3)[0],np.eye(3)[1],np.zeros(3),np.eye(3)[2]])   # third hydrophone in the corner
    w=np.radians(rng.normal(0,1.5))/60 if kind=='turn' else 0.; n=int(rng.integers(2,6)); hd=rng.uniform(0,2*np.pi); truth=[]; L=[]
    b0=np.degrees(rng.uniform(0,2*np.pi))+rng.normal(0,45,n)       # whales mostly on one side, as in the page's table
    if kind=='close': b0[1]=b0[0]+rng.choice([-1,1])*rng.uniform(12,20)
    for k in range(n):
        r0=rng.uniform(500,4000); v=rng.uniform(.5,1.6); h=hd+np.radians(rng.normal(0,20)) if kind=='same' else rng.uniform(0,2*np.pi); z0=rng.uniform(80,270); s0=rng.uniform(-300,.6*dur); s1=s0+rng.uniform(300,1300); ici=rng.uniform(.45,1.05); s=np.cumsum(ici*rng.lognormal(0,.05,int(dur/ici*1.2))); s=s[(s>s0)&(s<s1)&(s<dur-4)]; s=s[np.sin(s/rng.uniform(10,30)+rng.uniform(0,6.3))>-.8]
        mid=dur/2; p=np.array([np.cos(np.radians(b0[k])),np.sin(np.radians(b0[k]))])*r0; g=np.array([np.cos(h),np.sin(h)])*v; pos=lambda q,p=p,g=g:p+g*(np.asarray(q)[...,None]-mid); lev=rng.normal(27,5)-20*np.log10(r0/1500); at=lev+rng.normal(0,3.5,len(s)); f=rng.uniform(2200,3000)
        L.append((s,pos,z0,at,f,0.,0.)); truth.append((k,pos,s,False))
        if kind=='twice' and k==0: L.append((s+rng.uniform(.15,2.)+rng.uniform(-3e-4,3e-4)*s,pos,z0,at-rng.uniform(0,6)+rng.normal(0,2,len(s)),f,np.radians(rng.choice([-1,1])*rng.uniform(12,40)),0.)); truth.append((100,pos,s,L[-1][5]))
    T=[]
    for s,pos,z0,at,f,off,_ in L:
        if len(s)==0: continue
        xy=pos(s); r=np.hypot(*xy.T); az=np.arctan2(xy[:,1],xy[:,0])+off-w*s+np.radians(wander(rng,s))   # a recorder that turns by +w sees all directions move by -w
        for el,pl,lg in ((np.arctan2(H-z0,r),0.,0.),(np.arctan2(H+z0,r),-4.,(np.hypot(r,H+z0)-np.hypot(r,H-z0))/C)):
            U=np.stack([np.cos(el)*np.cos(az),np.cos(el)*np.sin(az),np.sin(el)],1)@M
            for i in range(len(s)):
                A=10**((at[i]+pl)/20)*1.2; q=s[i]+(lg if np.isscalar(lg) else lg[i])-hyd@U[i]/C
                for c in range(4): add(X[c],q[c],A,f,1.6e-4)
    for t0 in rng.uniform(1,dur-1,rng.poisson(2.*dur)):             # chance clicks from everywhere above
        e_,a_=np.arcsin(rng.uniform(0,1)),rng.uniform(0,2*np.pi); U=np.array([np.cos(e_)*np.cos(a_),np.cos(e_)*np.sin(a_),np.sin(e_)])@M; A=10**(rng.normal(10,5)/20)
        for c in range(4): add(X[c],t0-hyd[c]@U/C,A,2500.,1.6e-4)
    for k,pos,s,off in truth:
        for c in np.arange(0,dur+1,30.):
            q=s[(s>=c-30)&(s<c+30)]
            if len(q)>=12: xy=pos(c); T.append((k,c,np.degrees(np.arctan2(xy[1],xy[0])+(off or 0.)-w*c),len(q)))
    return X.T,np.array(T),np.degrees(w)*60
if __name__=='__main__':
    kind,seed,a,n,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]; os.makedirs(out,exist_ok=True)
    for i in range(a,a+n):
        X,T,w=make(kind,seed*1000+i); q=clicks.detect(X,FS); np.savez(f'{out}/{kind}-{i:03d}.npz',t=q[0],d=q[1],res=q[2].astype('f4'),cor=q[3].astype('f4'),snr=q[4].astype('f4'),noise=q[5].astype('f4'),dur=X.shape[0]/FS,truth=T,turn=w)
        if i==a: print(kind,i,len(q[0]),'clicks, closing',round(float(np.mean(q[2]<25e-6)),2),flush=True)
