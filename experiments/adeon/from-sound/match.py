"""after the first score: my whales beside those of the published tables. usage: match.py stem"""
import sys; import numpy as np,pandas as pd,published,score,final,widen
wrap=lambda x:np.angle(np.exp(1j*x))
def turn(D,P):
    """one turn (and perhaps a mirror) between the two bearings, from all windows both have"""
    best=None
    for s in (1,-1):
        x=[]
        for d,p in zip(D,P):
            for v in d['W']:
                for w in p['W']: n=min(len(v),len(w)); q=wrap(v[:n,2]-s*w[:n,2]); q=q[np.isfinite(q)]; x+=[np.angle(np.exp(1j*q).mean())] if len(q)>=3 else []
        x=np.array(x); g=np.linspace(-np.pi,np.pi,721); c=[(np.abs(wrap(x-a))<np.radians(3)).sum() for a in g]; a=g[int(np.argmax(c))]; k=np.abs(wrap(x-a))<np.radians(4); a=wrap(a+np.median(wrap(x[k]-a))); best=max(best or (0,),(max(c),s,a,len(x)))
    return best
def link(D,P,s,a,tol=6.):
    out=[]
    for d,p in zip(D,P):
        C=[]
        for i,v in enumerate(d['W']):
            for j,w in enumerate(p['W']):
                n=min(len(v),len(w)); q=wrap(v[:n,2]-s*w[:n,2]-a); g=np.isfinite(q)
                if g.sum()>=2: C.append((np.degrees(np.median(np.abs(q[g]))),-g.sum(),i,j))
        I=set();J=set();M={}
        for c,n,i,j in sorted(C):
            if c<=tol and i not in I and j not in J: I.add(i);J.add(j);M[i]=j
        out.append(M)
    return out
def both(stem):
    D=final.load(stem); P,Z=published.load(); [p.update(mins=z) for p,z in zip(P,Z)]; P=[p for p in P if p['station']=='ble']; night={d['date']:d['day'] for d in D}; [p.update(date=p['day'],day=night.get(p['day'],p['day'])) for p in P]; key=lambda n:n.split('.')[1][:13]; pd_={key(p['name']):p for p in P}; dd={key(d['name']):d for d in D}; ks=sorted(set(pd_)&set(dd)); return D,P,[dd[k] for k in ks],[pd_[k] for k in ks]
if __name__=='__main__':
    D,P,A,B=both(sys.argv[1]); n,s,a,m=turn(A,B); L=link(A,B,s,a); print(f'recordings: mine {len(D)}, theirs {len(P)}, both {len(A)}; one turn {np.degrees(a):.1f} deg, mirror {s}'); nm,np_=sum(len(d['W']) for d in D),sum(len(p['W']) for p in P); k=sum(len(x) for x in L); print(f'whales: mine {nm}, theirs {np_}, the same {k}'); T=[]
    for d,p,M in zip(A,B,L):
        for i,j in M.items():
            v,w=d['W'][i],p['W'][j]; q=min(len(v),len(w)); v,w=v[:q],w[:q]
            for z in range(q): T.append((p['day'],d['name'],i,j,z,*v[z],*w[z]))
    T=pd.DataFrame(T,columns='day name i j z sp er be ra de psp per pbe pra pde'.split()); W=T.groupby(['name','i']).median(numeric_only=True); x=np.log(W.ra/W.pra).dropna(); y=(W.de-W.pde).dropna(); print(f'range mine/theirs: median {np.exp(x.median()):.3f}, half within {np.exp(x.quantile(.25)):.2f} to {np.exp(x.quantile(.75)):.2f}, within 10% {np.mean(np.abs(x)<.0953):.0%}, within 20% {np.mean(np.abs(x)<.1823):.0%}'); print(f'depth mine less theirs: median {y.median():+.0f} m, half within {y.quantile(.25):+.0f} to {y.quantile(.75):+.0f}, within 50 m {np.mean(np.abs(y)<50):.0%}, within 100 m {np.mean(np.abs(y)<100):.0%}, r {np.corrcoef(W.de[y.index],W.pde[y.index])[0,1]:.3f}'); g=T.sp.notna()&T.psp.notna(); print(f'speeds in {g.sum()} windows: r {np.corrcoef(T.sp[g],s*T.psp[g])[0,1]:.3f}, median difference {np.median(np.abs(T.sp-s*T.psp)[g]):.2f} m/s; mean speed of a whale (sign turned by the mirror) r {np.corrcoef(*W[["sp","psp"]].dropna().values.T)[0,1]:.3f}')
    b=pd.cut(W.pra,[0,1000,1500,2000,2500,3000,4000]); print(pd.DataFrame(dict(n=W.groupby(b,observed=True).size(),ratio=np.exp(np.log(W.ra/W.pra).groupby(b,observed=True).median()).round(3),depth=(W.de-W.pde).groupby(b,observed=True).median().round(0))))
