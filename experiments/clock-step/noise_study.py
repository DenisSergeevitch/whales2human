"""Run transient checks using in-memory signals only."""
import sys
from pathlib import Path
from collections import Counter
import numpy as np
from noise_mix import clips,paths,switch,edit
from study import write
from noise_core import scan


def dev(i,b,lo,hi):
    n=np.random.default_rng(5577+i).standard_normal(len(b),dtype=np.float32)
    n*=.3*np.sqrt(np.mean(b*b))
    for delay in (55,155):
        for ratio in (.15,.4):
            x,y=paths(b,delay,ratio)
            for pct,sec in ((35,1),(65,4)):
                cut=lo+(hi-lo)*pct//100
                for sign in (1,-1):
                    mix=switch(x,y,cut,sec) if sign==1 else switch(y,x,cut,sec)
                    yield 'dev',sign*delay,ratio,cut,.3,mix+n


def run(root, generator, method=scan):
    for i,pair,lag,a,b in clips(root):
        lo,hi=max(0,-lag),min(len(b)//60,len(a)//60-lag)
        for kind,ref,ratio,cut,level,z in generator(i,b,lo,hi):
            r=method(z)
            hit=bool(r['state']=='switch' and ref and abs(r['effect_ms']-ref)<=1)
            yield dict(pair=pair,kind=kind,true_effect_ms=ref,ratio=ratio,cut_b_ms=cut,level=level,
                       hit=int(hit),**r)


def report(rows):
    for kind in sorted(set(r['kind'] for r in rows)):
        for pair in ('A15/B19','A16/B21'):
            subset=[r for r in rows if r['pair']==pair and r['kind']==kind]
            print(kind,pair,len(subset),dict(Counter(r['state'] for r in subset)),
                  'signed hits',sum(r['hit'] for r in subset))


if __name__=='__main__':
    rows=list(run(Path(sys.argv[1]),dev))
    write(rows,Path(sys.argv[2]))
    report(rows)
