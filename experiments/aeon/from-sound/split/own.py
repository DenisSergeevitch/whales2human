"""critic's own program: pairs/z/groups from far.py + weak.py text; own matching. args: mine.csv lists.csv repo/experiments/aeon first-run.txt sample.csv"""
import sys,csv,gzip,math,re,datetime as dt
from collections import defaultdict
import numpy as np
from scipy.optimize import linear_sum_assignment
mine,lists,aeon,first,sample=sys.argv[1:6]
tr=lambda x:(np.asarray(x,float)+180)%360-180
def monday(rec):
    d=re.search(r'\.(\d{8})',rec)[1]; d=dt.date(int(d[:4]),int(d[4:6]),int(d[6:])); return d-dt.timedelta(d.weekday())
def thursday(rec):
    d=re.search(r'\.(\d{8})',rec)[1]; d=dt.date(int(d[:4]),int(d[4:6]),int(d[6:])); return d-dt.timedelta((d.weekday()-3)%7)
def unwrap(b):
    o=[b[0]]
    for x in b[1:]: o.append(o[-1]+float(tr(x-o[-1])))
    return np.array(o)
def drift(t,b,plain):
    t=(t-t.mean())/60; s=(t@b)/(t@t); r=b-b.mean()-s*t; v=(r@r)/max(len(t)-2,1)
    se=math.sqrt((v if plain else 2*max(v,.0025))/(t@t)); return max(-3,min(3,s/max(se,1e-9)))
def pairs(W,plain=False):
    out=[]
    for rec,ws in W.items():
        k=sorted(ws)
        for x in range(len(k)):
            for y in range(x+1,len(k)):
                a,b=ws[k[x]],ws[k[y]]; lo,hi=max(a[0,0],b[0,0]),min(a[-1,0],b[-1,0])
                if hi-lo<120: continue
                p=a[(a[:,0]>=lo)&(a[:,0]<=hi)]; q=b[(b[:,0]>=lo)&(b[:,0]<=hi)]
                if len(p)<4 or len(q)<4: continue
                g=float(tr(p[:,1].mean()-q[:,1].mean()))
                if abs(g)<12: continue
                out.append((rec,k[x],k[y],math.cos(math.radians(g)),drift(p[:,0],p[:,1],plain),drift(q[:,0],q[:,1],plain)))
    return out
def tab(paths,mineflag=False):
    W=defaultdict(lambda:defaultdict(list))
    for p in paths:
        for r in csv.DictReader(gzip.open(p,'rt') if p.endswith('.gz') else open(p)):
            if r.get('tilt','0')!='0': continue
            W[r['recording']][int(r['whale'])].append((float(r['second']),float(r['bearing'])))
    o={}
    for rec,ws in W.items():
        o[rec]={}
        for k,v in ws.items(): v=np.array(sorted(v)); v[:,1]=unwrap(v[:,1]); o[rec][k]=v
    return o
class S: pass
def mk(P,wk=monday):
    s=S(); a=np.array([p[3:] for p in P],float); c,z1,z2=a.T; s.sg=np.sign(c*z1*z2); s.low=np.minimum(abs(z1),abs(z2))
    s.cl=np.array([math.erf(abs(x)/2**.5)*math.erf(abs(y)/2**.5) for x,y in zip(z1,z2)]); s.w=abs(c); s.ws=abs(c*z1*z2); s.wk=np.array([wk(p[0]).toordinal() for p in P]); s.n=len(P); return s
def cut(s,m):
    o=S(); [setattr(o,k,getattr(s,k)[m]) for k in ('sg','low','cl','w','ws','wk')]; o.n=int(m.sum()); return o
