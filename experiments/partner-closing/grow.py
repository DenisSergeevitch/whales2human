"""Idea 8. Do two callers grow more alike from coda to coda over an exchange?
grow.py count | power [N] | score      (score needs PLAN.md and lock.txt; run once)
All real numbers of paired whales are only computed by `score`. `power` first rolls every voice's own row of calls."""
import sys,hashlib;from pathlib import Path;H=Path(__file__).resolve().parent;sys.path.insert(0,str(H.parents[2]/'ideas/answer'))
from data import dominica,DAY;import numpy as np,pandas as pd;from itertools import combinations;from scipy.stats import t as st
NEARBY=True
GAP,LEAST,CAP,NEAR,FAR,CLIP=20.,4,60,60.,600.,.3
def trials(q):
    O=[];E=0;same=q.type.astype(str).to_numpy()+'|'+q.nClicks.astype(int).astype(str).to_numpy();S=q.s.to_numpy()
    for tag,d in q.groupby('Tag'):
        for a,b in combinations(sorted(d.who.unique()),2):
            z=d[d.who.isin([a,b])];ix=z.index.to_numpy();s,e,w=z.s.to_numpy(),z.e.to_numpy(),z.who.to_numpy()
            if len(z)<5:continue
            ex=np.cumsum(np.r_[True,s[1:]-np.maximum.accumulate(e)[:-1]>GAP])
            for k in np.unique(ex):
                m=np.flatnonzero(ex==k);T=[];p=-1
                for i,j in zip(m[:-1],m[1:]):
                    if w[i]==w[j]:continue
                    p+=1
                    if s[j]<=e[i] or same[ix[i]]!=same[ix[j]]:continue
                    own=[r for r in m if r<j and w[r]==w[j] and same[ix[r]]==same[ix[j]]]
                    T.append((tag,f'{a}-{b}',E,p,ix[j],ix[i],ix[own[-1]] if own else -1,s[j]-m0 if (m0:=s[m[0]]) is not None else 0))
                if len(T)>=LEAST:
                    O+=[t+(p,) for t in T];E+=1
    o=pd.DataFrame(O,columns=['Tag','pair','ex','p','j','i','own','t','last']);o['u']=o.p/o['last']
    mv=[]
    for r in o.itertuples():
        c=np.flatnonzero((q.Tag.to_numpy()==r.Tag)&(q.who.to_numpy()==q.who[r.i])&(same==same[r.i])&(np.abs(S-S[r.i])>=NEAR)&(np.abs(S-S[r.i])<=FAR));mv.append(c if len(c)>=3 else c[:0])
    o['moved']=mv;return o
def weights(o,use,by='u',cap=CAP):
    """fixed weights w so that sum(w*y) is the change of y from start to end of an exchange: slope over position inside
    exchanges, one slope per day, days weighted by number of pairs, at most CAP. Row 0 all days, then each day left out."""
    W=np.zeros(len(o));G=list(dict.fromkeys(o.Tag));dw={}
    for t in G:
        m=((o.Tag==t).to_numpy())&use;u=o[by].to_numpy()*1.;c=np.zeros(len(o))
        for e in o.ex[m].unique():
            k=m&(o.ex==e).to_numpy();c[k]=u[k]-u[k].mean()
        v=(c*c).sum()
        if v>0:dw[t]=min(m.sum(),cap);W+=dw[t]*c/v
    tot=sum(dw.values());A=[W/tot];T=o.Tag.to_numpy()
    for t in dw:A.append(np.where(T==t,0,W)/(tot-dw[t]))
    return np.array(A),list(dw)
