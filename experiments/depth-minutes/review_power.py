"""Checks made after the score, in an internal review by a second agent of the same kind: copied moves and a pull towards the other's depth, planted in the depth records

    review_power.py GOC
"""
# raw-depth planting for depth-minutes: whales' records shifted (link destroyed), effect put in 1-s depth, whole pipeline run
import sys,numpy as np
from concurrent.futures import ProcessPoolExecutor
import depth_minutes as d, tracks
f=np.load(sys.argv[1]+"/depth.npz"); G0=tracks.load(sys.argv[1]+"/gps.csv")
Z0={k[:-2]:(f[k],f[k[:-2]+"_z"].astype(float)) for k in f.files if k.endswith("_t") and k[:-2] in G0 and k[:3]=="440"}
E={w:d.bottoms(*Z0[w]) for w in Z0}
def sea(kind,g,seed,records=False):
    rng=np.random.default_rng(seed); ws=sorted(Z0)
    while True:
        s={w:int(rng.integers(-5400,5401)) for w in ws}
        if all(abs(s[a]-s[b])>1800 for i,a in enumerate(ws) for b in ws[i+1:] ): break
        # 8 whales can't all be 30 min apart easily: relax for whales of different groups
        gr=lambda w:w in("4400837","4405841","4405843","4405963")
        if all(abs(s[a]-s[b])>1800 for i,a in enumerate(ws) for b in ws[i+1:] if gr(a)==gr(b)): break
    Z={w:(Z0[w][0]+s[w],Z0[w][1].copy()) for w in ws}
    G={w:np.c_[G0[w][:,0]+s[w],G0[w][:,1:]] for w in ws}
    if g:
        # B = later name, follows A = earlier name; nearest-in-time overlap; only when within 5 km
        done=set()
        for i,a in enumerate(ws):
            for b in ws[i+1:]:
                for (ta,i1,j1,ka) in E[a]:
                    for n,(tb,i2,j2,kb) in enumerate(E[b]):
                        lo,hi=max(ta+s[a]+i1,tb+s[b]+i2),min(ta+s[a]+j1,tb+s[b]+j2)
                        if hi-lo<300 or (b,n) in done: continue
                        p,q=d.where(G[a],(lo+hi)/2),d.where(G[b],(lo+hi)/2)
                        if p is None or q is None or np.hypot(*(p-q))>=5: continue
                        done.add((b,n)); lo,hi=int(lo),int(hi); m=hi-lo
                        ia=ka+int(lo-(ta+s[a])); ib=kb+int(lo-(tb+s[b]))
                        za=Z[a][1]; zb=Z[b][1]
                        lag=120 if kind=="lag" else 0
                        if kind in("same","lag"):   # copies a share g of A's moves
                            x=za[ia-lag:ia-lag+m]; zb[ib:ib+m]+=g*(x-x[0])
                            zb[ib+m:kb+j2+1]+=g*(x[-1]-x[0])
                        else:                       # level: closes g of the gap per minute
                            off=0.; z0=zb[ib:ib+m].copy(); o=np.zeros(m)
                            for t in range(m):
                                off+=g/60*(za[ia+t]-(z0[t]+off)); o[t]=off
                            zb[ib:ib+m]=z0+o; zb[ib+m:kb+j2+1]+=off
                        # smooth return handled in the ascent
    if records: return Z,G
    N,D=d.news(Z); M=d.meets(D,N,G); r=[]
    for lag in (0,120):
        T=d.tables(d.both(M) if lag else M,N,lag); q=d.test(T,rng,299); r+=[q[0],q[1]<=.025,q[4]]
    return r
def go(a): return sea(*a)
if __name__=="__main__":
    n=60; C=[("same",0),("same",.1),("same",.2),("same",.3),("lag",.1),("lag",.2),("level",.05),("level",.1),("level",.2)]
    with ProcessPoolExecutor(3) as ex: r=np.array(list(ex.map(go,[(k,g,1000*i+j) for i,(k,g) in enumerate(C) for j in range(n)],chunksize=4)))
    for i,c in enumerate(C):
        q=r[i*n:(i+1)*n]; print(c,"same: mean r %.3f found %.2f (min %.0f) | lag: mean r %.3f found %.2f"%(q[:,0].mean(),q[:,1].mean(),q[:,2].mean(),q[:,3].mean(),q[:,4].mean()),flush=True)

    for g in (0,.05,.1):
        Z,G=sea('level',g,1,True); N,D=d.news(Z); rng=np.random.default_rng(2); print('direct test, one whale drawn to the other, share of the gap per minute',g)
        def cells(M):
            T=[]
            for a,m,b,n,dd in M:
                c=[]
                for i in [m]+[i for i in range(max(0,m-6),min(len(D[a]),m+7)) if i!=m]:
                    _,i1,j1,ka=D[a][i]; kb=D[b][n][3]
                    v=[(Z[a][1][ka+s+dd]-Z[b][1][kb+s],y) for s,y in N[b][n].items() if i1<=s+dd<=j1]
                    if len(v)>=3: c.append(np.array(v))
                    elif i==m: break
                if len(c)>=4: T.append(c)
            return T
        def slope(L,ctr):
            x=np.concatenate([np.c_[np.clip(q[:,0]-(q[:,0].mean() if ctr else 0),-150,150),q[:,1]] for q in L]); return x[:,0]@x[:,1]/(x[:,0]@x[:,0])

        for near in ((0,5),):
            T=cells(d.both(d.meets(D,N,G,near)))
            for ctr in (0,1):
                r=slope([c[0] for c in T],ctr); nu=np.array([slope([c[rng.integers(len(c))] for c in T],ctr) for _ in range(999)])
                print(near,"gap within meeting" if ctr else "gap","closes %.1f%% of the gap in 2 min; chance %.1f (sd %.1f) p %.3f"%(100*r,100*nu.mean(),100*nu.std(),(1+(nu>=r).sum())/1000),len(T))
