"""Our 531 pairs of the first run split by how clear their drifts are; own program for the plan in plan.md.
usage: split.py mine.csv lists.csv inner-tracks.csv.gz course-tracks.csv.gz"""
import sys,itertools
import numpy as np,pandas as pd
from scipy.special import erf
turn=lambda x:(np.asarray(x,float)+180)%360-180
def line(t,b,plain):
    """drift over its error, cut at 3; bearings unwrapped"""
    y=np.degrees(np.unwrap(np.radians(b))); t=(t-t.mean())/60; y0=y-y.mean(); s=t@y0/(t@t); r=y0-s*t; v=r@r/max(len(t)-2,1)
    e=np.sqrt(v/(t@t)) if plain else np.sqrt(2*max(v,.05**2)/(t@t)); return np.clip(s/max(e,1e-6),-3,3),y.mean()
def pairs(D,plain=False):
    R=[]
    for (rec,day),g in D.groupby(['recording','day']):
        W={w:(h.second.values.astype(float),h.bearing.values) for w,h in g.sort_values('second').groupby('whale')}
        for a,b in itertools.combinations(W,2):
            (ta,ba),(tb,bb)=W[a],W[b]; lo,hi=max(ta[0],tb[0]),min(ta[-1],tb[-1])
            if hi-lo<120: continue
            i,j=(ta>=lo)&(ta<=hi),(tb>=lo)&(tb<=hi)
            if i.sum()<4 or j.sum()<4: continue
            za,ma=line(ta[i],ba[i],plain); zb,mb=line(tb[j],bb[j],plain); gap=float(turn(ma-mb))
            if abs(gap)>=12: R.append((rec,day,a,b,np.cos(np.radians(gap)),za,zb))
    P=pd.DataFrame(R,columns='recording day a b c za zb'.split()); d=(pd.to_datetime(P.recording.str.extract(r'\.(\d{8})')[0])-pd.Timestamp('1970-01-01')).dt.days
    P['mon'],P['thu']=(d-4)//7,d//7; P['s']=np.sign(P.c*P.za*P.zb); P['low']=np.minimum(P.za.abs(),P.zb.abs()); P['clear']=erf(P.za.abs()/2**.5)*erf(P.zb.abs()/2**.5)
    P['wsign']=P.c.abs(); P['wscore']=(P.c*P.za*P.zb).abs(); return P
GR=(('2 or more',2,9),('1 to 2',1,2),('below 1',-1,1))
class Draw:
    def __init__(self,week,B,seed): self.u=np.unique(week); self.i=np.random.default_rng(seed).integers(len(self.u),size=(B,len(self.u)))
    def sums(self,P,w,wk):
        k=np.searchsorted(self.u,P[wk].values); m=np.c_[np.bincount(k,P[w]*P.s,len(self.u)),np.bincount(k,P[w],len(self.u)),np.bincount(k,P[w]*P.clear,len(self.u))]
        return m.sum(0),np.array([m[i].sum(0) for i in np.array_split(self.i,1)[0]]) if len(self.i)<1 else np.stack([m[:,c][self.i].sum(1) for c in range(3)],1)
q=lambda x:'%+.3f to %+.3f'%tuple(np.nanpercentile(x,[2.5,97.5]))
def groups(P,name,like,w='wsign',wk='mon',B=100000,seed=0):
    D=Draw(P[wk].values,B,seed); own=None
    for n,lo,hi in GR:
        k=P[(P.low>=lo)&(P.low<hi)]; (a,b,c),d=D.sums(k,w,wk); see,cl=a/b,c/b; own=see/cl if own is None else own
        print(f'  {name:28s} {n:10s} {len(k):4d} pairs ({len(k)/len(P):.0%}): signs agree {see:+.3f} ({q(d[:,0]/d[:,1])}), {(k.s>0).sum()} of {len(k)} plainly; clear share {cl:.3f}; foretold by own first group {own*cl:+.3f}'+''.join(f', by {m} {l*cl:+.3f}' for m,l in like.items()))
    return own
def whole(X,Y,w,wk,B,seed,name):
    """X matched pairs, Y other pairs"""
    D=Draw(np.r_[X[wk].values,Y[wk].values],B,seed); (a,b,c),d=D.sums(X,w,wk); (e,f,g),h=D.sums(Y,w,wk); d,h=d.T,h.T
    with np.errstate(invalid='ignore',divide='ignore'):
        L=d[0]/d[2]; print(f'  {name} [{wk}, seed {seed}]: matched {a/b:+.4f} ({q(d[0]/d[1])}), others {e/f:+.4f} ({q(h[0]/h[1])}); clear share {c/b:.4f} and {g/f:.4f}; likeness {a/c:+.4f} and {e/g:+.4f} ({q(h[0]/h[2])})')
        G,E,R=a/b-e/f,a/c*(c/b-g/f),e/f-a/c*g/f; print(f'     gap G {G:+.4f} ({q(d[0]/d[1]-h[0]/h[1])}); errors take off {E:+.4f} ({q(L*(d[2]/d[1]-h[2]/h[1]))}); foretold for the others {a/c*g/f:+.4f}; rest D {R:+.4f} ({q(h[0]/h[1]-L*h[2]/h[1])}); likeness others less matched {e/g-a/c:+.4f} ({q(h[0]/h[2]-L)}); draws with D>=0 {np.nanmean(h[0]/h[1]-L*h[2]/h[1]>=0):.4f}')
if __name__=='__main__':
    M=pd.read_csv(sys.argv[1]); M['day']=M.deployment+M.recording.str.extract(r'\.(\d{8})')[0]; L=pd.read_csv(sys.argv[2])
    A=pd.concat([pd.read_csv(f) for f in sys.argv[3:5]]); A=A[A.tilt==0].rename(columns={'station_day':'day'})
    for f in sys.argv[3:5]: print(f.split('/')[-1],len(pd.read_csv(f)),'rows')
    T=pairs(A); print('the author\'s 260 pairs, my program:',len(T)); la=groups(T,'author',{},B=100000)
    for plain in (False,True):
        P=pairs(M[M.recording.isin(set(L.recording))],plain).merge(L,on=['recording','a','b'],how='outer',indicator=True); assert (P._merge=='both').all(),P._merge.value_counts()
        X,Y=P[P.matched],P[~P.matched]; print('\n=====','plain error' if plain else 'error as in far.py','; pairs',len(P),len(X),len(Y),'score %+.4f %+.4f'%tuple((p.wscore*p.s).sum()/p.wscore.sum() for p in (X,Y)))
        for wk in ('mon','thu'):
            for seed in (0,1):
                print(f'groups [{wk}, seed {seed}]'); lm=groups(X,'matched 217',{'author':la},wk=wk,seed=seed); groups(Y,'others 314',{'matched':lm,'author':la},wk=wk,seed=seed)
                whole(X,Y,'wsign',wk,100000,seed,'step 2, signs weighted by angle'); whole(X,Y,'wscore',wk,100000,seed,'step 3, weight of the posted score')
                for n,lo,hi in GR: whole(X[(X.low>=lo)&(X.low<hi)],Y[(Y.low>=lo)&(Y.low<hi)],'wsign',wk,100000,seed,'within group '+n)