class Test:
    def __init__(s,q):
        s.q=q;s.o=o=trials(q);s.j,s.i,s.own=o.j.to_numpy(),o.i.to_numpy(),o.own.to_numpy();s.hown=s.own>=0;s.hmov=np.array([len(m)>0 for m in o.moved])
        s.mj=np.repeat(np.arange(len(o)),[len(m) for m in o.moved]);s.mi=np.concatenate(list(o.moved)).astype(int);s.mn=np.maximum(1,np.bincount(s.mj,minlength=len(o)))
        a=np.ones(len(o),bool);s.W=[weights(o,k) for k in(a,s.hown,s.hmov,s.hown&s.hmov)];s.ex=o.ex.to_numpy();s.rng=np.random.default_rng(7);s.F=s.rng.choice([-1.,1.],(4000,s.ex.max()+1))
    def ys(s,X,clip=CLIP):
        D=lambda a,b:np.minimum(np.abs(X[a]-X[b]).sum(1),clip)
        d=D(s.j,s.i);own=np.where(s.hown,D(s.j,s.own),0);mov=np.bincount(s.mj,D(s.j[s.mj],s.mi),minlength=len(d))/s.mn
        return d,own,mov,[-d,np.where(s.hown,own-d,0),np.where(s.hmov,mov-d,0),np.where(s.hown&s.hmov,(own+mov)/2-d,0)]
    def one(s,y,k):
        A,G=s.W[k];v=A@y;n=len(G);J=v[1:];se=np.sqrt((n-1)/n*((J-J.mean())**2).sum());c=np.bincount(s.ex,A[0]*y,minlength=s.F.shape[1]);p=(1+(s.F@c>=v[0]-1e-12).sum())/(1+len(s.F))
        return dict(v=v[0],lo1=v[0]-st.ppf(.95,n-1)*se,lo=v[0]-st.ppf(.975,n-1)*se,hi=v[0]+st.ppf(.975,n-1)*se,p=p,stays=bool((J*np.sign(v[0])>0).all()),J=dict(zip(G,J)))
    def verdict(s,X,clip=CLIP):
        y=s.ys(X,clip)[3];r=[s.one(v,k) for k,v in enumerate(y)];return all(z['p']<.05 and z['stays'] and z['v']>0 for z in r[:3]),r   # rule C, the one that counts
def feats(q):
    n=max(map(len,q.g));sh=np.zeros((len(q),n))
    for k,g in enumerate(q.g):sh[k,:len(g)]=g/g.sum()
    return np.log(q.dur.to_numpy())[:,None],sh
# ---- made-up studies
def rolled(q,X,rng):
    X=X.copy()
    for ix in q.groupby(['Tag','who','type','nClicks']).indices.values():
        n=len(ix)
        if n>6:X[ix]=np.roll(X[ix],rng.integers(3,max(4,min(9,n-2))) if NEARBY else rng.integers(3,n-2),axis=0)   # 3 to 8 calls: slow shared pace stays, true pairs do not
        elif n>1:X[ix]=X[rng.permutation(ix)]
    return X
def grow(T,X,c,rng,untidy=.5):
    """every scored call moves towards the partner's call before it by a share c*u; each day has its own c (spread half of c)"""
    X=X.copy();o=T.o;m={t:np.clip(c*(1+untidy*rng.normal()),0,1) if c<1 else 1. for t in o.Tag.unique()}
    for j,i,u,t in sorted(zip(o.j,o.i,o.u,o.Tag)):X[j]=X[i]+(X[j]-X[i])*(1-m[t]*u)
    return X
def drift(q,X,size,tau,rng):
    X=X.copy();s=q.s.to_numpy();T=q.Tag.to_numpy();z=0.
    for k in range(len(X)):
        r=np.exp(-max(0,s[k]-s[k-1])/tau) if k and T[k]==T[k-1] else 0.;z=r*z+np.sqrt(1-r*r)*size*rng.normal();X[k]+=z
    return X
def settle(q,T,X,c):
    """both whales calm down, each to its OWN usual length, by a share c*u; nobody moves to the partner"""
    X=X.copy();M=pd.DataFrame(X).groupby([q.Tag,q.who,q.type,q.nClicks]).transform('mean').to_numpy();o=T.o;done=set()
    for j,i,u in zip(o.j,o.i,o.u):
        for k in(j,i):
            if k not in done:X[k]=M[k]+(X[k]-M[k])*(1-c*u);done.add(k)
    return X
def fade(q,T,X,size,tau):
    """one shared change of pace, quick at the start of each exchange and dying away"""
    X=X.copy();o=T.o;done=set();s=q.s.to_numpy()
    for e,g in o.groupby('ex'):
        r=np.unique(np.r_[g.j,g.i]);t=s[r]-s[r].min()
        for k,v in zip(r,t):
            if k not in done:X[k]+=size*np.exp(-v/tau);done.add(k)
    return X
