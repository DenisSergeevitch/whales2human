"""within.py world KIND N SEED | within.py real | within.py days N SEED.   BOINGS as in real.py.
Genuine within-call comparison, asked for in review. For every call and every 3-s step after it, which of the
call's own listeners calls? Whatever the listeners of one call share at one moment cancels exactly."""
import sys,json
from real import *
S=np.round(np.arange(0,1.51,.1),2);NG=10  # ten 6-s steps in the first minute after arrival; outside it the listener calls as usual
def cases(P,m):
    """the cases of the second column of real.py, with the call kept"""
    I,J,K,D,E=P;t=m.t[K];k=m.keep[K]&(t-c.EDGE>=m.first[I])&(t+c.EDGE<=m.last[I]);I,J,K,D,E,t=(z[k] for z in(I,J,K,D,E,t))
    k=(m.F(I,t+c.EDGE)-m.F(I,t-c.EDGE)<8)&(m.F(J,t+c.EDGE)-m.F(J,t-c.EDGE)<8);I,J,K,D,E,t=(z[k] for z in(I,J,K,D,E,t))
    w=(m.F(I,t+300)-m.F(I,t+120)+m.F(I,t-120)-m.F(I,t-300))/360.*3;k=w>0;I,K,D,E,t,w=(z[k] for z in(I,K,D,E,t,w))
    lo,hi=np.full(len(m.t),99.),np.zeros(len(m.t));np.minimum.at(lo,K,D);np.maximum.at(hi,K,D);k=(hi-lo)[K]>=10
    I,K,D,E,t,w=(z[k] for z in(I,K,D,E,t,w));o=np.argsort(K,kind='stable');I,K,D,E,t,w=(z[o] for z in(I,K,D,E,t,w))
    n=np.diff(m.F(I[:,None],t[:,None]+UB[None]),axis=1)
    cell=((D-10)//5).astype(int).clip(0,ND-1)*NE+((E+45)//10).astype(int).clip(0,NE-1)
    _,call=np.unique(K,return_inverse=True);first=np.r_[0,np.flatnonzero(np.diff(call))+1];size=np.diff(np.r_[first,len(call)])
    # one group for each call and step in which at least one of its listeners calls
    tot=np.add.reduceat(n,first,axis=0);gc,gu=np.nonzero(tot);rep=size[gc];g=np.repeat(np.arange(len(gc)),rep)
    row=np.arange(len(g))-np.repeat(np.cumsum(rep)-rep,rep)+np.repeat(first[gc],rep);u=np.repeat(gu,rep)
    return dict(g=g,ng=len(gc),u=u,o=n[row,u].astype(float),w=w[row],cell=cell[row],D=D[row],E=E[row],tot=tot[gc,gu].astype(float),day=(t[first][gc]//86400).astype(int),calls=len(first),cases=len(call),days=len(np.unique(t//86400)))
def fit(d,x,ss,W=None,it=20):
    """log likelihood that the calls fell on these listeners, for each delay per km. W weighs the groups (days drawn again)"""
    W=np.ones(d['ng']) if W is None else W;q=W[d['g']]>0;g,u,o,w,ce,x=(z[q] for z in(d['g'],d['u'],d['o'],d['w'],d['cell'],x))
    v=W[g];oo=o*v;tw=d['tot']*W;res=[];oh=np.bincount(ce,oo,NC)
    for s in ss:
        b=((UM[u]-s*x)//6).astype(int);b=np.where((b<0)|(b>=NG),NG,b);G=np.ones(NG+1);H=np.ones(NC);og=np.bincount(b,oo,NG+1)
        for _ in range(it):
            m=w*G[b]*H[ce];C=tw/np.maximum(np.bincount(g,m,d['ng']),1e-12);H*=(oh+1e-9)/np.maximum(np.bincount(ce,m*C[g],NC),1e-9)
            m=w*G[b]*H[ce];C=tw/np.maximum(np.bincount(g,m,d['ng']),1e-12);G=(og+2)/(np.bincount(b,m*C[g]/G[b],NG+1)+2);G[NG]=1
        m=w*G[b]*H[ce];z=np.bincount(g,m,d['ng']);k=oo>0;res.append((oo[k]*np.log(m[k]/z[g[k]])).sum())
    return np.array(res)
def summ2(d,W=None,ss=S):
    a,b=fit(d,d['D'],ss,W),fit(d,d['E'],ss,W);return dict(s=float(ss[a.argmax()]),gain=round(float(2*(a.max()-a[0])),1),whale_minus_recorders=round(float(2*(a.max()-b.max())),1))
def world2(M,P,kind,g):
    if kind!='same moment, far weaker':return world(M,P,kind,g)
    # a quiet at one shared moment, 27.5 s of travel for all, felt by half as many of the farthest listeners
    w=c.Now(M,c.shifts(M,g));k=g.random(len(P[0]))<1-.5*(P[3]-10)/35;I,J,K,D,E=(z[k] for z in P)
    return c.hush((I,J,K,np.full(len(I),27.5),E),w,w,g,SHAPE*1.3,1.,c.KM,late=True,slow=True,clock='whale')[0]
if __name__=='__main__':
    M,m,P=load();mode=sys.argv[1]
    if mode=='world':
        for z in range(int(sys.argv[3])):
            g=np.random.default_rng(7000*int(sys.argv[4])+z);d=cases(P,world2(M,P,sys.argv[2],g))
            print(json.dumps(dict(kind=sys.argv[2],calls=d['calls'],cases=d['cases'],**summ2(d))),flush=True)
    else:
        d=cases(P,m)
        if mode=='real':
            print(d['cases'],'listeners of',d['calls'],'calls on',d['days'],'days;',int(d['o'].sum()),'calls to place;',json.dumps(summ2(d)))
            y=np.array([(lambda z:int(z[:4])+(int(z[5:7])>=8))(str(np.datetime64(int(v),'D'))) for v in d['day']])
            for v in np.unique(y):print('winter ending',v,json.dumps(summ2(d,(y==v).astype(float))))
        else:
            g=np.random.default_rng(int(sys.argv[3]));days,di=np.unique(d['day'],return_inverse=True)
            for _ in range(int(sys.argv[2])):
                r=summ2(d,np.bincount(g.integers(0,len(days),len(days)),minlength=len(days)).astype(float)[di]);print(json.dumps(r),flush=True)
