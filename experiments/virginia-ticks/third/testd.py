"""TEST D recount from energy-*.npz (own code)."""
import json, numpy as np, pathlib, sys
T=pathlib.Path(__import__('os').environ['TICKS'])/'third'; AT=np.arange(-11200,14400,8)/16.0   # ms
DUE={'VAC2018-510':(257,283),'VAC2019-510':(317,343)}
def load(kind):
    R,E,Q,M=[],[],[],[]
    for p in sorted(T.glob(f'energy-{kind}-*.json')):
        z=np.load(p.with_suffix('.npz')); R+=json.load(open(p)); E.append(z['E']); Q.append(z['Q']); M.append(z['M'])
    return R,np.concatenate(E),np.concatenate(Q),np.concatenate(M)
def dbl(r):
    x=[s for s in r['sets'] if s[1]!='usual'][0]; return x[3]>.2 and x[4]<.1
def rel(E,stat=0,which='energy'):
    """less the background (median from -200 to -25 ms), divided by the click"""
    p=E[:,stat]; b=np.median(p[:,(AT>=-200)&(AT<-25)],1); top=p[:,(AT>=-2.5)&(AT<12.5)].max(1)-b; return (p-b[:,None])/top[:,None], b/top
def weight(noise): w=1/noise**2; return np.minimum(w,4*np.median(w))
def pieces(a,lo,hi,ms=5):
    n=int((hi-lo)//ms); return np.stack([a[...,(AT>=lo+i*ms)&(AT<lo+(i+1)*ms)].mean(-1) for i in range(n)],-1)
def running(b): return (b[...,:-2]+b[...,1:-1]+b[...,2:])/3
def curve(a,w,lo=100,hi=420,cut=.05):
    c=running(pieces(np.clip(a,-1,cut),lo,hi)); return np.average(c,axis=0,weights=w), lo+7.5+5*np.arange(c.shape[1]), c
def scat(c): return 1.48*np.median(abs(c-np.median(c)))
def tell(name,a,noise,days,due,draws=4000,seed=11,cut=.05,quiet=False):
    w=weight(noise); c,mid,each=curve(a,w,cut=cut); i=int(c.argmax()); ins=due[0]<=mid[i]<=due[1]; inside=(mid>=due[0])&(mid<=due[1])
    rng=np.random.default_rng(seed); u,ix=np.unique(days,return_inverse=True); K=np.zeros((draws,len(u)));
    for d in range(draws): K[d]=np.bincount(rng.integers(len(u),size=len(u)),minlength=len(u))
    W=K[:,ix]*w; B=(W@each)/W.sum(1,keepdims=True); pos=mid[B.argmax(1)]; hit=np.mean((pos>=due[0])&(pos<=due[1]))
    print(f"{name}: {len(a)} trains, {len(u)} days. Highest at {mid[i]:.1f} ms, {(c[i]-np.median(c))/scat(c):.1f} scatters, {10*np.log10(max(c[i],1e-9)):.1f} dB: {'inside' if ins else 'outside'} {due}. Best inside the window: {mid[inside][c[inside].argmax()]:.1f} ms, {(c[inside].max()-np.median(c))/scat(c):.1f} scatters. "
          f"Days drawn again: inside in {hit:.1%} (window is {inside.mean():.1%} of the places). Next highest away from it: "+", ".join(f"{mid[j]:.0f} ({(c[j]-np.median(c))/scat(c):.1f})" for j in [k for k in np.argsort(-c) if abs(k-i)>3][:3]))
    return c,mid,hit
if __name__=='__main__':
    R,E,Q,_=load('fresh'); ok=np.array([dbl(r) for r in R]); print(len(R),'fresh trains,',ok.sum(),'double')
    used={(r['recorder'],r['recording'][:8]) for r in load('old')[0]}
    for n,due in DUE.items():
        m=ok&np.array([r['recorder']==n for r in R]); print(n,'trains of the test',sum(r['recorder']==n for r in R),'double',m.sum()); days=np.array([r['recording'][:8] for r in R])
        new=np.array([(r['recorder'],r['recording'][:8]) not in used for r in R])
        for lab,Z in (('energy',E),('matched filter with the mean click',Q)):
            for st,sn in ((0,'median of clicks'),(1,'mean of clicks')):
                a,noise=rel(Z,st); tell(f' {lab}, {sn}, all',a[m],noise[m],days[m],due)
                if st==0:
                    if (m&new).sum()>=5: tell(f' {lab}, {sn}, days not used before',a[m&new],noise[m&new],days[m&new],due)
                    if (m&~new).sum()>=5: tell(f' {lab}, {sn}, days used before',a[m&~new],noise[m&~new],days[m&~new],due)
