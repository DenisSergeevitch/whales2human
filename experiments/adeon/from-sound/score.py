"""Scores as the pages define them, written from the text of the two pages, their plans, strangers.py, others.py and same_range.py (read, not run).
data: one dict a recording: name, station, day, hour (hours since any fixed time), W list of whale arrays (windows x [speed,error,bearing,range,depth]), far list, apart boolean matrix"""
import numpy as np
from numba import njit
def boot(day,s,w,B=4000,seed=0,widen=None):
    """ratio sum s / sum w over station-days, 95% interval"""
    u,k=np.unique(day,return_inverse=True); a=np.bincount(k,s); b=np.bincount(k,w); g=b>0; a,b=a[g],b[g]; q=np.random.default_rng(seed).integers(len(a),size=(B,len(a))); v=a[q].sum(1)/b[q].sum(1); lo,hi=np.percentile(v,[2.5,97.5]); x=a.sum()/b.sum()
    return dict(value=x,lo=lo,hi=hi,days=len(a),eff=b.sum()**2/(b**2).sum(),below=int((a<0).sum()),top=float(b.max()/b.sum()),heavy=str(u[g][b.argmax()]))
def moments(v):
    """one whale's part in the course: weighted mean of qq' and of q*speed over its windows with a speed"""
    g=np.isfinite(v[:,0]); 
    if g.sum()<2: return None
    s,e,b=v[g,0],v[g,1],v[g,2]; w=1/(e**2+.49); q=np.c_[-np.sin(b),np.cos(b)]; return np.r_[(w*q[:,0]**2).mean(),(w*q[:,0]*q[:,1]).mean(),(w*q[:,1]**2).mean(),(w*q[:,0]*s).mean(),(w*q[:,1]*s).mean()]
def solve(M):
    a,b,c,x,y=1+M[0],M[1],1+M[2],M[3],M[4]; d=a*c-b*b; return np.array([(c*x-b*y)/d,(a*y-b*x)/d])
def rows(D,rmax=2500.):
    """pair-minutes: recording, a, b, both places seen from the lander (every second window)"""
    out=[]
    for n,f in enumerate(D):
        for a,b in np.argwhere(np.triu(f['apart'],1)):
            A,B=f['W'][a],f['W'][b]
            for k in range(0,len(A),2):
                p,q=A[k],B[k]
                if np.isfinite(p[3])and np.isfinite(q[3])and np.isfinite(p[2])and np.isfinite(q[2])and max(p[3],q[3])<=rmax: out.append((n,a,b,k,p[3]*np.exp(1j*p[2]),q[3]*np.exp(1j*q[2])))
    return out
HOW=('everyone in the recording','others in the recording','other recordings only')
def courses(D,R,how,near=1.5):
    M=[[moments(v) for v in f['W']] for f in D]; T=[sum((m for m in x if m is not None),np.zeros(5)) for x in M]; N=[sum(m is not None for m in x) for x in M]; hr=np.array([f['hour'] for f in D]); st=np.array([f['station'] for f in D]); memo={}; u=np.full((len(R),2),np.nan)
    for i,r in enumerate(R):
        n,a,b=r[:3]; key=(n,a,b) if how==HOW[1] else n
        if key not in memo:
            if how==HOW[0]: m,k,least=T[n],N[n],1
            elif how==HOW[1]:
                x=[M[n][z] for z in range(len(M[n])) if z not in (a,b) and M[n][z] is not None]; m,k,least=sum(x,np.zeros(5)),len(x),1
            else:
                g=[z for z in np.flatnonzero((st==st[n])&(np.abs(hr-hr[n])<=near)) if z!=n]; m,k,least=sum((T[z] for z in g),np.zeros(5)),sum(N[z] for z in g),2
            memo[key]=solve(m) if k>=least else np.full(2,np.nan)
        u[i]=memo[key]
    return u
def c2(z): return (z.real**2-z.imag**2)/np.maximum(z.real**2+z.imag**2,1e-9)
@njit(cache=True)
def met(z,w,day,nd):
    """for each pair-minute the mean score with a whale of any other day, by the strength of its course"""
    n=len(w); out=np.zeros(n)
    for i in range(n):
        s=0.;t=0.
        for j in range(n):
            if day[j]==day[i]: continue
            t+=w[j]*4
            for a in (0,1):
                for b in (0,1): d=z[i,a]-z[j,b]; x=d.real*d.real;y=d.imag*d.imag; s+=w[j]*(x-y)/max(x+y,1e-9)
        out[i]=s/t if t>0 else np.nan
    return out
def turned(Z,rmax=2500.,apart=5.,n=60):
    """each pair turned about its middle to every direction, as far as it could still be scored (both within rmax, apart in bearing): the score of a group without any order, seen under our own rules. Z: places with the course along the real axis"""
    f=np.exp(1j*np.pi*(np.arange(n)+.5)/n); m=(Z[:,:1]+Z[:,1:])/2; h=np.abs(Z[:,:1]-Z[:,1:])/2; p,q=m+h*f,m-h*f; ok=(np.abs(p)<=rmax)&(np.abs(q)<=rmax)&(np.abs(np.degrees(np.angle(p*np.conj(q))))>=apart); c=np.broadcast_to((f**2).real,ok.shape); k=ok.sum(1); return np.where(k>0,(c*ok).sum(1)/np.maximum(k,1),0.)
