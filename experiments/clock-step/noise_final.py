"""Run all channel tests and hold the input method blind to the case generator."""
from pathlib import Path
import sys
import numpy as np
from noise_study import dev,run,report
from noise_confirm import fresh
from noise_stress import original,varied
from noise_track import moving
from study import write
from noise_mix import switch


def more(i,b,lo,hi):
    n=np.random.default_rng(2737+i).standard_normal(len(b),dtype=np.float32)
    n*=.35*np.sqrt(np.mean(b*b))
    cut=lo+(hi-lo)*45//100
    t=np.arange(len(b))
    for slope in (1.4,-3):
        y=np.interp(t-60*np.linspace(92,92+slope,len(b)),t,b,left=0).astype(np.float32)
        d=92+slope*cut*60/(len(b)-1)
        for ratio in (.18,.32):
            u,v=(b+ratio*y)/(1+ratio),(y+ratio*b)/(1+ratio)
            for sign in (-1,1):
                x,z=(u,v) if sign==1 else (v,u)
                yield 'moving_swap',sign*d,ratio,cut,.35,switch(x,z,cut,2)+n,sign*d
                yield 'moving_control',0,ratio,cut,.35,x+n,sign*d


def final(root):
    from noise_mix import clips
    for i,pair,lag,a,b in clips(root):
        lo,hi=max(0,-lag),min(len(b)//60,len(a)//60-lag)
        for generate in (dev,fresh,varied,more):
            for item in generate(i,b,lo,hi):
                kind,ref,ratio,cut,level,z=item[:6]
                result=moving(z)
                hit=bool(ref and result['state']=='switch' and abs(result['effect_ms']-ref)<=1)
                inside=bool(hit and result['last_pre_s']<=cut/1000<=result['first_post_end_s'])
                yield dict(pair=pair,kind=kind,true_effect_ms=ref,design_ms=item[-1] if len(item)==7 else ref,
                           ratio=ratio,cut_b_ms=cut,level=level,hit=int(hit),inside=int(inside),**result)


if __name__=='__main__':
    root,dest=map(Path,sys.argv[1:])
    rows=list(final(root))
    write(rows,dest/'final.csv')
    report(rows)
    rows=list(original(root,moving))
    write(rows,dest/'all_original.csv')
    print('Unedited files',len(rows),'flags',sum(r['state']=='switch' for r in rows))
