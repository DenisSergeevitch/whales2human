import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from est import *
# Recorder explanation: a fixed blind time after A's sound reaches the array would follow a=(d(A,ctr)-d(B,ctr)), not D alone.
t,x,y,tr=load();C=cases(t,x,y,tr);A=C['A'];D=C['D']
s=[];X=C['x'];Y=C['y']
bx=np.empty(len(A));by=bx.copy()
st=np.r_[0,np.flatnonzero(np.diff(C['tr']))+1];en=np.r_[st[1:],len(X)]
for b in np.unique(C['B']):
    k=C['B']==b;q=slice(st[b],en[b]);bx[k]=np.interp(C['tA'][k],C['t'][q],X[q]);by[k]=np.interp(C['tA'][k],C['t'][q],Y[q])
def prof(m):
    q=m[C['c']]&(C['lag']>=LO)&(C['lag']<HI);return f1(np.bincount(C['lag'][q]-LO,minlength=len(tau)).astype(float),C['base'][m].sum())
# array centre unknown: use median call position, and also a line-shaped array via nearest of 5 points along y
rA=np.hypot(X[A],Y[A]);rB=np.hypot(bx,by);a=rA-rB
print('distance bin; B inward (rB+8<rA), similar, B outward: mean D, mean a, n, template s, centroid s, depth')
for lo,hi in((10,18),(18,26),(26,35),(35,45)):
    d=(D>=lo)&(D<hi)
    for n,m in(('in',a>8),('same',np.abs(a)<=8),('out',a<-8)):
        m=m&d;print(lo,hi,n,'%.1f %.1f %d'%(D[m].mean(),a[m].mean(),m.sum()),np.round(prof(m),2))
# regression over cells of D x a
ud,di=np.unique(C['day'],return_inverse=True)
ek=np.minimum((D-10)//7,4).astype(int);ak=np.digitize(a,[-12,-4,4,12]);k=ek*5+ak
H,B=hist(C,np.ones(len(D),bool),k,25,di,len(ud));n=np.bincount(k,minlength=25)
md=np.bincount(k,D,25)/np.maximum(n,1);ma=np.bincount(k,a,25)/np.maximum(n,1);ok=n>2500
def reg(w):
    h=np.tensordot(w,H,1);b=w@B;c=np.array([f1(h[i],b[i])[0] for i in np.flatnonzero(ok)])
    W=np.sqrt(n[ok]);M=np.c_[np.ones(ok.sum()),md[ok],ma[ok]];return np.linalg.lstsq(M*W[:,None],c*W,rcond=None)[0]
rng=np.random.default_rng(1);nd=len(ud);bs=np.array([reg(np.bincount(rng.integers(0,nd,nd),minlength=nd).astype(float)) for _ in range(400)])
print('dip = t0 + s*D + q*a:',reg(np.ones(nd)),np.percentile(bs,[2.5,97.5],axis=0),'cells',ok.sum())
# robustness: years, zero base dropped, other call-count limits
yr=C['tA'].astype('datetime64[s]').astype('datetime64[Y]').astype(int)+1970
key=np.minimum(((D-10)//5).astype(int),6)
def sl(m): 
    H,B=hist(C,m,key,7,np.zeros(len(D),int),1);return slope(H[0],B[0],np.bincount(key[m],D[m])/np.bincount(key[m]),None)
for v in np.unique(yr): 
    m=yr==v
    if m.sum()>15000: print(v,m.sum(),np.round(sl(m)[:9],2))
print('zero base dropped',np.round(sl(C['base']>0)[:9],2))
