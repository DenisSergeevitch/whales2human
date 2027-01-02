"""Checks made after the score, in an internal review by a second agent of the same kind: shorter ascents planted in the dive table, rare hurrying, and a companion on its way up

    review.py GOC
"""
# rise-faster: plant in the dive table (arrival times), chronologically, own past + cues recomputed
import sys,numpy as np
from concurrent.futures import ProcessPoolExecutor
import rise
U,G=rise.get(sys.argv[1]); R=rise.rows(U,G)
def sea(a):
    size,seed,mode=a; rng=np.random.default_rng(seed)
    b=rise.shifts(U,R,rng); V={w:u.copy() for w,u in U.items()}
    comp={(w,j):c for w,j,c in R}
    ev=sorted((V[w][j,1]-b[w],w,j) for w in V for j in range(len(V[w])))   # cue compares at T_b + shift[a]-shift[b] in A's clock => common time = t - shift
    rows=[]
    near={w:sorted({x for (q,j),c in comp.items() if q==w for x in c}) for w in V}
    for T,w,j in ev:
        if size and (w,j) in comp:
            x=0
            for c in comp[w,j]:
                for k in (1,2):
                    d=T-(V[c][:,k]-b[c]); x|=bool(((d>=0)&(d<=600)).any())
            if x: V[w][j,2]=V[w][j,1]+(V[w][j,2]-V[w][j,1])*(1-size)
    r,p,*_=rise.test(V,R,rng,199,base=b)
    return size,np.exp(r)-1,p<=.05
if __name__=="__main__":
    n=200
    with ProcessPoolExecutor(3) as ex: o=np.array(list(ex.map(sea,[(s,100000*i+j,0) for i,s in enumerate((0,.05,.1,.15)) for j in range(n)],chunksize=8)))
    for s in (0,.05,.1,.15):
        q=o[o[:,0]==s]; print(f"rise planted {s:.0%}: mean estimate {q[:,1].mean():+.1%} sd {q[:,1].std():.1%} found {q[:,2].mean():.2f} of {len(q)}")
    rng=np.random.default_rng(4)
    # companion on its way up now (left the bottom, not yet at 10 m)
    def cue(U,R,shift=None,ahead=600,what=0):
        x=np.zeros(len(R))
        for n,(b,j,c) in enumerate(R):
            for a in c:
                s=U[b][j,1]+(shift[a]-shift[b] if shift else 0); i=np.searchsorted(U[a][:,1],s,"right")-1
                if i>=0 and s<U[a][i,2]: x[n]=1
        return x
    old=rise.cue; rise.cue=cue
    b,p,m,lo,k=rise.test(U,R,rng,1999); print("companion on the way up now: %+.1f%% chance %+.1f (from %+.1f) p %.3f n %d"%(100*np.expm1(b),100*np.expm1(m),100*np.expm1(lo),p,k))
    rise.cue=old
    # rare hurry: 12 of the cued ascents 30% shorter
    h=[];
    y,_=rise.own(U,R)
    for s in range(60):
        base=rise.shifts(U,R,rng); x=old(U,R,base); i=rng.choice(np.flatnonzero(x),12,replace=False); y2=y.copy(); y2[i]+=np.log(.7)
        h.append(rise.test(U,R,rng,199,y=y2,base=base)[1]<=.05)
    print("12 ascents 30%% shorter: found %.2f"%np.mean(h))
