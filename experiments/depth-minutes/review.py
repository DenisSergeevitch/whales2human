"""Checks made after the score, in an internal review by a second agent of the same kind: why the two programs differ, and a direct test of a pull towards the other's depth

    review.py GOC
"""
# second program's statistic; swap null (neighbouring dives at same time since start) and shift null; split by shoulder windows
import sys,itertools,numpy as np
from scipy.stats import rankdata
f=np.load(sys.argv[1]+"/depth.npz"); rng=np.random.default_rng(1)
GR=((["4400837","4405841","4405843","4405963"],1175212800),(["4405883","4405910"],1175990400))
def table(w,end):
    t,z=f[w+"_t"],f[w+"_z"]; t,z=t[t<end],z[t<end]
    e=np.flatnonzero(np.diff(np.r_[0,(z>=10).astype(int),0])); D=[]
    for a,b in zip(e[::2],e[1::2]):
        if a==0 or b>=len(z) or z[a:b].max()<200: continue
        D.append((t[a],z[a:b],z[a:b].max()))
    return D
def bend(D,n,s,thr):   # n dive, s seconds since start
    t0,q,top=D[n]
    if s-120<0 or s+120>=len(q): return None
    m=q[s-120:s+121].min()/top
    if m<=thr: return None
    k=np.flatnonzero(q>=.8*top)
    return q[s+120]-2*q[s]+q[s-120], m, s-k[0], k[-1]-s
T={w:table(w,e) for ns,e in GR for w in ns}
def cells(thr,cond=lambda u,v:True):
    M=[]
    for ns,e in GR:
        for a,b in itertools.combinations(ns,2):
            for n,(tb,qb,_) in enumerate(T[b]):
                for m,(ta,qa,_) in enumerate(T[a]):
                    if min(ta+len(qa),tb+len(qb))-max(ta,tb)<240: continue
                    c=[]
                    for i in [m]+[i for i in range(max(0,m-6),min(len(T[a]),m+7)) if i!=m]:
                        L=[]
                        for k in range(int(np.ceil(tb/120))*120,int(tb+len(qb)),120):
                            u=bend(T[b],n,int(k-tb),thr); v=bend(T[a],i,int(k-ta),thr)
                            if u and v and cond(u,v): L.append((v[0],u[0]))
                        if i==m and not L: break
                        if L: c.append(np.array(L))
                    if c: M.append(c)
    return M
def sp(L):
    x=np.concatenate(L); return np.corrcoef(rankdata(x[:,0]),rankdata(x[:,1]))[0,1],np.corrcoef(x.T)[0,1],len(x)
def swap(lab,M,n=500):
    r=sp([c[0] for c in M]); nu=np.array([sp([c[rng.integers(len(c))] for c in M])[:2] for _ in range(n)])
    print(f"{lab}: spearman {r[0]:+.3f} pearson {r[1]:+.3f} n {r[2]}; neighbour-dive null {nu[:,0].mean():+.3f} to {np.percentile(nu[:,0],95):+.3f}, p {(1+(nu[:,0]>=r[0]).sum())/(n+1):.3f}; pearson p {(1+(nu[:,1]>=r[1]).sum())/(n+1):.3f}",flush=True)
for thr in (.7,.75,.8): swap(f"all windows > {thr} of max",cells(thr))
sh=lambda u:min(u[1],1)<=.8
swap(".7, both windows wholly >.8",cells(.7,lambda u,v:not sh(u) and not sh(v)))
swap(".7, at least one in the .7-.8 shoulder",cells(.7,lambda u,v:sh(u) or sh(v)))
swap(".7, both in shoulder",cells(.7,lambda u,v:sh(u) and sh(v)))

import collections
S=collections.defaultdict(list)
P={}
for w in T:
    for n,(t0,q,top) in enumerate(T[w]):
        for s in range(120,len(q)-120,20):
            u=bend(T[w],n,s,.7)
            if u:
                k7=np.flatnonzero(q>=.7*top); key=(w,min((s-k7[0])//60,6),min((k7[-1]-s)//60,6)); S[key].append((n,u[0])); P[w,n,s]=key
mean={}
_b=bend
def bend(D,n,s,thr):
    u=_b(D,n,s,thr)
    if not u: return None
    w=[k for k in T if T[k] is D][0]; q,top=D[n][1:]
    k7=np.flatnonzero(q>=.7*top); key=(w,min((s-k7[0])//60,6),min((k7[-1]-s)//60,6))
    o=[v for m,v in S[key] if m!=n]
    return (u[0]-(np.mean(o) if len(o)>=3 else 0),)+u[1:]
swap(".7 all, after own mean by minutes from entry and to exit of the bottom removed",cells(.7))

# is there a pull towards the other's depth at the bottom? news of B on gap (zA-zB) now; neighbour-dive chance; both directions
import sys,numpy as np
import depth_minutes as d
Z=d.load(sys.argv[1]); G=d.tracks.load(sys.argv[1]+"/gps.csv"); Z={k:v for k,v in Z.items() if k in G}
N,D=d.news(Z); rng=np.random.default_rng(2)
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
for near in ((0,1),(0,5),(5,300)):
    T=cells(d.both(d.meets(D,N,G,near)))
    for ctr in (0,1):
        r=slope([c[0] for c in T],ctr); nu=np.array([slope([c[rng.integers(len(c))] for c in T],ctr) for _ in range(999)])
        print(near,"gap within meeting" if ctr else "gap","closes %.1f%% of the gap in 2 min; chance %.1f (sd %.1f) p %.3f"%(100*r,100*nu.mean(),100*nu.std(),(1+(nu>=r).sum())/1000),len(T))
