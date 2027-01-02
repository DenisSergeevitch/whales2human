"""python3 pilot.py ../clock-step /path/to/FLACs > pilot.csv"""
import csv
import hashlib
from pathlib import Path
import sys
import numpy as np
import soundfile as sf

code,root = map(Path,sys.argv[1:])
sys.path.insert(0,str(code.resolve()))
from detector import extract,detect

hashes={n:h for h,n in (s.split() for s in (code/'audio.sha256').read_text().splitlines())}

def load(stem):
    p=root/f'sw140{stem}.flac'
    if hashlib.sha256(p.read_bytes()).hexdigest()!=hashes[p.name]:
        raise ValueError(p.name)
    x,fs=sf.read(p,dtype='float32')
    if x.ndim!=1 or fs!=60000:
        raise ValueError('mono 60 kHz needed')
    return x

out=csv.writer(sys.stdout,lineterminator='\n')
out.writerow('pair kind delay_ms weak_ratio target_a_ms status step_ms time_a_ms ramp_margin fits_switch'.split())
for i,j,lag in [(15,19,-1190),(16,21,18277)]:
    a,na=extract(load(f'a_Coda_{i}'))
    x=load(f'b_Coda_{j}')
    nb=len(x)//60
    cut=(max(0,-lag)+min(nb,na-lag))//2
    mid=cut+lag
    def score(signal,name,d=0,r=0,sign=0):
        assert len(signal)==len(x) and np.max(np.abs(signal))<=1.000001
        b,n=extract(signal)
        q=detect(a,b,na,n)
        t,s=q.get('time_a_ms'),q.get('step_ms')
        ok=sign and t is not None and abs(t-mid)<=5000 and abs(s-sign*d)<=12
        out.writerow([f'A{i}/B{j}',name,d,r,mid if sign else None,q['status'],s,t,
                      q.get('ramp_margin'),int(bool(ok)) if sign else None])
    score(x,'original')
    zone=slice(60*(cut-1000),60*(cut+1000))
    w=np.arange(120000,dtype=np.float32)/120000.
    for d in (40,120):
        y=np.zeros_like(x)
        y[d*60:]=x[:-d*60]
        for r in (.1,.3):
            u,v=(x+r*y)/(1+r),(r*x+y)/(1+r)
            score(u,'earlier',d,r)
            score(v,'later',d,r)
            for before,after,sign in [(u,v,1),(v,u,-1)]:
                z=before.copy()
                z[zone]=(1-w)*before[zone]+w*after[zone]
                z[zone.stop:]=after[zone.stop:]
                score(z,'to_later' if sign==1 else 'to_earlier',d,r,sign)
