"""ray_check.py: Bahamas whale placed from direct arrivals only (4 microphones), straight rays v bent rays; then the unused surface echoes"""
import numpy as np;from scipy.optimize import least_squares
Pm=dict(G=(10658.04,-14953.63,1530.55),H=(12788.99,-11897.12,1556.14),I=(14318.86,-16189.18,1553.58),J=(8672.59,-18064.35,1361.93));Pm={k:np.array(v) for k,v in Pm.items()}
Z=dict(np.load('../cache/echo5/single5.npz'));t=Z['C'];W=np.loadtxt('../cache/count/water_autec.txt');DZ=5.;zc=np.arange(DZ/2,2000,DZ);cc=np.interp(zc,W[:,0],W[:,1])
CA=np.cos(np.radians(np.r_[np.linspace(.02,30,500),np.linspace(30.1,89.95,300)]))[:,None]
def leg(a,b,cm):   # horizontal way and time of every ray between depths a<b
    n0,n1=int(a//DZ),int(np.ceil(b/DZ));z0=np.arange(n0,n1)*DZ;h=np.minimum(z0+DZ,b)-np.maximum(z0,a);c=cc[n0:n1];p=CA/cm;q=np.sqrt(np.maximum(1-(p*c)**2,1e-9));return (h*p*c/q).sum(1),(h/(c*q)).sum(1)
def top(a,b):return cc[int(a//DZ):int(np.ceil(b/DZ))].max()
def tt(r,z,m,echo,mode):
    if mode!='bent':return np.hypot(r,(m+z) if echo else m-z)/mode
    if echo:cm=top(0,max(z,m));a,b=leg(0,z,cm),leg(0,m,cm);R,T=a[0]+b[0],a[1]+b[1]
    else:cm=top(min(z,m-1),m);R,T=leg(min(z,m-1),m,cm)
    if r>R[0]:return T[0]+(r-R[0])/cm
    return np.interp(r,R[::-1],T[::-1])
def fit(i,mode,x0=None):
    def f(u):
        v=u*[1000,1000,100];a={k:tt(np.hypot(*(Pm[k][:2]-v[:2])),np.clip(v[2],5,1350),Pm[k][2],0,mode) for k in 'GHIJ'};return np.r_[[(a[k]-a['I']-Z['dI'+k][i])/.004 for k in 'GHJ'],max(0,5-v[2])/10,max(0,v[2]-1350)/10]
    B=None
    for s in([x0] if x0 is not None else [(x,y,z) for x in(9,11,13) for y in(-18,-16,-14) for z in(3,7,11)]):
        r=least_squares(f,s,max_nfev=40)
        if B is None or r.cost<B.cost:B=r
    return B.x*[1000,1000,100],B.cost
if __name__=='__main__':
    idx=np.flatnonzero(t<=580)[::3]
    for mode in(1485.,1495.,'bent'):
        V=[];C=[];x=None
        for i in idx:v,c=fit(i,mode,x);x=v/[1000,1000,100];V.append(v);C.append(c)
        V=np.array(V);C=np.array(C);g=C<5;o={k:np.median([(Z['e'+k][i]-tt(np.hypot(*(Pm[k][:2]-v[:2])),v[2],Pm[k][2],1,mode)+tt(np.hypot(*(Pm[k][:2]-v[:2])),v[2],Pm[k][2],0,mode))*1e3 for i,v in zip(idx[g],V[g])]).round(1) for k in 'GHIJ'};print(mode,'placed',g.sum(),'of',len(idx),'fit',np.median(C).round(2),'depth',np.median(V[g,2]).round(0),'echo measured minus predicted, ms',o)
