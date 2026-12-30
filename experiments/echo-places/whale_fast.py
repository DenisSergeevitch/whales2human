"""Same fit as whale_vol.py, with the echo patterns made once per buoy, so thousands of made-up studies are cheap."""
import pickle;from whale_vol import *
TL=np.arange(.026,.619,.001);BATH=[None]
def sb(x,y):
    if BATH[0] is None:
        with h5py.File(__import__('os').path.join(__import__('os').environ.get('ECHO_DATA','data'),'situation.hdf5'),'r') as f:BATH[0]=-f['bathymetry'][:].astype(float)
    b=BATH[0];i=np.clip(np.rint((np.asarray(x)+10000)/10).astype(int),0,b.shape[0]-1);j=np.clip(np.rint((np.asarray(y)+30000)/10).astype(int),0,b.shape[1]-1);return np.nan_to_num(b[i,j],nan=0)+.5
def templates(zr,width=.010):
    O=np.zeros((len(H_),rr.size,len(TL)),np.float32);S=np.zeros((len(H_),)+rr.shape,np.float32)
    for h,H in enumerate(H_):
        q=bounces(rr,zz,zr,max(H,zr+1))/C;T=np.zeros(rr.shape+TL.shape,np.float32)
        for k in(1,2,3,4):T=np.maximum(T,np.exp(-.5*((TL-q[k][...,None]-width*.7)/width)**2)*(1 if k in(1,3) else .8))
        T-=T.mean(-1,keepdims=True);n=np.sqrt((T**2).sum(-1,keepdims=True));O[h]=np.where((n>1)&(zz[...,None]<H)&(H>zr),T/(n+1e-9),0).reshape(rr.size,-1);S[h]=np.where((zz<H)&(H>zr),0,-9)
    return O,S,bounces(rr,zz,zr,H_[-1])[0]/C
def vol(t,m,Tm,w=.25):
    O,S,q0=Tm;tl,yl=late(t,m);y=np.interp(TL,tl,yl);y=y-y.mean();te,ye=early(t,m);ye=np.convolve(ye,np.ones(3)/3,'same')
    return (O@(y/np.sqrt((y**2).sum())).astype(np.float32)).reshape((len(H_),)+rr.shape)+S+w*np.interp(q0,te,ye,left=0,right=0)/3
ri=np.arange(len(R_))
def ans(V,xy,q):
    A=sb(xy[0]+R_/2*np.cos(AZ)[:,None],xy[1]+R_/2*np.sin(AZ)[:,None]);M=np.max(np.where((A>25)[...,None],V[hix(A),ri[None]],-9),0)
    b=np.arctan2(q[1]-xy[1],q[0]-xy[0]);D=sb(xy[0]+R_/2*np.cos(b),xy[1]+R_/2*np.sin(b));return dict(under=pick(V[hix(sb(*xy))]),map=pick(M),dir=pick(np.where((D>25)[:,None],V[hix(D),ri],-9)))
def prep(a):
    """(case, forward) -> half stack. Forward halves are made only when asked for."""
    (w,k,r,o),fwd=a;t,S=stack(r,o['T'][:,r]);B=buoys(w+15)[r]
    if len(S)<8:return None
    m=np.median(S,0);return dict(w=w,k=k,r=r,q=o['q'],B=B,d=float(np.hypot(*(B-o['q'][:2]))),t=t if fwd else -t[::-1],m=m if fwd else m[::-1])
def plant(x,g,depth_err=20,lev=(0,10)):
    """echoes as untidy as in the practice part: each bounce 0 to 10 dB, 8 to 20 ms long, seabed off by 20 m each time"""
    t,m=x['t'],x['m'].copy();H=float(sb(*((x['B']+x['q'][:2])/2)));P=np.exp(2*m)
    for k in range(5):
        q=bounces(x['d'],x['q'][2],DEP[x['r']],max(H+(g.normal()*depth_err if k else 0),x['q'][2]+5))[k]/C;s=np.median(m[(t>.3)&(t<.6)]);L=g.uniform(*lev) if k else g.uniform(6,20);W=g.uniform(.008,.02) if k else .0004
        P+=np.where(t>=q-2e-4,np.exp(2*s)*(10**(L/10))*np.exp(-(t-q)/W),0)
    return np.log(P)/2
