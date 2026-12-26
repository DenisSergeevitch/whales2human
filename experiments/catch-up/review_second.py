"""Checks made after the score, in an internal review by a second agent of the same kind: power of the second program

    review_second.py GOC
"""
# power of second program of catch-up: plant in log depths by whole-pipeline exec
import sys,numpy as np
src=open(sys.argv[0].replace("review_second","recount")).read(); a,b=src.split("rng, way, step, own, other, six"); exec(a)
T0={w:table(w) for g in GROUPS for w in g}
def once(share,rng,nn=199):
    T={}
    for w,u in T0.items():
        v=u.copy(); v[:,2]=np.roll(v[:,2],rng.integers(5,len(v)-4)) if len(v)>12 else rng.permutation(v[:,2]); T[w]=v
    way,step,own,six=[],[],[],[]
    ev=sorted((T[b][j,0],b,j,g) for g,ns in enumerate(GROUPS) for b in ns for j in range(3,len(T[b])))
    rows=[]
    for t,b,j,g in ev:
        u=T[b]; lo,hi=LIMIT[g]
        if not lo<=t<=hi or t-u[j-1,1]>3600: continue
        c=[(T[a][T[a][:,1]<=t],a) for a in GROUPS[g] if a!=b]; c=[(q[-1].copy(),a) for q,a in c if len(q) and t-q[-1,1]<=3600]
        if not c: continue
        v,a=max(c,key=lambda x:x[0][1]); u[j,2]+=share*(v[2]-u[j,2]); rows.append((b,j,a,v[1]))
    for b,j,a,e in rows:
        u,A=T[b],T[a]; v=A[A[:,1]==e][0]
        way.append(v[2]-u[j-1,2]);step.append(u[j,2]-u[j-1,2]);own.append(u[j-3:j,2].mean()-u[j-1,2])
        q=A[(abs(A[:,1]-e)<=10800)&(A[:,1]!=e)]; six.append(q[:,2]-u[j-1,2] if len(q) else np.array([way[-1]]))
    way,step,own=map(np.array,(way,step,own))
    def partial(x):
        r=[rankdata(q)-(len(q)+1)/2 for q in (x,step,own)]; A,B=(q-r[2]*(q@r[2])/(r[2]@r[2]) for q in r[:2]); return A@B/np.sqrt((A@A)*(B@B))
    r=partial(way); null=np.array([partial(np.array([q[rng.integers(len(q))] for q in six])) for _ in range(nn)])
    return (1+(null>=r).sum())/(nn+1)<=.05
for s in (0,.1,.2): print("catch-up second program, share",s,"found %.2f"%np.mean([once(s,np.random.default_rng(i)) for i in range(100)]),flush=True)
