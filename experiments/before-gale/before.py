"""before.py HOURS.csv FILES.csv TRAINS.csv.gz wind.csv.gz [--real] [--first]: are sperm whales heard less in the three days before a gale? (plan.md)
HOURS.csv is made by gulf-calendar/hours.py from S397G, FILES.csv and TRAINS.csv.gz are of deep-gulf by @abarsegov, wind.csv.gz holds hourly ERA5 wind.
Without --real the wind is only ever laid over the whales at a wrong date.
S9 from 2 April 2020 on is left out, those files are sound of S7 from 2018 (SOURCES.md, SRHGOM). --first keeps them, as in the first count"""
import sys,csv,gzip,datetime as D,numpy as np
REAL='--real' in sys.argv; FIRST='--first' in sys.argv; rng=np.random.default_rng(25); hrs=lambda t,t0:int((t-t0).total_seconds()//3600)
W=list(csv.reader(gzip.open(sys.argv[4],'rt')))
def wind(n,N): c=W[0].index(n); v=[float(r[c]) for r in W[1:] if r[c]]; return np.array(v[:N])
def first():
    """share of the five-minute bins of an hour with clicks, 2010 to 2017"""
    T0=D.datetime(2010,5,1); N=63600; S=('MC','GC','DT'); P=np.full((3,N),np.nan)
    for r in csv.DictReader(open(sys.argv[1])):
        i=hrs(D.datetime.strptime(r['hour'],'%Y-%m-%dT%H'),T0)
        if float(r['effort'])>=6 and 0<=i<N: P[S.index(r['site']),i]=min(1,int(r['pos'])/float(r['effort']))
    return S,P,np.array([wind(s,N) for s in S])
def second():
    """is there a train of clicks in the two minutes read of every hour, 2018 to 2020"""
    T0=D.datetime(2018,5,1); N=21900; W=dict(s6='A',s7='G'); near=lambda d:W.get(d[6:8]) or {'dep01_s3':'B','dep02_s3':'B','dep01_s1':'C','dep02_s1':'C','dep03_s1':'D','dep03_s3':'D','dep04_s3':'D','dep02_s9_2':'E'}.get(d,'F')
    K={(r['recorder'],r['file']) for r in csv.DictReader(gzip.open(sys.argv[3],'rt'))}; S=sorted({r[0] for r in K}); P=np.full((len(S),N),np.nan)
    for r in csv.DictReader(open(sys.argv[2])):
        i=hrs(D.datetime.fromisoformat(r['start']),T0)
        if r['deployment']=='dep04_s9' and r['name']>='20200402' and not FIRST: continue
        if r['deployment'] in S and 0<=i<N: P[S.index(r['deployment']),i]=(r['deployment'],r['name']) in K
    w={n:wind(n,N) for n in 'ABCDEFG'}; return S,P,np.array([w[near(s)] for s in S])
def zones(v,lim,H=72):
    """hours before, during and after gales. Gale hours up to 24 h apart are one gale"""
    N=len(v)
    h=np.flatnonzero(v>=lim); g=[]
    for t in h:
        if g and t-g[-1][1]<=24: g[-1][1]=t
        else: g.append([t,t])
    bef=np.zeros(N,bool); aft=bef.copy(); dur=bef.copy()
    for a,b in g: bef[max(0,a-H):a]=1; aft[b+1:b+1+H]=1; dur[a:b+1]=1
    return bef&~aft&~dur,aft&~dur,dur,bef|aft|dur,g
def expect(p,v,far,cls):
    """usual share: same recorder, 30 days either way, same class of wind, away from gales, at least 24 such hours"""
    N=len(p); e=np.full(N,np.nan)
    for c in range(3):
        m=(cls==c)&~far&np.isfinite(p); a=np.r_[0,np.cumsum(np.where(m,p,0))]; n=np.r_[0,np.cumsum(m)]; i=np.arange(N); lo=np.maximum(0,i-720); hi=np.minimum(N,i+721); k=n[hi]-n[lo]
        with np.errstate(all='ignore'): e=np.where(cls==c,np.where(k>=24,(a[hi]-a[lo])/k,np.nan),e)
    return e
SET=[first(),second()]; LIM=(12.5,15.); ZN={(i,l,s):zones(SET[i][2][s],l) for i in (0,1) for l in LIM for s in range(len(SET[i][0]))}
def tally(i,lim,k=0,pick=0,plant=0.,only=None):
    """hours with whales and usual hours in calm hours before (pick 0) or after (pick 1) gales, whales moved by k hours"""
    o=u=0.; S,P,V=SET[i]
    for s in range(len(S)) if only is None else only:
        p=np.roll(P[s],k); Z=ZN[i,lim,s]; cls=np.digitize(V[s],(5,7.5,10))
        if plant: p=np.where(Z[pick],p*(1-plant),p)
        e=expect(p,V[s],Z[3],cls); w=Z[pick]&(cls<3)&np.isfinite(e)&np.isfinite(p); o+=p[w].sum(); u+=e[w].sum()
    return np.array([o,u])
rel=lambda t:t[0]/t[1]-1
def block(a):
    """one line of the result for each record: a limit of wind and before (0) or after (1)"""
    lim,pick,sh=a; K=len(sh[0]); nm=('three days BEFORE','three days after')[pick]; out=[]
    T=np.array([[tally(i,lim,sh[i][j],pick) for i in (0,1)] for j in range(K)]); Q={'both sets':T.sum(1),'2010 to 2017':T[:,0],'2018 to 2020':T[:,1]}
    for n,t in Q.items():
        q=t[:,0]/t[:,1]-1; out.append('%.1f m/s, %s, %s: wrong dates %+.1f%%, spread %.1f%%, 5%% lie below %+.1f%%'%(lim,nm,n,100*q.mean(),100*q.std(),100*np.quantile(q,.05)))
        if REAL: r=sum(tally(i,lim,0,pick) for i in ((0,1) if n[0]=='b' else (0,) if n[3]=='0' else (1,))); out[-1]+=' | REAL %+.1f%% (%.0f hours with whales, usual %.0f), one-sided p %.4f'%(100*rel(r),*r,(1+(q<=rel(r)).sum())/(K+1))
        if n[0]=='b' and pick==0 and lim==12.5:
            for x in (.10,.15,.19): z=np.array([rel(sum(tally(i,lim,sh[i][j],0,x) for i in (0,1))) for j in range(200)]); out.append('   planted loss of %.0f%%: found %.0f%% of the time'%(100*x,100*np.mean(z<np.quantile(q,.05))))
    return '\n'.join(out)
if __name__=='__main__':
    from multiprocessing import Pool
    for i in (0,1): print(('2010 to 2017','2018 to 2020')[i],' '.join('%s %d'%(s,len(ZN[i,12.5,j][4])) for j,s in enumerate(SET[i][0])),'gales from 12.5 m/s')
    K=1000; sh=[rng.integers(24*45,len(SET[i][2][0])-24*45,K) for i in (0,1)]
    with Pool(4) as p: print('\n'.join(p.map(block,[(l,k,sh) for l in LIM for k in (0,1)])))
    if REAL:
        for i in (0,1):
            t=[tally(i,12.5,only=(j,)) for j in range(len(SET[i][0]))]; print(' '.join('%s %+.0f%%'%(s,100*rel(x)) if x[1] else '%s no scored hour'%s for s,x in zip(SET[i][0],t)))
