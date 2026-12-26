"""crowds.py : exploratory, after the planned score. Crowds made only of whales recorded alone, from their click tables (no sound, no added noise), measured by the author's finder.
  crowds.py make          who meets whom: crowds-REC.csv (reads REC-all.pkl; no crowd is measured)
  crowds.py run REC PART PARTS     measures: crowds-REC.PART.pkl"""
import csv,os,pickle,sys,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
SIZE={'0':(1,),'1':(2,),'2-3':(3,4),'4-7':(5,6,7,8)}; ROUNDS=12; FOLDS={'384':6,'705':4}; turn=lambda x:abs((x+180)%360-180); day=lambda n:n.split('.')[1][:8]
def nearest(b): return [turn(np.delete(b,k)-b[k]).min() for k in range(len(b))]
def make():
    import pandas as pd
    H=os.path.dirname(os.path.abspath(__file__)); T=pd.read_csv(H+'/../../repo/experiments/adeon/pace-development.csv')
    for r in ('384','705'):
        R=pickle.load(open(f'{r}-all.pkl','rb'))['rec']; lone={s['recording'] for f in ('all','one') for s in csv.DictReader(open(f'{H}/sample-{r}-{f}.csv')) if s['group'] in ('lone','one')}
        L=sorted(n for n in lone if len(R[n]['whales'])==1 and R[n]['whales'][0]['uneven']<.10); B={n:float(R[n]['whales'][0]['row'][6]) for n in L}; rng=np.random.default_rng([20261225,int(r),4])
        fold={}; count=[0]*FOLDS[r]; days=sorted({day(n) for n in L}); big={d:sum(day(n)==d for n in L) for d in days}
        for d in sorted(rng.permutation(days),key=lambda d:-big[d]): f=int(np.argmin(count)); count[f]+=big[d]; fold.update({n:f for n in L if day(n)==d})
        real={g:[] for g in SIZE}
        for _,q in T[T.recording.str.startswith('AMAR'+r)].groupby('recording'):
            z=q.bearing.values; g=next((g for g,k in SIZE.items() if len(z) in k or (g=='2-3' and len(z) in (3,4))),None)
            if g and len(z)>1: real[g]+=nearest(z)
        def rows(arm,s,rng):
            out=[]
            for f in range(FOLDS[r]):
                F=[n for n in L if fold[n]==f]
                for g,ks in SIZE.items():
                    for q in range(1 if g=='0' else ROUNDS):
                        k=ks[q%len(ks)]; p=list(rng.permutation(F)) if s is None else sorted(F,key=lambda n:(B[n]+rng.normal(0,s))%360)
                        if s is not None: c=int(rng.integers(len(p))); p=p[c:]+p[:c]
                        out+=[(arm,f,g,k,' '.join(p[j:j+k])) for j in range(0,len(p)-k+1,k)]
            return out
        share=lambda rows:np.array([[np.mean(np.array(v)<e) for e in (10,20,40)] for g in ('1','2-3','4-7') for v in [[x for w in rows if w[2]==g for x in nearest(np.array([B[n] for n in w[4].split()]))]]])
        want=np.array([[np.mean(np.array(real[g])<e) for e in (10,20,40)] for g in ('1','2-3','4-7')]); tries={s:share(rows('close',s,np.random.default_rng([20261225,int(r),5]))) for s in (5,10,15,20,30,40,60)}
        best=min(tries,key=lambda s:abs(tries[s]-want).sum()); J=rows('lot',None,rng)+rows('close',best,np.random.default_rng([20261225,int(r),5]))
        with open(f'crowds-{r}.csv','w') as fh: w=csv.writer(fh,lineterminator='\n'); w.writerow('crowd arm fold group whales members'.split()); w.writerows((i,*j) for i,j in enumerate(J))
        print(f'AMAR{r}: {len(L)} lone whales, folds {count}, {len(J)} crowds; nearest whale within 10, 20, 40 degrees, groups 1, 2-3, 4-7: real {want.round(2).tolist()}; by lot {share([j for j in J if j[0]=="lot"]).round(2).tolist()}; close (spread {best} degrees) {tries[best].round(2).tolist()}')
def share_of(t,x):
    i=np.searchsorted(x,t); return float((np.minimum(abs(t-x[np.clip(i-1,0,len(x)-1)]),abs(t-x[np.clip(i,0,len(x)-1)]))<=.002).mean()) if len(x) else 0.
def run(r,a,b):
    import chain
    u=pickle.load(open(f'{r}-all.pkl','rb')); cal,R=u['cal'],u['rec']; box=f'crowds-{r}.{a}.box'; os.makedirs(box,exist_ok=True); out=[]; t0=time.time(); C={}
    def table(n):
        if n not in C:
            p=next(q for q in (f'c{r}/{n}.npz',f'c{r}one/{n}.npz') if os.path.exists(q))
            with np.load(p) as z: C[n]=(z['d'],z['noise'])
        return C[n]
    for j in list(csv.DictReader(open(f'crowds-{r}.csv')))[a::b]:
        N=j['members'].split(); Z=[table(n) for n in N]; sec=min(len(z[1]) for z in Z); d=np.concatenate([z[0] for z in Z]); d=d[d[:,0]<sec]; d=d[np.argsort(d[:,0],kind='stable')]
        while len(N)>1:                                            # the click finder keeps one peak in 8 ms: of two closer clicks the louder one stays
            q=np.flatnonzero(np.diff(d[:,0].astype(float))<.008)
            if not len(q): break
            loud=d[:,1]+d[:,5]; bad=np.where(loud[q]<loud[q+1],q,q+1); d=np.delete(d,np.unique(bad),0)
        W=chain.found(d,Z[0][1][:sec],cal,N[0],box); T=[]
        for w in W: s=[share_of(w['clicks'],R[n]['whales'][0]['all']) for n in N]; k=int(np.argmax(s)); T.append(dict(interval=w['interval'],uneven=w['uneven'],member=k if s[k]>=.5 else -1,shares=s))
        out.append(dict(crowd=int(j['crowd']),clicks=len(d),tracks=T))
    os.rmdir(box); pickle.dump(out,open(f'crowds-{r}.{a}.pkl','wb')); print(r,len(out),'crowds',round(time.time()-t0),'s')
make() if sys.argv[1]=='make' else run(sys.argv[2],int(sys.argv[3]),int(sys.argv[4]))
