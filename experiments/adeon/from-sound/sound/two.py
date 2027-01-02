"""after the first score: the same whales from two landers, 28 October to 16 November 2019 (AMAR384 and AMAR705, 89 m apart by the archive).
Every step from the sound with the finished rules. usage: two.py calib | two.py tracks k n [calib.json stem] | two.py compare [stem]"""
import sys,glob,json,pickle; import numpy as np,pandas as pd,pipeline as P,finder,positions
H=868.; X=pd.read_csv('../data/list/two-pairs.csv'); wrap=lambda x:np.angle(np.exp(1j*x)); ang=lambda a,b:float(np.degrees(np.arccos(np.clip(np.dot(a,b),-1,1))))
def load(b): z=np.load(f'../data/clk2/{b}.npz'); return z['t'],z['d'],z['res'],z['cor'],z['snr'],float(z['dur'])
def calib():
    O={}
    for k,c in ((384,'recording_384'),(705,'recording_705')):
        L=[load(b)[:5] for b in X[c]]; S,sh,n=P.shape(L); Z=[P.good(*l[:3],S) for l in L]; start=json.load(open('dev/lean-seek-2.json'))['starts'][0] if k==384 else (1.,0,0); up,A,h=P.vertical(Z,H,start); O[k]=dict(S=S.tolist(),up=up.tolist(),share=sh,n=n); print(k,len(L),'recordings, loud clicks',n,'on the ellipsoid',round(sh,4),'upright',np.round(up,4),'last step',h[-1])
        for s in up+np.array(((0,.25,0),(0,-.25,0),(0,0,.25),(0,0,-.25))): v,_,_=P.vertical(Z,H,s); print('   another start:',None if v is None else round(ang(up,v),2),'degrees away')
    j=json.load(open('dev/calib.json')); print('AMAR705: upright of these weeks and of the scored season differ by',round(ang(j['up'],O[705]['up']),2),'degrees'); O['season705']=dict(S=j['S'],up=j['up']); json.dump(O,open('dev/two-calib.json','w'))
def tracks(k,n,cal='dev/two-calib.json',stem='two'):
    O=json.load(open(cal)); out=[]
    for x in list(X.itertuples())[k::n]:
        r=[]
        for c,b in (('384',x.recording_384),('705',x.recording_705),('season705',x.recording_705)):
            t,d,res,_,_,dur=load(b); S,up=np.array(O[c]['S']),np.array(O[c]['up']); t,u=P.good(t,d,res,S); r.append(P.recording(t,u,up,H,dur) if len(t)>=50 else dict(W=[],tracks=[],far=[]))
        out.append((x.recording_384,x.recording_705,*r))
    pickle.dump(out,open(f'dev/{stem}-{k}.pkl','wb')); print(k,len(out),[sum(len(o[i]['W']) for o in out) for i in (2,3,4)])
def lags(a,b,mid,wide,w=.01):
    """how many clicks of a have one of b at one common lag near mid, best place"""
    i=np.searchsorted(b,a+mid-wide); j=np.searchsorted(b,a+mid+wide); L=np.sort(np.concatenate([b[p:q]-x for x,p,q in zip(a,i,j)]+[np.zeros(0)]))
    if len(L)<5: return 0,0.,0
    n=np.searchsorted(L,L+w,side='right')-np.arange(len(L)); k=int(n.argmax()); return int(n[k]),float(np.median(L[k:k+n[k]])),len(L)*w/(2*wide)
def same(a,b,mid,wide=.4):
    """share of the clicks of the shorter track with a partner at a lag that is steady over 30 s, over the time both cover"""
    lo,hi=max(a[0],b[0]-mid),min(a[-1],b[-1]-mid)
    if hi-lo<60: return 0.,0,0.
    n=c=m=0
    for s in np.arange(lo,hi,30.):
        x=a[(a>=s)&(a<s+30)]; y=b[(b-mid>=s-1)&(b-mid<s+31)]
        if len(x)<5 or len(y)<5: continue
        q,_,e=lags(x,y,mid,wide); n+=q; c+=e; m+=min(len(x),((y-mid>=s)&(y-mid<s+30)).sum())
    return (n/m if m else 0.),m,(c/m if m else 0.)
def clock(x,use,wide=100.):
    """how far the two clocks are apart: the best lag of any whale of one lander with any whale of the other, 30 ms wide, searched within 100 s"""
    a,b,p,q,qs=x; mid=(P.stamp(a)-P.stamp(b))*3600.; best=None
    for t in p['tracks']:
        for r in (q,qs)[use]['tracks']:
            d=(np.unique(r)[None,:]-np.unique(t)[:,None]-mid).ravel(); d=np.sort(d[np.abs(d)<wide])
            if len(d)<10: continue
            n=np.searchsorted(d,d+.03,side='right')-np.arange(len(d)); k=int(n.argmax())
            if best is None or n[k]>best[0]: best=(int(n[k]),float(np.median(d[k:k+n[k]])))
    return best
