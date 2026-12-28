import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from core import *
import sys
from multiprocessing import Pool
LO,HI=6,100; tau=np.arange(LO,HI)
SM=np.exp(-.5*(np.arange(-12,13)/4.)**2);SM/=SM.sum()
cg=np.arange(20,75.1,.5); wd=9.
G=np.exp(-.5*((tau[:,None]-cg)/wd)**2)
def fit(r,w=None):
    """dip centre by template: r = const - a*gauss(c). returns c, relative depth"""
    g=G-G.mean(0); rr=r-r.mean(); a=-(rr@g)/(g**2).sum(0); gain=a*np.abs(a)*(g**2).sum(0)
    k=np.argmax(gain); return cg[k],a[k]
def cen(r,mid,half=22):   # centroid of deficit below own shoulder, window centred on the pooled dip, iterated
    for _ in range(8):
        k=np.abs(tau-mid)<=half; m=np.clip(np.quantile(r[k],.85)-r[k],0,None); mid=(m*tau[k]).sum()/m.sum()
    return mid
def hist(C,sel,key,nk,di,nd):
    s=sel[C['c']]; l=C['lag']; q=s&(l>=LO)&(l<HI)
    c=C['c'][q]
    H=np.bincount((di[c]*nk+key[c])*len(tau)+l[q]-LO,minlength=nd*nk*len(tau)).reshape(nd,nk,-1).astype(float)
    B=np.bincount(di[sel]*nk+key[sel],weights=C['base'][sel],minlength=nd*nk).reshape(nd,nk)
    return H,B
def slope(H,B,Dm,N):
    c=[];a=[];ce=[]
    for h,b in zip(H,B):
        r=np.convolve(h/b,SM,'same')/np.convolve(np.ones(len(h)),SM,'same'); u,v=fit(r); c.append(u);a.append(v);ce.append(cen(r,u))
    c=np.array(c); ce=np.array(ce); 
    return np.r_[np.polyfit(Dm,c,1)[0],np.polyfit(Dm,ce,1)[0],c,ce,a]
def pairs(C,gap=10):
    o=np.lexsort((C['D'],C['A'])); A=C['A'][o];D=C['D'][o]
    near=np.zeros(len(A));far=np.zeros(len(A)); dd=[]
    k=1
    while True:
        q=np.flatnonzero(A[k:]==A[:-k])
        if not len(q): break
        q=q[D[q+k]-D[q]>=gap]; near[q]+=1; far[q+k]+=1; dd.append(D[q+k]-D[q]); k+=1
    n2=np.zeros(len(A));f2=n2.copy(); n2[o]=near;f2[o]=far
    return n2,f2,np.concatenate(dd)
def phist(C,w,di,nd):
    l=C['lag'];q=(l>=LO)&(l<HI);c=C['c'][q]
    H=np.bincount(di[c]*len(tau)+l[q]-LO,weights=w[c],minlength=nd*len(tau)).reshape(nd,-1)
    return H,np.bincount(di,weights=w*C['base'],minlength=nd)
def f1(h,b):
    r=np.convolve(h/b,SM,'same')/np.convolve(np.ones(len(h)),SM,'same');u,v=fit(r);return u,cen(r,u),v
def run(C,boot=0,seed=0):
    ud,di=np.unique(C['day'],return_inverse=True);nd=len(ud)
    key=np.minimum(((C['D']-10)//5).astype(int),6);Dm=np.bincount(key,weights=C['D'])/np.bincount(key)
    H,B=hist(C,np.ones(len(key),bool),key,7,di,nd); N=None
    n2,f2,dd=pairs(C);Hn,Bn=phist(C,n2,di,nd);Hf,Bf=phist(C,f2,di,nd)
    def allf(w):
        s=slope(np.tensordot(w,H,1),w@B,Dm,N); a=f1(w@Hn,w@Bn);b=f1(w@Hf,w@Bf)
        return np.r_[s,b[0]-a[0],b[1]-a[1],a,b]
    e=allf(np.ones(nd)); rng=np.random.default_rng(seed)
    bs=[allf(np.bincount(rng.integers(0,nd,nd),minlength=nd).astype(float)) for _ in range(boot)]
    return e,np.array(bs),Dm,dd
def nul(s):
    t,x,y,tr=load();C=cases(shift(t,tr,np.random.default_rng(s)),x,y,tr);return run(C)[0]
if __name__=='__main__':
    t,x,y,tr=load();C=cases(t,x,y,tr);e,bs,Dm,dd=run(C,1000)
    q=np.percentile(bs,[2.5,97.5],axis=0)
    names=['slope template','slope centroid']+['tmpl %.1fkm'%d for d in Dm]+['cent %.1fkm'%d for d in Dm]+['depth %.1fkm'%d for d in Dm]+['pair diff tmpl','pair diff cent','near tmpl','near cent','near depth','far tmpl','far cent','far depth']
    with Pool(8) as p: N=np.array(p.map(nul,range(100,140)))
    print('pairs',len(dd),'mean distance difference',dd.mean())
    print('%-18s %7s [95%% days]        null mean, 2.5..97.5 of %d shifts'%('','est',len(N)))
    for i,n in enumerate(names): print('%-18s %7.2f [%.2f, %.2f]   %.2f  %.2f..%.2f'%(n,e[i],*q[:,i],N[:,i].mean(),*np.percentile(N[:,i],[2.5,97.5])))
