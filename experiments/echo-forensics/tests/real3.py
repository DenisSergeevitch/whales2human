"""real3.py: R3, real codas with a depth meter. S07 clips: does the call have an echo, and is the depth right?"""
import pandas as pd,numpy as np,subprocess,os,collections,soundfile as sf
from concurrent.futures import ThreadPoolExecutor
EXE=os.environ.get('EF','target/release/echo-forensics');D='../one-detector-high/raw/ext/'
def call(jobs,**o):   # jobs: file -> list of (id, times); returns id -> (p, delay, over, limit)
    a=[f'{k}={v}' for k,v in o.items()]
    def f(q):
        p,r=q;z=subprocess.run(['nice',EXE,'call',p]+a,input='\n'.join(i+' '+' '.join(f'{x:.5f}' for x in t) for i,t in r),capture_output=True,text=True)
        if z.returncode:return [(i,'err',z.stderr[:80]) for i,_ in r]
        return [l.split() for l in z.stdout.splitlines()]
    with ThreadPoolExecutor(5) as e:R=[x for y in e.map(f,jobs.items()) for x in y]
    bad=[x for x in R if x[1]=='err']
    if bad:print('failed',len(bad),bad[:2])
    return {x[0]:tuple(float(v) if v!='-' else np.nan for v in x[1:5]) for x in R if x[1]!='err'}
if __name__=='__main__':
    d=pd.read_csv('../coda-language/dive-labels/all_calls.csv');d=d[(d.source=='tag tables')&d.also_in.fillna('').str.contains('@')&d.depth_m.notna()];J=collections.defaultdict(list);K=[]
    for r in d.itertuples():
        for q in r.also_in.replace(';',' ').split():
            f,_,t=q.partition('@')
            if os.path.exists(D+f) and t:J[D+f].append((r.id,float(t)+np.r_[0,np.cumsum([float(x) for x in str(r.gaps_ms).split()])]/1e3));K.append(r.id);break
    d=d[d.id.isin(K)].set_index('id');n=sf.info(next(iter(J)));print('calls with sound',len(d),'clips',len(J),'rate',n.samplerate,'length s',round(n.duration,1),'depths',np.percentile(d.depth_m,[0,25,50,75,100]).round())
    o=dict(upto=1600,**{'from':10});R=call(J,**o);d[['p','delay','over','limit']]=pd.DataFrame(R).T.reindex(d.index).astype(float).values
    for s in(-3,-1.5,1.5,3):c=call(J,shift=s,**o);v=np.array([x[0] for x in c.values()]);d[f'c{s}']=pd.Series({k:x[0] for k,x in c.items()});print('control',s,'tested',np.isfinite(v).sum(),'p<.01',np.nanmean(v[np.isfinite(v)]<.01).round(3))
    t=subprocess.run([EXE,'tag','water=../cache/count/water_dominica.txt'],input='\n'.join(f'{x}' for x in d.delay.fillna(0)),capture_output=True,text=True).stdout;d['tag_m']=[float(l.split()[1]) for l in t.splitlines()];d.to_pickle('../cache/count/real3.pkl')
    q=d[(d.p<.01)&(d.depth_m>=10)];g=(np.abs(q.tag_m-q.depth_m)<=np.maximum(.1*q.depth_m,5));print('calls of 10 m or more',(d.depth_m>=10).sum(),'echo called',len(q),'right',g.mean().round(3),'| ratio echo/meter median',np.median(q.tag_m/q.depth_m).round(3))
    for a,b in((10,50),(50,100),(100,200),(200,400),(400,1200)):
        k=(q.depth_m>=a)&(q.depth_m<b);print(a,b,'of',((d.depth_m>=a)&(d.depth_m<b)).sum(),'called',k.sum(),'right',g[k].mean().round(2) if k.any() else '-')
    print(q.sort_values('p')[['whale','depth_m','tag_m','delay','p','over','limit','clicks']].head(25).round(3).to_string())
