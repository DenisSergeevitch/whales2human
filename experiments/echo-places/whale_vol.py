"""Score volume over seabed depth H, distance, whale depth for one buoy; then three ways to choose H from the map."""
import sys,pickle;from whale_fit import *
from concurrent.futures import ProcessPoolExecutor
R_=np.geomspace(200,5000,100);Z_=np.arange(10,391,15.);H_=np.arange(20,451,10.);AZ=np.arange(0,360,15)*np.pi/180
rr,zz=np.meshgrid(R_,Z_,indexing='ij')
def volume(t,m,zr,w=.25,width=.010):
    tl,yl=late(t,m);yl=yl-yl.mean();ny=np.sqrt((yl**2).sum());te,ye=early(t,m);ye=np.convolve(ye,np.ones(3)/3,'same');V=np.full((len(H_),)+rr.shape,-9.,np.float32)
    for h,H in enumerate(H_):
        if H<=zr:continue
        q=bounces(rr,zz,zr,H)/C;T=np.zeros(rr.shape+tl.shape,np.float32)
        for k in(1,2,3,4):T=np.maximum(T,np.exp(-.5*((tl-q[k][...,None]-width*.7)/width)**2)*(1 if k in(1,3) else .8))
        T-=T.mean(-1,keepdims=True);n=np.sqrt((T**2).sum(-1));s=np.where(n>1,(T@yl)/(n*ny+1e-9),0)+w*np.interp(q[0],te,ye,left=0,right=0)/3
        s[zz>=H]=-9;V[h]=s
    return V
def hix(H):return np.clip(np.rint((np.asarray(H)-H_[0])/10).astype(int),0,len(H_)-1)
def pick(S):
    i,j=np.unravel_index(S.argmax(),S.shape);return float(R_[i]),float(Z_[j]),float(S[i,j])
def answers(V,xy,q):
    """under = depth under the buoy; map = map known, direction not; dir = direction known too"""
    ri=np.arange(len(R_));under=V[hix(seabed(*xy)+.5)]
    A=np.array([[float(seabed(xy[0]+r/2*np.cos(a),xy[1]+r/2*np.sin(a)))+.5 for r in R_] for a in AZ]);A=np.nan_to_num(A,nan=0)
    M=np.max([np.where((A[k]>25)[:,None],V[hix(A[k]),ri],-9) for k in range(len(AZ))],0)
    b=np.arctan2(q[1]-xy[1],q[0]-xy[0]);D=np.array([float(seabed(xy[0]+r/2*np.cos(b),xy[1]+r/2*np.sin(b)))+.5 for r in R_]);D=np.nan_to_num(D,nan=0)
    return dict(under=pick(under),map=pick(M),dir=pick(np.where((D>25)[:,None],V[hix(D),ri],-9)))
def job(a):
    w,k,r,o=a;t,S=stack(r,o['T'][:,r])
    if len(S)<8:return None
    m=np.median(S,0);B=buoys(w+15)[r];d=float(np.hypot(*(B-o['q'][:2])));f=answers(volume(t,m,DEP[r]),B,o['q']);b=answers(volume(-t[::-1],m[::-1],DEP[r]),B,o['q'])
    return dict(w=w,k=k,r=r,d=d,q=o['q'],n=len(S),sd=float(np.hypot(*o['sd'][:2])),f=f,b=b)
def cases(R,n=15,sd=100,every=30):return [(w,k,r,o) for w,s,O in R if not s for k,o in enumerate(O) if o['n']>=n and np.hypot(*o['sd'][:2])<sd and w%every==0 for r in range(4)]
if __name__=='__main__':
    SP=__import__('os').environ.get('ECHO_DATA','data')+'/';R=pickle.load(open(SP+'fix.pkl','rb'))
    with ProcessPoolExecutor(8) as p:X=[x for x in p.map(job,cases(R)) if x]
    pickle.dump(X,open(SP+'vol.pkl','wb'));d=np.array([x['d'] for x in X]);r=np.array([x['r'] for x in X])
    c=max((np.abs(g/d-1)<.2).mean() for g in np.geomspace(300,4000,200));print(len(X),'cases, best constant',c.round(2))
    for v in('under','map','dir'):
        g=np.array([x['f'][v] for x in X]);b=np.array([x['b'][v] for x in X]);ok=np.abs(g[:,0]/d-1)<.2;mk=np.quantile(b[:,2],.95);k=g[:,2]>mk
        print(v,'right',ok.mean().round(2),'median err',np.median(np.abs(g[:,0]/d-1)).round(2),'by buoy',[float(ok[r==i].mean().round(2)) for i in range(4)],'backward right',(np.abs(b[:,0]/d-1)<.2).mean().round(2),'mark',mk.round(2),'answered',k.sum(),'right',ok[k].mean().round(2) if k.any() else '')
