"""Place whales from click trains at four buoys. Windows of 30 s, step 15. Returns list of fixes; clicks per buoy for each."""
import numpy as np,itertools,h5py
from scipy.optimize import least_squares
import os;F=os.environ.get('NORWAY_FILE',os.path.join(os.environ.get('ECHO_DATA','data'),'2024-01-01--17-01-42--00-25-39.hdf5'));RR=('Rec-A','Rec-B','Rec-C','Rec-D');C=1472.;PR=list(itertools.combinations(range(4),2));DEP=np.array([10.2,19.1,19.4,9.6]);WD=(20,80,150,220,290)
def buoys(t):
    with h5py.File(F,'r') as f:return np.array([[float(np.interp(t,np.arange(len(f['recorders'][r]['track'][c])),f['recorders'][r]['track'][c][:])) for c in 'xy'] for r in RR])
def tt(q,B):return np.sqrt((B[:,0]-q[...,0:1])**2+(B[:,1]-q[...,1:2])**2+(DEP-q[...,2:3])**2)/C
def hist(X):
    H=[]
    for i,j in PR:
        a,b=X[i],X[j];d=(b[:,1][None]-a[:,1][:,None]).ravel();q=np.minimum(np.log(a[:,2])[:,None],np.log(b[:,2])[None]).ravel();k=np.abs(d)<.8
        h=np.convolve(np.bincount(((d[k]+.8)/.001).astype(int),q[k],1601),np.ones(3),'same')[:1601];m=np.median(h);H.append(np.minimum((h-m)/(1.48*np.median(np.abs(h-m))+1e-9),25))
    return np.array(H)
def grid(B,half=5000,step=50,z=WD):
    m=B.mean(0);g=np.arange(-half,half+1,step);G=np.stack(np.meshgrid(m[0]+g,m[1]+g,z,indexing='ij'),-1).reshape(-1,3);T=tt(G,B);return G,np.stack([T[:,j]-T[:,i] for i,j in PR],1)
def fix(X,B,G,D,nmax=6,back=False):
    """X list of 4 arrays (buoy,t,height). Greedy: best place, its clicks, refine, take them out, repeat."""
    from scipy.ndimage import maximum_filter1d
    X=[x.copy() for x in X];out=[]
    for _ in range(nmax):
        H=hist(X);L=[maximum_filter1d(h,15) for h in H];s=sum(np.minimum(L[k][np.clip(((D[:,k]+.8)/.001).round().astype(int),0,1600)],12) for k in range(6));o=int(s.argmax());q=G[o].copy();sc=float(s[o]);n=0
        for tol in(.012,.006,.003,.002):
            t=tt(q[None],B)[0];M=[]                                            # clicks heard at all four (or three)
            E=[x[:,1]-t[k] for k,x in enumerate(X)];ref=np.sort(np.concatenate(E));lab=np.concatenate([np.full(len(e),k) for k,e in enumerate(E)]);od=np.argsort(np.concatenate(E),kind='stable');lab=lab[od];idx=np.concatenate([np.arange(len(e)) for e in E])[od]
            i=0
            while i<len(ref):
                j=np.searchsorted(ref,ref[i]+2*tol);u=lab[i:j]
                if len(set(u))==4:
                    w=[idx[i:j][u==k][X[k][idx[i:j][u==k],2].argmax()] for k in range(4)];M.append(w);i=j
                else:i+=1
            if len(M)<8:n=0;break
            Y=np.array([[X[k][w[k],1] for k in range(4)] for w in M]);R=Y-Y.mean(1,keepdims=True)
            f=lambda p:np.concatenate([((R-(lambda v:v-v.mean())(tt(np.array(p)[None],B)[0]))*C/1.5).ravel(),[(p[2]-150)/200]])
            r=least_squares(f,q,loss='soft_l1',bounds=([-1e5,-1e5,1],[1e5,1e5,400]),x_scale=[100,100,50]);q=r.x;n=len(M)
        if n<8:
            # take this peak out only by stopping: nothing more is clear
            break
        J=np.linalg.pinv(r.jac.T@r.jac);res=np.median(np.abs(R-(lambda v:v-v.mean())(tt(q[None],B)[0])))*C
        # systematic 2 m per buoy position -> spread of place by perturbing buoys
        g=np.random.default_rng(0);S=[]
        for _ in range(12):
            Bp=B+g.normal(size=B.shape)*2;fp=lambda p:np.concatenate([((np.median(R,0)-(lambda v:v-v.mean())(tt(np.array(p)[None],Bp)[0]))*C/1.5),[(p[2]-150)/200]]);S.append(least_squares(fp,q,bounds=([-1e5,-1e5,1],[1e5,1e5,400]),x_scale=[100,100,50]).x)
        out.append(dict(q=q,score=sc,n=n,res=float(res),sd=np.std(S,0),T=Y))
        for k in range(4):X[k]=np.delete(X[k],[w[k] for w in M],0)
    return out