def rank(D,how,R=None,strangers=True,B=4000,seed=0,mask=None):
    R=rows(D) if R is None else R
    if not R: return None
    u=courses(D,R,how); g=np.isfinite(u[:,0]); 
    if mask is not None: g&=mask
    if not g.any(): return None
    c=u[g,0]+1j*u[g,1]; w=np.abs(c)**2; Z=np.array([r[4:6] for r in R])[g]*np.exp(-1j*np.angle(c))[:,None]; day=np.array([D[r[0]]['day'] for r in R])[g]; real=c2(Z[:,0]-Z[:,1]); o=dict(real=boot(day,w*real,w,B,seed),n=int(g.sum()),recs=len({r[0] for r,q in zip(R,g) if q}),day=day,w=w,cos=real,Z=Z,g=g)
    x=turned(Z); o['turn']=x; o['turned']=boot(day,w*x,w,B,seed); o['beyond']=boot(day,w*(real-x),w,B,seed)
    if strangers and len(np.unique(day))>1:
        _,k=np.unique(day,return_inverse=True); m=met(Z,w,k,k.max()+1); o['met']=m; o['strangers']=boot(day,w*m,w,B,seed); o['less']=boot(day,w*(real-m),w,B,seed)
    return o
def minutes(D,rmax=3500.):
    """depth of each whale in each minute (mean of its half minutes), whales within rmax"""
    return [[np.nanmean(np.where(np.isfinite(w[:2*(len(w)//2),4]),w[:2*(len(w)//2),4],np.nan).reshape(-1,2),axis=1) if r<=rmax and len(w)>=2 else np.full(len(w)//2,np.nan) for w,r in zip(f['W'],f['far'])] for f in D]
def shared(D,near=.10,least=5,B=4000,seed=0,mins=None):
    import warnings; warnings.simplefilter('ignore',RuntimeWarning)
    M=minutes(D) if mins is None else mins; st=np.array([f['station'] for f in D]); S={s:(lambda x:(x.mean(),x.std()))(np.concatenate([w[np.isfinite(w)] for f,m in zip(D,M) if f['station']==s for w in m])) for s in set(st)}
    P=[];Q=[]
    for n,(f,m) in enumerate(zip(D,M)):
        mu,sd=S[f['station']]; z=[(w-mu)/sd for w in m]
        for w,r in zip(z,f['far']): P+=[(f['station'],f['day'],r,v) for v in w if np.isfinite(v)]
        for i,j in np.argwhere(np.triu(f['apart'],1)): Q+=[(f['station'],f['day'],f['far'][i],f['far'][j],a,b) for a,b in zip(z[i],z[j]) if np.isfinite(a*b)]
    if not Q: return None
    site,day,far,z=(np.array(c) for c in zip(*P)); ud,kd=np.unique(day,return_inverse=True); lf=np.log(far); memo={}
    def near_(s,r):
        if (s,r) not in memo: g=(site==s)&(np.abs(lf-np.log(r))<near); memo[s,r]=np.bincount(kd[g],z[g],len(ud)),np.bincount(kd[g],minlength=len(ud))
        return memo[s,r]
    qs,qd,ra,rb,za,zb=(np.array(c) for c in zip(*Q)); real=za*zb; met=np.full(len(Q),np.nan)
    for i in range(len(Q)):
        (sa,na),(sb,nb)=near_(qs[i],ra[i]),near_(qs[i],rb[i]); k=np.searchsorted(ud,qd[i]); A,B_,x,y=sa.copy(),sb.copy(),na.copy(),nb.copy(); A[k]=B_[k]=0; x[k]=y[k]=0
        if min(x.sum(),y.sum())<least: continue
        t=x.sum()*y.sum()-(x*y).sum()
        if t>0: met[i]=(A.sum()*B_.sum()-(A*B_).sum())/t
    # range removed: straight line and square in range, one per station
    X=np.c_[np.ones(len(z)),far/1e3,(far/1e3)**2]; res=np.zeros(len(z)); co={}
    for s in set(site): g=site==s; co[s]=np.linalg.lstsq(X[g],z[g],rcond=None)[0]; res[g]=z[g]-X[g]@co[s]
    sr={s:res[site==s].std() for s in co}; f=lambda s,r,v:(v-np.array([1,r/1e3,(r/1e3)**2])@co[s])/sr[s]; free=np.array([f(s,a,x)*f(s,b,y) for s,a,b,x,y in zip(qs,ra,rb,za,zb)])
    g=np.isfinite(met); one=np.ones(len(Q)); o=dict(real=boot(qd,real,one,B,seed),free=boot(qd,free,one,B,seed),n=len(Q),day=qd,x=real,met=met,scale=S)
    if g.any(): o.update(matched=boot(qd[g],real[g],one[g],B,seed),strangers=boot(qd[g],met[g],one[g],B,seed),less=boot(qd[g],(real-met)[g],one[g],B,seed),nless=int(g.sum()))
    return o