def draw(sets,wt,B=300000,seed=7):
    u=np.unique(np.concatenate([s.wk for s in sets])); T=[]
    for s in sets:
        w=getattr(s,wt); i=np.searchsorted(u,s.wk); T.append(np.array([np.bincount(i,x,len(u)) for x in (w*s.sg,w,w*s.cl)]))
    rng=np.random.default_rng(seed); out=[[] for _ in sets]
    for _ in range(B//50000):
        n=rng.multinomial(len(u),np.full(len(u),1/len(u)),size=50000).astype(float)
        for o,t in zip(out,T): o.append(n@t.T)
    return [t.sum(1) for t in T],[np.concatenate(o) for o in out]
iv=lambda x:'(%+.3f to %+.3f)'%tuple(np.nanpercentile(x,[2.5,97.5]))
np.seterr(all='ignore')
G=((2,9,'>=2'),(1,2,'1-2'),(-1,1,'<1'))
def groups(s,name,likes):
    own=None
    for lo,hi,n in G:
        k=cut(s,(s.low>=lo)&(s.low<hi)); (t,),(d,)=draw([k],'w'); see,cl=t[0]/t[1],t[2]/t[1]; own=see/cl if own is None else own
        print(f'{name} {n}: {k.n} ({k.n/s.n:.1%}) signs {see:+.3f} {iv(d[:,0]/d[:,1])} clear {cl:.3f} own {own*cl:+.3f}',' '.join(f'{m} {l*cl:+.3f}' for m,l in likes.items()))
    return own
def gap(X,Y,wt,name):
    (a,b),(d,e)=draw([X,Y],wt); f=lambda a,b:(a[...,0]/a[...,1],b[...,0]/b[...,1],a[...,0]/a[...,2]*(a[...,2]/a[...,1]-b[...,2]/b[...,1]),b[...,0]/b[...,1]-a[...,0]/a[...,2]*b[...,2]/b[...,1])
    x,y,E,D=f(a,b); dx,dy,dE,dD=f(d,e); print(f'{name} [{X.n},{Y.n}]: matched {x:+.3f} {iv(dx)} others {y:+.3f} {iv(dy)} gap {x-y:+.3f} {iv(dx-dy)} errors {E:+.4f} {iv(dE)} rest {-D:+.3f} {iv(-dD)}  share of draws rest<=0 {np.mean(dD>=0):.4f}')
A=tab([aeon+'/inner-tracks.csv.gz',aeon+'/course-tracks.csv.gz']); T=mk(pairs(A)); la=groups(T,'author',{})
(t,),(d,)=draw([T],'w'); print('author all',T.n,'signs %+.3f'%(t[0]/t[1]),iv(d[:,0]/d[:,1]),'clear %.3f'%(t[2]/t[1]))
M=tab([mine]); L={(r['recording'],int(r['a']),int(r['b'])):r for r in csv.DictReader(open(lists))}; recs={k[0] for k in L}
for plain in (False,True):
    P=pairs({r:M[r] for r in M if r in recs},plain); kk=[(p[0],p[1],p[2]) for p in P]; print('\n== plain' if plain else '\n== far.py error','pairs',len(P),'same as lists',set(kk)==set(L))
    m=np.array([L[k]['matched']=='True' for k in kk]); g2=np.array([L[k]['group2']=='True' for k in kk])
    for wn,wk in (('mon',monday),('thu',thursday)):
        s=mk(P,wk); X,Y=cut(s,m),cut(s,~m); print('--',wn,'posted scores',(X.ws*X.sg).sum()/X.ws.sum(),(Y.ws*Y.sg).sum()/Y.ws.sum())
        lm=groups(X,'217',{'author':la}); groups(Y,'314',{'217':lm,'author':la})
        c=lambda s:cut(s,s.low>=2)
        gap(X,Y,'w','signs'); gap(X,Y,'ws','score weight'); gap(c(X),c(Y),'w','clear')
        if wn=='mon':
            for w in (dt.date(2023,6,19),dt.date(2023,7,17)):
                n=lambda s:cut(s,s.wk!=w.toordinal()); print(' without',w,'clear there',c(X).n-c(n(X)).n,c(Y).n-c(n(Y)).n); gap(n(X),n(Y),'w','  signs'); gap(n(X),n(Y),'ws','  score weight'); gap(c(n(X)),c(n(Y)),'w','  clear')
            if not plain:
                print('clear others with partnerless track',int((~m&~g2&(s.low>=2)).sum())); 
                v={}
                for w in np.unique(s.wk):
                    q=cut(s,(s.wk!=w)&(s.low>=2)); mm=m[(s.wk!=w)&(s.low>=2)]; h=lambda z,k:(z.w[k]*z.sg[k]).sum()/z.w[k].sum(); v[str(dt.date.fromordinal(int(w)))]=h(q,mm)-h(q,~mm)
                print('leave one week out, clear gap',sorted((round(x,3),w) for w,x in v.items())[:3])
                print('within groups'); [gap(cut(X,(X.low>=a)&(X.low<b)),cut(Y,(Y.low>=a)&(Y.low<b)),'w','  '+n) for a,b,n in G]
# own matching
turns={}
for l in open(first):
    q=re.match(r'(\S+) turn: mirror (-?1) ([+-][\d.]+)',l)
    if q: turns[q[1]]=(int(q[2]),float(q[3]))
dep={r['recording']:r['deployment'] for r in csv.DictReader(open(sample))}
tp={(p[0],frozenset(p[1:3])) for p in pairs({r:A[r] for r in A if r in dep})}; one={}
for r in dep:
    if r not in A or r not in M: continue
    ia,ib=sorted(A[r]),sorted(M[r]); f,g=turns[dep[r]]; C=np.full((len(ia),len(ib)),99.)
    for i,x in enumerate(ia):
        for j,y in enumerate(ib):
            a={int(t):b for t,b in A[r][x]}; b={int(t):b for t,b in M[r][y]}; c=set(a)&set(b)
            if len(c)>=3: C[i,j]=np.median([abs(float(tr(a[t]-(f*b[t]+g)))) for t in c])
    I,J=linear_sum_assignment(np.minimum(C,7)); 
    for i,j in zip(I,J):
        if C[i,j]<=6: one[(r,ib[j])]=ia[i]
tr2={k for k in L if (k[0],k[1]) in one and (k[0],k[2]) in one and (k[0],frozenset((one[(k[0],k[1])],one[(k[0],k[2])]))) in tp}
s217={k for k in L if L[k]['matched']=='True'}
print('\nmy matching: whales with a track',len(one),'table pairs in sample',len(tp),'my matched pairs',len(tr2),'lists 217:',len(s217),'in both',len(tr2&s217),'only mine',sorted(tr2-s217),'only lists',sorted(s217-tr2)); print('other pairs with a partnerless track',sum((k not in s217) and not((k[0],k[1]) in one and (k[0],k[2]) in one) for k in L))
