"""PLAN3 part two: the detector of mine.py on Gulf files with candidates and on controls. python gulf_find.py WORKERS"""
import sys,os,json,re,glob,time;from pathlib import Path;from multiprocessing import Pool
H=Path(__file__).resolve().parent;R=H.parent.parent;sys.path[:0]=[str(R/'waveform-fastscan'),str(R/'coda-language'),str(R/'one-detector-high/src')]
import soundfile as sf,numpy as np
OUT=H/'gulf_found.jsonl'
def files():
    L=lambda p:json.load(open(p));held={d.replace('-','') for d in L(R/'gulf-scan/held_out_dates.json')['held_out']};seal=(R/'supervise/FINAL_GULF_DO_NOT_USE.txt').read_text().split();res=set(re.findall(r'20\d{6}',' '.join(p.read_text().replace('-','') for p in R.glob('c*/**/reserve_days.json'))));assert res,'no reserve list'
    P=[]
    for f in glob.glob(str(R/'gulf-scan/finds/done*.jsonl')):
        for l in open(f):
            j=json.loads(l);a,b=re.search(r'(20\d{6})_(\d{6})Z',j['name']).groups();s=f"{j['deployment']}_{a}T{b}"
            if a in held or a in res or any(z in s for z in seal) or('_s9' in s and a>='20200402') or not any(q['coda']>=.9 for q in j.get('finds',[])):continue
            p=R/f'cache/gulf_scan/whole/{s}.flac'
            if p.exists():P.append(('gulf',str(p),0,0))
    P=sorted(set(P));P+=[('dolphins',p,0,0) for p in sorted(glob.glob(str(R/'cache/three/dclde11/development/*/*.wav')))]+[('reef',p,3600,600) for p in sorted(glob.glob(str(R/'cache/three/reef/*'))) if re.search(r'\.(flac|wav)$',p)];return P
def init():
    global C,K,CS,M;import joblib,coda_rhythm as C,coda_clicks as K,codaseg_v1 as CS;M=joblib.load(R/'waveform-fastscan/coda_clicks_model.joblib')
    for m in('own','pair'):
        if hasattr(M[m],'n_jobs'):M[m].n_jobs=1
def separate(x48,tr,found,model):
    """K.separate, but pairs are compared only among the 128 clicks K.split uses. All pairs took over 14 GB on pieces full of clicks."""
    out=[]
    for u in K.candidates(x48,tr,[c for c,_ in found]):
        if u is None:out.append([]);continue
        X=K.table(u);own=model['own'].predict_proba(X[:,model['own_columns']])[:,1];use=np.flatnonzero(own>=.2)
        if len(use)>128:use=np.sort(use[np.argsort(own[use])[::-1][:128]])
        if len(use)<3:out.append([]);continue
        t=u['t'];i,j=np.triu_indices(len(t),1);dt=t[j]-t[i];near=dt<2.;i,j,dt=i[near],j[near],dt[near];m=np.isin(i,use)&np.isin(j,use)
        same=np.log1p((np.abs(dt[:,None]-dt[None])<.002).sum(1)) if len(dt)<3000 else np.zeros(len(dt))   # counted over all pairs, as in K.pairs
        a,b,Z=K.pairs({k:v[use] for k,v in u.items()},X[use]);Z[:,11]=same[m];assert (use[a]==i[m]).all() and (use[b]==j[m]).all()
        c=np.clip(model['pair'].predict_proba(Z)[:,1],1e-4,1-1e-4) if len(Z) else np.zeros(0)
        out.append(K.split(u,own,use[a],use[b],np.log(c/(1-c)),model['gaps']))
    return out
def one(a):
    kind,p,t0,sec=a;o=[]
    try:
        i=sf.info(p);end=min(i.duration,t0+sec) if sec else i.duration;u=t0;end0=end
        while u<end:
            x,sr=sf.read(p,start=int(u*i.samplerate),frames=int(63*i.samplerate),dtype='float32',always_2d=True);x=x[:,0]
            if len(x)<sr:break
            tr=C.tracks(x,sr,1);fo=C.find_codas(tr,True);Q=separate(CS.resample_to_48k(x,sr),tr,fo,M) if fo else []
            for (c,b),q in zip(fo,Q):
                for t in q or[C.loud_clicks(c,b)]:
                    if t[0]<60 and len(t)>=3:o.append([round(float(u+v),4) for v in t])
            u+=60
        return dict(kind=kind,path=p,s=max(0,end0-t0),calls=o)
    except Exception as e:return dict(kind=kind,path=p,error=repr(e)[:200])
if __name__=='__main__':
    have={json.loads(l)['path'] for l in open(OUT)} if OUT.exists() else set();P=files();n={k:sum(a[0]==k for a in P) for k in('gulf','dolphins','reef')};print(n,flush=True);P=[a for a in P if a[1] not in have];np.random.default_rng(0).shuffle(P);P=[(a[0],a[1],float(a[2]),float(a[3])) for a in P];t=time.time()
    with Pool(int(sys.argv[1]),init,maxtasksperchild=4) as q,open(OUT,'a') as f:
        for i,z in enumerate(q.imap_unordered(one,P),1):
            f.write(json.dumps(z)+'\n');f.flush()
            if i%50==0:print(i,'of',len(P),round(time.time()-t),'s',flush=True)
