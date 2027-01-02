"""python3 row.py IN.pk OUT.pk: adds to each find: how many clicks of the same voice go on at the same pace before and after it (a cut from a long row), and whether it is the echo of a louder call"""
import hide2,sys,pickle,glob,numpy as np,coda,coda5,coda6,time
from numba import njit
from multiprocessing import get_context
@njit(cache=True)
def go(X,t,s,S,side):
    """walks outward from the find, each step .6 to 1.6 of the gap before, within 5 dB, alike to the nearest three so far; at most 30"""
    n=len(t); c=len(S); Q=np.zeros(c+31,np.int64); m=c
    for k in range(c): Q[k]=S[k] if side>0 else S[c-1-k]
    while m<c+30:
        a=Q[m-1]; g=abs(t[a]-t[Q[m-2]]); b=.4; q=-1; j=a+side
        while 0<=j<n and abs(t[j]-t[a])<=1.6*g:
            if abs(t[j]-t[a])>=.6*g and abs(s[j]-s[a])<=5.:
                v=0.
                for x in range(3): v+=coda._l(X,j,Q[m-1-x])/3
                if v>b: b=v; q=j
            j+=side
        if q<0: break
        Q[m]=q; m+=1
    return m-c
@njit(cache=True)
def copy(t,s,S,tol=.002):
    """largest share of the clicks that follow, by one and the same delay of 1 to 450 ms, a click at least 2 dB louder"""
    best=0.; j=S[0]-1; c=len(S)
    while j>=0 and t[S[0]]-t[j]<.45:
        d=t[S[0]]-t[j]
        if d>.001 and s[j]>=s[S[0]]+2:
            m=0
            for x in range(c):
                u=t[S[x]]-d; i=np.searchsorted(t,u-tol); ok=False
                while i<len(t) and t[i]<=u+tol:
                    if s[i]>=s[S[x]]+2: ok=True
                    i+=1
                m+=ok
            best=max(best,m/c)
        j-=1
    return best
def one(a):
    f,d=a; o=pickle.load(open(f,"rb"))
    for kind,pr in dict(real=lambda:coda5.prep(o["clicks"]["none"],o["L"]["none"]),dealt=lambda:coda5.prep_dealt(o["clicks"]["none"],o["L"]["none"]),bare=lambda:coda5.prep(o["clicks"]["bare"],o["L"]["bare"])).items():
        pr=pr()
        if not pr: continue
        z,C,A,B=pr; t,s=z["t"],z["s"].astype("f8")
        for v in("click","ground"):
            X=coda5.mix(C,A,B,coda6.U[v])
            for r in d["var"][v][kind]: S=np.array([int(np.abs(t-x).argmin()) for x in r["T"]],np.int64); r["row"]=(go(X,t,s,S,-1),go(X,t,s,S,1)); r["copy"]=copy(t,s,S)
    return d
if __name__=="__main__":
    c=time.time(); D=pickle.load(open(sys.argv[1],"rb")); H={}
    for f in glob.glob(f"WORK/{sys.argv[3]}*.pkl"): o=pickle.load(open(f,"rb")); H[o["kind"],o["host"]]=f
    with get_context("fork").Pool(4) as p: pickle.dump(p.map(one,[(H[d["kind"],d["host"]],d) for d in D],1),open(sys.argv[2],"wb"))
    print(len(D),round(time.time()-c),"s")
