import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
# Inject a known dip by DELETING calls (= missed detections) into track-shifted data: (a) does the estimator return the true slope,
# (b) how much would missed detections lengthen B's gaps, against the gaps in the real data
from est import *
def gapstat(C,boot=0):
    T=C['t'];TR=C['tr'];key=TR*1e10+(T-T.min())
    def gap(u):
        i=np.searchsorted(key,C['B']*1e10+u-T.min());i=np.clip(i,1,len(T)-1);ok=(TR[i]==C['B'])&(TR[i-1]==C['B']);return np.where(ok,T[i]-T[i-1],np.nan)
    u=C['tA']+26+C['D']*.52
    g=gap(u);L=(g>550).astype(float);c=np.mean([(gap(u+s)>550) for s in(-250,-200,-150,150,200,250)],0)
    d=100*(L-c);e=d.mean()
    if not boot:return e
    ud,di=np.unique(C['day'],return_inverse=True);S=np.bincount(di,d);n=np.bincount(di);r=np.random.default_rng(0)
    b=[(lambda k:S[k].sum()/n[k].sum())(r.integers(0,len(ud),len(ud))) for _ in range(1000)];return e,np.percentile(b,[2.5,97.5])
def one(a):
    seed,s=a;t,x,y,tr=load();r=np.random.default_rng(seed);t=shift(t,tr,r)
    C=cases(t,x,y,tr);p=.42*np.exp(-.5*((C['lag']-(25-(s-.52)*28+s*C['D'][C['c']]))/9)**2)
    kill=np.zeros(len(t),bool);kill[C['j'][r.random(len(p))<p]]=True
    k=~kill;t2,x2,y2,tr2=C['t'][k],C['x'][k],C['y'][k],C['tr'][k];_,tr2=np.unique(tr2,return_inverse=True)
    C=cases(t2,x2,y2,tr2);e=run(C)[0];return np.r_[e[:2],e[16+7:16+9],np.mean(e[16:23]),gapstat(C),kill.mean()]
if __name__=='__main__':
    t,x,y,tr=load();print('REAL excess of gaps >550 s at dip, points:',gapstat(cases(t,x,y,tr),1))
    with Pool(8) as p:
        for s in(0.,.51,.667):
            R=np.array(p.map(one,[(i,s) for i in range(24)]));print('injected slope',s,'-> tmpl slope, cent slope, pair tmpl, pair cent, depth, gap excess, killed\n mean',np.round(R.mean(0),3),'\n sd  ',np.round(R.std(0),3))