def pairs(use,stem='two'):
    """clock lag of every pair of recordings, then the same whales"""
    A=sorted(sum((pickle.load(open(f,'rb')) for f in sorted(glob.glob(f'dev/{stem}-?.pkl'))),[]),key=lambda x:x[0]); T=[];N=[]; Q=[clock(x,use) for x in A]
    g=np.array([o is not None and o[0]>=35 for o in Q]); h=np.array([P.stamp(x[0]) for x in A])/24.; o=np.array([x[1] if x else np.nan for x in Q]); c=np.polyfit(h[g],o[g],1)
    for _ in range(3): e=np.abs(o-np.polyval(c,h)); c=np.polyfit(h[g&(e<1)],o[g&(e<1)],1)
    print(f'clocks: apart by {np.polyval(c,h[0]):+.2f} s on the first day, {c[0]:+.3f} s a day more, from {int((g&(e<1)).sum())} recordings; others that point elsewhere: {int((g&(e>=1)).sum())}')
    for (a,b,p,q,qs),t in zip(A,h):
        q=(q,qs)[use]; mid0=(P.stamp(a)-P.stamp(b))*3600.; ta=[np.unique(x) for x in p['tracks']]; tb=[np.unique(x) for x in q['tracks']]
        if not ta or not tb: N.append((a,len(ta),len(tb),0,0,0)); continue
        best=(0,mid0+np.polyval(c,t))
        l=best[1]; s=np.array([[same(i,j,l)[0] for j in tb] for i in ta]); e=np.array([[same(i,j,l)[2] for j in tb] for i in ta]); m=np.array([[same(i,j,l)[1] for j in tb] for i in ta]); h=0; I=set();J=set()
        for i,j in sorted(np.ndindex(*s.shape),key=lambda ij:-s[ij]):
            if s[i,j]<.4 or s[i,j]<2.5*e[i,j] or m[i,j]<20 or i in I or j in J: continue
            I.add(i);J.add(j);h+=1; v,w=p['W'][i],q['W'][j]; tv,tw=np.arange(len(v))*30+15.+l,np.arange(len(w))*30+15.; g=np.isfinite(w[:,3])
            if g.sum()<2: continue
            f=lambda y:np.interp(tv,tw[g],y[g],left=np.nan,right=np.nan); near=np.array([np.abs(tw[g]-z).min()<=30 for z in tv]); zb=w[:,3]*np.exp(1j*w[:,2]); zb=f(zb.real)+1j*f(zb.imag)
            for k in np.flatnonzero(np.isfinite(v[:,3])&near&np.isfinite(zb)): T.append((a[8:16],a,i,j,k,s[i,j],v[k,3]*np.cos(v[k,2]),v[k,3]*np.sin(v[k,2]),zb[k].real,zb[k].imag,v[k,4],f(w[:,4])[k]))
        N.append((a,len(ta),len(tb),h,l-mid0,best[0]))
    return pd.DataFrame(T,columns='day rec i j k share xa ya xb yb da db'.split()),pd.DataFrame(N,columns='rec n384 n705 same off hits'.split())
def fit(w):
    """one turn, one mirror perhaps, one shift between the two frames: b = s(a) e^(i t) + c, robust"""
    from scipy.optimize import least_squares
    a,b=(w.xa+1j*w.ya).values,(w.xb+1j*w.yb).values; r=(np.abs(a)+np.abs(b))/2; best=None
    for m in (0,1):
        z=np.conj(a) if m else a; t0=np.angle(np.sum(b*np.conj(z)/np.abs(b*z))); f=lambda p:(lambda e:np.r_[e.real,e.imag]/np.r_[.02*r+10,.02*r+10])(b-z*np.exp(1j*p[0])-(p[1]+1j*p[2])); s=least_squares(f,(t0,0,0),loss='cauchy',x_scale=(.01,50,50))
        if best is None or s.cost<best[0]: best=(s.cost,m,s.x)
    _,m,p=best; z=np.conj(a) if m else a; return m,p,b-z*np.exp(1j*p[0])-(p[1]+1j*p[2]),z*np.exp(1j*p[0])+(p[1]+1j*p[2])
def compare(stem='two'):
    for use,n in ((0,'each lander with the upright of these weeks'),(1,'AMAR705 with the upright and shape of the scored season')):
        T,N=pairs(use,stem); w=T.groupby(['day','rec','i','j']).median(numeric_only=True).reset_index(); m,p,e,z=fit(w); b=w.xb+1j*w.yb; ra,rb=np.abs(z),np.abs(b); w['ra'],w['rb'],w['dz'],w['off']=ra,rb,w.da-w.db,np.abs(e); w['dr']=ra-rb; w['db_']=np.degrees(wrap(np.angle(z)-np.angle(b)))
        T.to_csv(f'dev/{stem}-windows-{use}.csv',index=False); w.round(3).to_csv(f'dev/{stem}-whales-{use}.csv',index=False); N.to_csv(f'dev/{stem}-recs-{use}.csv',index=False)
        print(f'\n{n}: {len(N)} pairs of recordings, whales {N.n384.sum()} and {N.n705.sum()}, the same {N.same.sum()}; names off by {N.off.median():+.1f} s; AMAR384 stands {np.hypot(p[1],p[2]):.0f} m from AMAR705, turn {np.degrees(p[0]):.1f} degrees, mirror {m}')
        for lo,hi in ((0,1500),(1500,2500),(2500,4500),(0,4500)):
            q=(rb>=lo)&(rb<hi)
            if q.sum()<4: continue
            x=w[q]; print(f'  {lo}-{hi} m: {q.sum()} whales on {x.day.nunique()} days; place apart: middle {x.off.median():.0f} m, 90% within {x.off.quantile(.9):.0f} m; range after the shift: middle {x.dr.median():+.0f} m ({(x.dr/x.rb).median():+.1%}), half within {(x.dr-x.dr.median()).abs().median():.0f} m; bearing half within {x.db_.abs().median():.1f} deg; depth: middle {x.dz.median():+.0f} m, half within {x.dz.abs().median():.0f} m, over 100 m apart {np.mean(np.abs(x.dz)>100):.0%}, r {np.corrcoef(x.da,x.db)[0,1]:.2f}')
if __name__=='__main__':
    c=sys.argv[1]; calib() if c=='calib' else tracks(int(sys.argv[2]),int(sys.argv[3]),*sys.argv[4:]) if c=='tracks' else compare(*sys.argv[2:])
