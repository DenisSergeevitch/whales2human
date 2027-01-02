from pathlib import Path
import sys
import hashlib
from collections import Counter
import numpy as np
from noisy import read_audio, check_pair
from noise_mix import clips, switch
from noise_study import dev,run,report
from study import BASE,write
from noise_core import crosscheck


def varied(i,b,lo,hi):
    n=np.random.default_rng(1062+i).standard_normal(len(b),dtype=np.float32)
    n*=np.sqrt(np.mean(b*b))
    cut=(lo+hi)//2
    t=np.arange(len(b))
    fixed=np.pad(b[:-6030],(6030,0))
    drift=np.interp(t-np.linspace(6030,6150,len(b)),t,b,left=0).astype(np.float32)
    filt=np.convolve(fixed,np.array([.25,.5,.25],dtype=np.float32),mode='same')
    for kind,y in [('fixed',fixed),('drift',drift),('filtered',filt)]:
        delay=100.5+(2*cut*60/(len(b)-1) if kind=='drift' else 0)
        for ratio in (.1,.25):
            u,v=(b+ratio*y)/(1+ratio),(y+ratio*b)/(1+ratio)
            for sign in (-1,1):
                mix=switch(u,v,cut,3) if sign==1 else switch(v,u,cut,3)
                for level in (.3,.6):
                    yield kind,sign*delay,ratio,cut,level,mix+level*n


def original(root, method=crosscheck):
    for line in (BASE/'audio.sha256').read_text().splitlines():
        h,name=line.split()
        path=root/name
        if hashlib.sha256(path.read_bytes()).hexdigest()!=h:
            raise ValueError(name)
        yield dict(file=name,**method(read_audio(path)))


def paired(root):
    for i,pair,lag,a,b in clips(root):
        lo,hi=max(0,-lag),min(len(b)//60,len(a)//60-lag)
        for _,ref,ratio,cut,level,z in dev(i,b,lo,hi):
            r=check_pair(a,z)
            yield dict(pair=pair,ref=ref,ratio=ratio,cut=cut,status=r['status'],
                       original=r.get('baseline_status'),step_ms=r['step_ms'],
                       a=r['transient_a']['state'],b=r['transient_b']['state'],
                       effect_ms=r['transient_b'].get('effect_ms'))


if __name__=='__main__':
    root,dest=map(Path,sys.argv[1:])
    rows=list(run(root,varied,crosscheck))
    write(rows,dest/'stress.csv')
    report(rows)
    for name,fn in [('original',original),('paired',paired)]:
        rows=list(fn(root))
        write(rows,dest/(name+'.csv'))
        print(name,len(rows),dict(Counter(r.get('state',r.get('status')) for r in rows)))
