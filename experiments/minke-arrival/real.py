"""worlds KIND N SEED | score.   BOINGS in the environment is the table of T-2687."""
import sys,os,json,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[HERE,os.path.join(HERE,"..","minke-then-bryde")]
import cross as c  # of T-2804, unchanged
UB=np.arange(0,91,3.);NU=30;UM=UB[:-1]+1.5;ND,NE=7,9;SG=np.arange(0,1.51,.05)
d0=np.repeat(12.5+5*np.arange(ND),NE);e0=np.tile(-40+10.*np.arange(NE),ND);NC=ND*NE;NL=80
def idx(x):return [np.clip(((UM[None]-s*x[:,None]+72)//3).astype(int),0,NL-1).ravel() for s in SG]
WH,RE=idx(d0),idx(e0)
def table(P,m):
    I,J,K,D,E=P;t=m.t[K];k=m.keep[K]&(t-c.EDGE>=m.first[I])&(t+c.EDGE<=m.last[I]);I,J,K,D,E,t=(z[k] for z in(I,J,K,D,E,t))
    k=(m.F(I,t+c.EDGE)-m.F(I,t-c.EDGE)<8)&(m.F(J,t+c.EDGE)-m.F(J,t-c.EDGE)<8);I,J,K,D,E,t=(z[k] for z in(I,J,K,D,E,t))
    due=(m.F(I,t+300)-m.F(I,t+120)+m.F(I,t-120)-m.F(I,t-300))/360.;
    q=m.F(I[:,None],t[:,None]+UB[None]);n=np.diff(q,axis=1)
    lo,hi=np.full(len(m.t),99.),np.zeros(len(m.t));np.minimum.at(lo,K,D);np.maximum.at(hi,K,D);two=(hi-lo)[K]>=10
    cell=((D-10)//5).astype(int).clip(0,ND-1)*NE+((E+45)//10).astype(int).clip(0,NE-1)
    days,dk=np.unique(t//86400,return_inverse=True);out=[]
    for s in(np.ones(len(D),bool),two):
        O=np.zeros((len(days),NC,NU));W=np.zeros((len(days),NC));np.add.at(O,(dk[s],cell[s]),n[s]);np.add.at(W,(dk[s],cell[s]),due[s]*3);out.append((O,W,int(s.sum())))
    return days,out
def ll(O,W,ID,it=25):
    use=W>0;o=O[use].ravel();w=W[use];nc=use.sum();mk=np.repeat(use,NU);u=np.tile(np.arange(NU),nc);r=np.repeat(np.arange(nc),NU);e=np.repeat(w,NU);res=np.empty(len(ID));ou,oc=O[use].sum(0),O[use].sum(1)
    for i,ix in enumerate(ID):
        g=ix[mk];G=np.ones(NL);A=np.ones(NU);H=np.ones(nc);og=np.bincount(g,o,NL)
        for _ in range(it):
            b=e*G[g];A=ou/np.maximum(np.bincount(u,b*H[r],NU),1e-9);H=oc/np.maximum(np.bincount(r,b*A[u],nc),1e-9);G=(og+2)/(np.bincount(g,e*A[u]*H[r],NL)+2)
        m=e*G[g]*A[u]*H[r];res[i]=(o*np.log(np.maximum(m,1e-9))-m).sum()
    return res
def summ(O,W):
    a,b=ll(O,W,WH),ll(O,W,RE);return dict(s=float(SG[a.argmax()]),gain=float(2*(a.max()-a[0])),whale_minus_recorders=float(2*(a.max()-b.max())),gain_sound=float(2*(a[np.abs(SG-.65).argmin()]-a[0])))
SHAPE=np.array([.15,.2,.35,.42,.42,.42,.3,.2,.1])
def load():
    M=c.Flat(c.load(os.environ['BOINGS'],c.SHA_M));m=c.Now(M);return M,m,c.pairs(M,M,True,recorders=True,km=c.KM)
def world(M,P,kind,g):
    s=c.shifts(M,g);w=c.Now(M,s)
    if kind=='nothing':return w
    if kind=='recorder faults':return c.fault(P,w,w,g,SHAPE*1.3,1.,c.KM,99,8,slow=True)[0]
    Q=P if kind!='same moment' else (*P[:4],np.full(len(P[0]),27.5))
    return c.hush(Q,w,w,g,SHAPE,1.,c.KM,late=True,slow=True,clock='whale' if kind=='listens' else 'recorders')[0]
if __name__=='__main__':
    M,m,P=load()
    if sys.argv[1]=='worlds':
        for z in range(int(sys.argv[3])):
            g=np.random.default_rng(1000*int(sys.argv[4])+z);w=world(M,P,sys.argv[2],g);days,(A,B)=table(P,w)
            f=lambda T:(T[0].sum(0),T[1].sum(0));q=A[0].sum(0)
            print(json.dumps(dict(kind=sys.argv[2],cases=A[2],two=B[2],ratio=round(float(A[0].sum()/(A[1].sum()*NU)),3),all=summ(*f(A)),pair=summ(*f(B)))),flush=True)
