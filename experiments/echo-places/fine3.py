"""Does the 25 m grid make 'three microphones alone' look bad? The same clicks and echo terms with the arrival times on a 5 m grid and 5 m in depth.
fine3.py EXCERPT STRETCH MID"""
import os,csv,sys
D=os.path.dirname(os.path.abspath(__file__));os.environ['NORWAY_FILE']=sys.argv[1] if len(sys.argv)>1 else '';os.environ['NORWAY_MID']=sys.argv[3] if len(sys.argv)>3 else '1050'
from whale3 import *;import whale_fast,h5py;from concurrent.futures import ThreadPoolExecutor
from scipy.ndimage import zoom
def patch(f):
    b=f['seabed_depth_m'];i,j=[int(v) for v in ((b.attrs['corner_xy_m']+[10000,30000])/10).round()];A=np.zeros((i+b.shape[0],j+b.shape[1]),np.float32);A[i:,j:]=b[:];whale_fast.BATH[0]=A
N=5;gx=np.arange(GX[0],GX[-1]+.1,25/N);gy=np.arange(GY[0],GY[-1]+.1,25/N);gz=np.arange(5,381,5.);wz=np.gradient(gz)/np.gradient(gz).sum()
def lin(E,z):
    """25 m grid (x,y) and GZ depth to 5 m at depth z, linear"""
    k=min(np.searchsorted(GZ,z,'right')-1,len(GZ)-2);w=(z-GZ[k])/(GZ[k+1]-GZ[k]);e=E[...,k]*(1-w)+E[...,k+1]*w
    ix=np.minimum(np.arange(len(gx))//N,len(GX)-2);fx=(np.arange(len(gx))/N-ix)[:,None];iy=np.minimum(np.arange(len(gy))//N,len(GY)-2);fy=np.arange(len(gy))/N-iy
    e=e[ix]*(1-fx)+e[ix+1]*fx;return (e[:,iy]*(1-fy)+e[:,iy+1]*fy).astype(np.float32)
def fine(T,B,s,Es,sea):
    X=[gx-(B[r]-M0)[0] for r in s];Y=[gy-(B[r]-M0)[1] for r in s];R=np.median(T[:,s]-T[:,s].mean(1,keepdims=True),0);h=[(x[:,None]**2+y[None]**2).astype(np.float32) for x,y in zip(X,Y)];P=[np.zeros((len(gx),len(gy)),np.float64) for _ in Es]
    for z,w in zip(gz,wz):
        t=np.stack([np.sqrt(q+np.float32((z-DEP[r])**2)) for q,r in zip(h,s)])/C;t-=t.mean(0);L=(-2.5*np.log1p(((t-R[:,None,None])/.002)**2/4)).sum(0);dry=sea<=z+3
        for p,E in zip(P,Es):
            q=np.exp(L+(0 if E is None else .3*lin(E,z))-(0 if E is None else 0),dtype=np.float64)*w;q[dry]=0;p+=q
    return P
def look(P,xy):
    P=P/P.sum();c=P[:len(gx)//N*N,:len(gy)//N*N].reshape(len(gx)//N,N,len(gy)//N,N).sum((1,3))   # 25 m squares for the area
    o=np.sort(c.ravel())[::-1];n=int(np.searchsorted(np.cumsum(o),.9))+1;i,j=[int((v-g[0])//25) for v,g in zip(xy,(gx,gy))];b=np.unravel_index(P.argmax(),P.shape);X=(P.sum(1)@gx,P.sum(0)@gy)
    return float(np.hypot(gx[b[0]]-xy[0],gy[b[1]]-xy[1])),bool(c[i,j]>=o[n-1]),n*625/1e6
if __name__=='__main__':
    st=sys.argv[2];f=h5py.File(sys.argv[1],'r');patch(f);sea=whale_fast.sb(M0[0]+gx[:,None],M0[1]+gy[None]).astype(np.float32);Rw=[r for r in csv.DictReader(open(os.path.join(D,'picks.csv'))) if r['stretch']==st];K={}
    for c in csv.DictReader(open(os.path.join(D,'pick_clicks.csv'))):
        if c['stretch']==st and c['heard_by']=='three':K.setdefault(c['pick'],[]).append([float(c[r] or 'nan') for r in RR])
    T={q:templates(DEP[q]) for q in range(4)};H={};J=[]
    for r in Rw:
        w=int(r['second_from']);s=[ 'ABCD'.index(c) for c in r['microphones']];B=buoys(w+15);t5=300*round((w+15)/300);E=[None]
        for kind in('before','after'):
            L=0
            for q in s:
                if (q,t5) not in H:H[q,t5]=geo((q,t5))[1]
                e=f[f"pick{int(r['pick']):02d}/{RR[q]}/{kind}"];l=late_early(np.linspace(e.attrs['t0'],e.attrs['t1'],e.shape[0]),e[:].astype(float),T[q],B[q],q,H[q,t5]);L=L+B1*l[0]+B2*l[1]
            E.append(L)
        J.append((np.array(K[r['pick']]),B,s,E,sea,np.array([float(r['fix_x_m']),float(r['fix_y_m'])])-M0,int(r['track'])))
    del T
    def one(j):P=fine(*j[:5]);return [j[6]]+[v for p in P for v in look(p,j[5])]
    with ThreadPoolExecutor(6) as p:O=np.array(list(p.map(one,J)),float)
    t=np.unique(O[:,0]);m=lambda c,k=200:np.array([(O[O[:,0]==u][:,c]<k).mean() for u in t]);md=lambda c:np.mean([np.median(O[O[:,0]==u][:,c]) for u in t]);h=lambda c:np.mean([O[O[:,0]==u][:,c].mean() for u in t]);rg=np.random.default_rng(0)
    print(st,len(O),'picks',len(t),'tracks | 5 m grid, within 200 m: alone %.2f control %.2f echoes %.2f | miss %.0f %.0f %.0f m | exact 25 m square %.2f %.2f %.2f | area %.4f %.4f %.4f km2'%tuple([m(c).mean() for c in(1,4,7)]+[md(c) for c in(1,4,7)]+[h(c) for c in(2,5,8)]+[h(c) for c in(3,6,9)]))
    for k in(50,100,200):
        a,c=m(7,k)-m(1,k),m(7,k)-m(4,k);b=lambda v:np.quantile([v[rg.integers(len(v),size=len(v))].mean() for _ in range(5000)],[.025,.975]).round(2);lo=lambda v:(v.sum()-v.max())/(len(v)-1);print(f'  within {k} m: %.2f %.2f %.2f'%(m(1,k).mean(),m(4,k).mean(),m(7,k).mean()),'| gain over alone %.2f'%a.mean(),b(a),'lowest %.2f'%lo(a),'| over control %.2f'%c.mean(),b(c),'lowest %.2f'%lo(c))
    np.save(f'fine_{st}.npy',O)
