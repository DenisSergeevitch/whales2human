import sys,os,csv,re,json,datetime as T,collections,random,warnings; warnings.filterwarnings('ignore')
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,os.environ['POSEIDON_BACKEND'])
import numpy as np
from flacbit import *
HERE=os.path.dirname(os.path.abspath(__file__))
D=T.datetime; H=T.timedelta(hours=1)
def files():
    F=collections.defaultdict(list)
    for s,n,z in csv.reader(open(os.path.join(HERE,'audio.csv'))):
        b=n.split('/')[-1]; m=re.search(r'_(\d{8})T(\d{6})',b)
        t=D.strptime(m[1]+m[2],'%Y%m%d%H%M%S') if m else D.strptime(re.search(r'_(\d{12})\.',b)[1],'%y%m%d%H%M%S'); F[s].append((t,int(z),n))
    for s in F: F[s].sort()
    return F
def day(a):
    st,d,K,sec,FL=a; import torch; torch.set_num_threads(1)
    from whale_calls import analyze_calls
    d=D.fromisoformat(d); R=[]; I={}; nb=0   # a piece is filed under the UTC day of its first sample, which can differ from the day asked for
    for k in range(K):
        want=d+T.timedelta(days=1)*(k+.5)/K; c=[f for f in FL if f[0]<=want]
        if not c: continue
        t,z,n=c[-1]
        try:
            if n not in I: I[n]=info(n)
            f=I[n]; dur=f[4]/f[2]; o=(want-t).total_seconds()
            if o>dur-sec-2: continue
            by=int(sec*z/dur*1.12)+20000; p=piece(n,int(z*o/dur),by,f); nb+=by
            if p is None: continue
            x,sr,s=p
            if len(x)<sr*8: continue
            r=analyze_calls(x,sr,'mbari_'); e=r.get('humpback_extension',{}); at=t+T.timedelta(seconds=s)
            q=dict(st=st,asked=str(d.date()),day=str(at.date()),at=at.isoformat(),sec=round(len(x)/sr,1),song=r['scores'].get('humpback'),cand=any(c['species']=='humpback' for c in r['candidates']),ext=e.get('score'),elig=e.get('eligible'),rev=e.get('review'),guard=e.get('guard_score'),off=e.get('offset_s'),rms=float(x.std()))
            if q['cand'] or q['elig'] or (q['ext'] or 0)>=.9:
                from scipy.signal import resample_poly
                y=resample_poly(x,1,sr//4000); g=f"{st}_{at:%Y%m%dT%H%M%S}.npy"; np.save('out/keep/'+g,(y/max(abs(y).max(),1e-9)*32000).astype(np.int16)); q['clip']=g
            R.append(q)
        except Exception as ex: R.append(dict(st=st,asked=str(d.date()),day=str(d.date()),err=repr(ex)[:200]))
    return R,nb
if __name__=='__main__':
    os.makedirs('out/keep',exist_ok=True); import fcntl; lock=open('out/lock','w'); fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)   # one copy only
    from multiprocessing import Pool
    lst,out,K,W=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); F=files(); done=set()
    if os.path.exists(out): done={(json.loads(l)['st'],json.loads(l)['asked']) for l in open(out)}
    J=[(r['station'],r['day'][:10],K,30,[f for f in F[r['station']] if abs((f[0]-D.fromisoformat(r['day'][:10])).total_seconds())<2*86400]) for r in csv.DictReader(open(lst)) if (r['station'],r['day'][:10]) not in done]
    nb=0; t0=time.time()
    with Pool(W) as P,open(out,'a') as o:
        for R,b in P.imap_unordered(day,J):
            nb+=b; [o.write(json.dumps(q)+'\n') for q in R]; o.flush()
    print('days',len(J),'GB',nb/1e9,'min',(time.time()-t0)/60)
