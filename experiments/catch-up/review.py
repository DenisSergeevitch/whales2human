"""Checks made after the score, in an internal review by a second agent of the same kind: following planted in the dive table, whole or rare, and the yardstick by distance

    review.py GOC
"""
# catch-up: plant in hunting depths, true time order; also rare full following; yardstick by distance
import sys,numpy as np
from concurrent.futures import ProcessPoolExecutor
import catch_up as c
D,G=c.get(sys.argv[1]); z={w:np.log(v[:,2]) for w,v in D.items()}; R=c.rows(D,G); RT=sorted(R,key=lambda r:D[r[0]][r[1],0])
def sea(a):
    share,rare,seed=a; rng=np.random.default_rng(seed); t={w:v.copy() for w,v in c.turn(z,rng).items()}
    for b,j,x,i in RT:
        if rare:
            if rng.random()<rare: t[b][j]=t[x][i]
        else: t[b][j]+=share*(t[x][i]-t[b][j])
    q=c.test(R,t,rng,199); return share,rare,q[0],q[1],q[2]<=.05
if __name__=="__main__":
    C=[(0,0),(.05,0),(.1,0),(.15,0),(.2,0),(0,.1),(0,.2)]; n=120
    with ProcessPoolExecutor(3) as ex: o=np.array(list(ex.map(sea,[(s,r,10000*i+j) for i,(s,r) in enumerate(C) for j in range(n)],chunksize=8)))
    for i,(s,r) in enumerate(C):
        q=o[i*n:(i+1)*n]; print(f"share {s} rare {r}: weight {q[:,2].mean():+.3f} (sd {q[:,2].std():.3f}) partial r {q[:,3].mean():+.3f} found {q[:,4].mean():.2f}")
    rng=np.random.default_rng(1)
    for lab,near in (("0-1",(0,1)),("1-5",(1,5)),("5-20",(5,20)),("20-300",(20,300))):
        X=c.rows(D,G,near=near,during=True); q=c.test(X,z,rng,999); print("same-time yardstick",lab,"km: weight %+.2f r %+.3f p %.3f null %.3f to %.3f"%q,len(X))
    # leave out pairs: yardstick
    X=c.rows(D,G,during=True)
    same=[x for x in X if D[x[2]][x[3],0]<D[x[0]][x[1],0]]; oth=[x for x in X if D[x[2]][x[3],0]>=D[x[0]][x[1],0]]
    for l,Y in (("A went first",same),("B went first",oth)): print("yardstick",l,"weight %+.2f r %+.3f p %.3f null %.3f to %.3f"%c.test(Y,z,rng,999),len(Y))