if __name__=='__main__':
    q=dominica(DAY);T=Test(q);o=T.o;L,Sh=feats(q);cmd=sys.argv[1]
    if cmd=='count':
        g=o.groupby('Tag').agg(pairs=('j','size'),exchanges=('ex','nunique'),voices=('pair','nunique'),median_len=('last','median'));g['own']=o[T.hown].groupby('Tag').size();g['moved']=o[T.hmov].groupby('Tag').size();print(g.to_string());print(len(o),'pairs',o.ex.nunique(),'exchanges; length in seconds, middle',o.groupby('ex').t.max().median().round(0),'; changes of caller, middle',o.groupby('ex')['last'].first().median()+1)
        W=np.minimum(o.Tag.value_counts(),CAP);print('largest day weighs %.2f'%(W.max()/W.sum()))
    if cmd=='power':
        N=int(sys.argv[2])
        for name,X0,clip,dr in(('tempo',L,CLIP,True),('shape',Sh,2.,False)):
            rng=np.random.default_rng(1);b=np.mean([T.ys(rolled(q,X0,rng),clip)[0].mean() for _ in range(20)]);print(name,'mean distance in rolled worlds %.3f'%b)
            W={'nothing':lambda X:X,'c=1':lambda X:grow(T,X,1,rng),'c=.33':lambda X:grow(T,X,.33,rng),'c=.5':lambda X:grow(T,X,.5,rng),'c=.7':lambda X:grow(T,X,.7,rng),'settle .5':lambda X:settle(q,T,X,.5)}
            if dr:W|={'drift 8% 15 s':lambda X:drift(q,X,.08,15,rng),'drift 6% 60 s':lambda X:drift(q,X,.06,60,rng),'fading 15% 15 s':lambda X:fade(q,T,X,.15,15.)}
            for k,f in W.items():
                R=[T.verdict(f(rolled(q,X0,rng)),clip)[1] for _ in range(N)];a=np.array([[z['v'] for z in r] for r in R]);lo=np.array([[z['lo1']>0 for z in r] for r in R]);p=np.array([[z['p']<.05 for z in r] for r in R]);sy=np.array([[z['stays'] for z in r] for r in R])
                A=lo[:,:3].all(1)&p[:,0]&sy[:,0];C=p[:,:3].all(1)&sy[:,:3].all(1);E=(a>0).all(1)&p[:,3]&sy[:,3];F=E&lo[:,3]
                print(f'  {k:16s}','passes: rule A %.3f, C %.3f, E %.3f, F %.3f'%(A.mean(),C.mean(),E.mean(),F.mean()),'| limits',lo.mean(0).round(2),'turned round',p.mean(0).round(2),'stays',sy.mean(0).round(2),'| middle',np.median(a,0).round(4),'share of distance {:.2f}'.format(np.median(a[:,0])/b),flush=True)
    if cmd=='score':
        for g in(10.,30.):
            keep=GAP;globals()['GAP']=g;t2=Test(q);globals()['GAP']=keep
            for nm,X,c in(('tempo',L,CLIP),('shape',Sh,2.)):print('extra, a new exchange after %d s of silence: %s'%(g,nm),[(round(z['v'],4),round(z['p'],3)) for z in t2.verdict(X,c)[1][:3]])
        L0=(H/'lock.txt').read_text()
        for f in('PLAN.md','grow.py'):assert hashlib.sha256((H/f).read_bytes()).hexdigest() in L0,f
        assert not (H/'grow.txt').exists() or (H/'grow.txt').stat().st_size==0
        for name,X,clip in(('tempo',L,CLIP),('shape',Sh,2.)):
            ok,r=T.verdict(X,clip);d,own,mov,_=T.ys(X,clip);print(f'== {name}: PASSES' if ok else f'== {name}: does not pass','| distance: partner %.4f, own %.4f, partner moved %.4f'%(d.mean(),own[T.hown].mean(),mov[T.hmov].mean()))
            for nm,z in zip(('closing','closing beyond own','closing beyond moved partner','beyond the mean of both (no vote)'),r):print('  %-30s %+.4f (%+.4f to %+.4f) one-sided limit %+.4f, turned round p %.3f, sign stays %s'%(nm,z['v'],z['lo'],z['hi'],z['lo1'],z['p'],z['stays']),'| without each day',{k:round(v,4) for k,v in z['J'].items()})
            g=o.assign(d=d,third=np.minimum(2,(o.u*3).astype(int)));print('  mean distance by third of the exchange',g.groupby('third').d.agg(['mean','median','size']).round(4).to_dict('index'))
            print('  by day',{t:round(float((np.where(o.Tag==t,T.W[0][0][0],0)*-d).sum()/(min((o.Tag==t).sum(),CAP)/sum(min(n,CAP) for n in o.Tag.value_counts()))),4) for t in o.Tag.unique()})
            for lab,by in(('seconds instead of position','t'),):
                A,G=weights(o.assign(t=o.t/o.groupby('ex').t.transform('max')),np.ones(len(o),bool),by);print('  extra,',lab,'%+.4f'%(A[0]@-d))
            if name=='tempo':o.assign(d_partner=d.round(5),d_own=np.where(T.hown,own,np.nan).round(5),d_moved=np.where(T.hmov,mov,np.nan).round(5),day=o.Tag.map(DAY))[['day','Tag','ex','p','u','d_partner','d_own','d_moved']].round(4).to_csv(H/'pairs.csv',index=False)
