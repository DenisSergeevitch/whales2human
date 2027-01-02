"""Probability of every place (x, y, depth) for a clicking whale: arrival-time differences between chosen microphones, plus the echoes at each of them over the real seabed map."""
import json,os;from whale_test import *
from scipy.special import logsumexp
M0=buoys(float(os.environ.get('NORWAY_MID',900))).mean(0);GX=np.arange(-1700,2301,25.);GY=np.arange(-1600,2101,25.);GZ=np.array([5,15,30,50,75,100,125,150,175,200,230,260,300,340,380.])
XX,YY=np.meshgrid(GX,GY,indexing='ij');SH=XX.shape+(len(GZ),)
def heff_map(xy,zr):
    """flat depth giving the same first seabed echo as the real map, on a 100 m grid of whale places, then spread to 25 m"""
    from scipy.ndimage import zoom,map_coordinates
    cx=np.arange(-1700,2301,100.);cy=np.arange(-1600,2101,100.);zz_=GZ[[1,4,7,10,13]];sx=np.arange(-1700,2301,50.);U,V=[q.ravel() for q in np.meshgrid(sx,np.arange(-1600,2101,50.),indexing='ij')];H=sb(M0[0]+U,M0[1]+V);k=H>25;U,V,H=U[k],V[k],H[k];b=xy-M0
    a=np.sqrt((U-b[0])**2+(V-b[1])**2+(H-zr)**2);E=np.zeros((len(cx),len(cy),len(zz_)))
    for j,z in enumerate(zz_):
        ok=H>z+3;hz=(H[ok]-z)**2
        for i,x in enumerate(cx):
            s=(a[ok][None]+np.sqrt((U[ok]-x)[None]**2+(V[ok][None]-cy[:,None])**2+hz[None])).min(1);r2=(x-b[0])**2+(cy-b[1])**2;E[i,:,j]=(np.sqrt(np.maximum(s**2-r2,0))+z+zr)/2
    ix=(GX+1700)/100;iy=(GY+1600)/100;iz=np.interp(GZ,zz_,np.arange(5));return map_coordinates(E,np.meshgrid(ix,iy,iz,indexing='ij'),order=1).astype(np.float32)
def geo(a):
    r,t=a;B=buoys(t);return (r,t),heff_map(B[r],DEP[r])
def late_early(t,m,Tm,B,r,He):
    """two log-likelihood terms on the grid for one microphone"""
    O,S,_=Tm;tl,yl=late(t,m);y=np.interp(TL,tl,yl);y=y-y.mean();V=(O@(y/np.sqrt((y**2).sum())).astype(np.float32)).reshape((len(H_),)+rr.shape)
    b=B-M0;d=np.hypot(XX-b[0],YY-b[1]);ir=np.clip(np.rint(np.log(np.maximum(d,1)/R_[0])/np.log(R_[-1]/R_[0])*(len(R_)-1)).astype(int),0,len(R_)-1);iz=np.abs(Z_[:,None]-GZ[None]).argmin(0)
    L=V[hix(He),ir[...,None],iz[None,None]];te,ye=early(t,m);ye=np.convolve(ye,np.ones(3)/3,'same');q=(np.sqrt(d[...,None]**2+(GZ+DEP[r])**2)-np.sqrt(d[...,None]**2+(GZ-DEP[r])**2))/C
    return L.astype(np.float32),np.interp(q,te,ye,left=0,right=0).astype(np.float32)
def direct(T,B,mics,sig=.0020):
    """median arrival differences, heavy tails"""
    if len(mics)<2:return np.zeros(SH,np.float32)
    Y=T[:,mics];R=np.median(Y-Y.mean(1,keepdims=True),0);t=np.stack([np.sqrt((XX-(B[r]-M0)[0])**2+(YY-(B[r]-M0)[1])**2)[...,None]**2+(GZ-DEP[r])**2 for r in mics]);t=np.sqrt(t)/C;t=t-t.mean(0);e=((t-R[:,None,None,None])/sig)**2
    return (-2.5*np.log1p(e/4)).sum(0).astype(np.float32)
DRY=None
def prior():
    global DRY
    if DRY is None:DRY=np.where(sb(M0[0]+XX,M0[1]+YY)[...,None]>GZ+3,0,-99).astype(np.float32)+np.log(np.gradient(GZ)/np.gradient(GZ).sum()).astype(np.float32)
    return DRY
def region(L,xy,p=.9):
    """area km2 of the smallest region holding share p; is xy inside; log density at xy; best place"""
    P=L-logsumexp(L);P=np.exp(logsumexp(P,axis=2));o=np.sort(P.ravel())[::-1];c=np.cumsum(o);n=int(np.searchsorted(c,p))+1;i=int(np.clip(np.rint((xy[0]-GX[0])/25),0,len(GX)-1));j=int(np.clip(np.rint((xy[1]-GY[0])/25),0,len(GY)-1))
    n0=P[max(0,i-1):i+2,max(0,j-1):j+2];b=np.unravel_index(P.argmax(),P.shape);return n*25*25/1e6,bool(n0.max()>=o[n-1]),float(np.log(n0.mean()+1e-9)),float(np.hypot(GX[b[0]]-xy[0],GY[b[1]]-xy[1]))
def load(part,kinds=('fwd',),every=30,seed=0,alltr=False):
    """list of whales in 30 s: arrival times, true place, and per microphone the echo terms for each kind (fwd, back, plant)"""
    if part=='practice':P=[x for x in pickle.load(open(SP+'fix.pkl','rb')) if not x[1]]
    else:P=pickle.load(open(SP+'truth.pkl','rb'))
    lab={(e[0],e[1]):i for i,t in enumerate([t for t in tracks(P) if len(t)>=2]) for e in t};J=[c for c in cases(P,every=every) if (c[0],c[1]) in lab];g=np.random.default_rng(seed)
    with ProcessPoolExecutor(8) as p:
        Y={k:list(p.map(prep,[(c,k=='fwd') for c in J])) for k in kinds};ts=sorted({(c[2],300*round((c[0]+15)/300)) for c in J});HE=dict(p.map(geo,ts))
    W={}
    for q in range(4):
        Tm=templates(DEP[q])
        for i,(w,k,r,o) in enumerate(J):
            if r!=q:continue
            u=W.setdefault((w,k),dict(w=w,k=k,tr=lab[w,k],q=o['q'],xy=o['q'][:2]-M0,T=o['T'],B=buoys(w+15),E={}))
            for kd in kinds:
                x=Y[kd][i]
                if x is None:continue
                m=plant(x,g) if kd.startswith('plant') else x['m'];u['E'][kd,r]=late_early(x['t'],m,Tm,u['B'][r],r,HE[r,300*round((w+15)/300)])
        del Tm
    return list(W.values())
