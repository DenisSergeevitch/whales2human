"""Fresh variants plus the original grid, without passing metadata to the search."""
import sys
from pathlib import Path
import numpy as np
from noise_mix import clips,switch,edit
from study import write
from noise_core import crosscheck
from noise_study import dev,report


def fresh(i,b,lo,hi):
    white=np.random.default_rng(5644+i).standard_normal(len(b)+12000,dtype=np.float32)
    smooth=np.convolve(white,np.ones(7,dtype=np.float32)/7,mode='same')
    smooth/=np.sqrt(np.mean(smooth*smooth))
    rms=np.sqrt(np.mean(b*b))
    for delay,pct in ((73.5,40),(134.25,60)):
        cut=lo+(hi-lo)*pct//100
        k=round(delay*60)
        y=np.zeros_like(b)
        y[k:]=b[:-k]
        for ratio in (.2,.35):
            u,v=(b+ratio*y)/(1+ratio),(y+ratio*b)/(1+ratio)
            for sign in (1,-1):
                early,late=(u,v) if sign==1 else (v,u)
                for kind,ref,x in [('swap',sign*delay,switch(early,late,cut,2)),
                                   ('steady',0,early),('splice',0,edit(early,cut,sign*200))]:
                    for level in (.2,.4):
                        for label,n in [('white',white),('smooth',smooth)]:
                            yield label+'_'+kind,ref,ratio,cut,level,x+n[:len(x)]*(level*rms),sign*delay


def evaluate(root):
    for i,pair,lag,a,b in clips(root):
        lo,hi=max(0,-lag),min(len(b)//60,len(a)//60-lag)
        for generate in (dev,fresh):
            for item in generate(i,b,lo,hi):
                kind,ref,ratio,cut,level,z=item[:6]
                result=crosscheck(z)
                hit=bool(ref and result['state']=='switch' and abs(result['effect_ms']-ref)<=1)
                inside=bool(hit and result['last_pre_s']<=cut/1000<=result['first_post_end_s'])
                yield dict(pair=pair,kind=kind,true_effect_ms=ref,design_ms=item[-1] if len(item)==7 else ref,
                           ratio=ratio,cut_b_ms=cut,level=level,hit=int(hit),inside=int(inside),
                           first_hit=int(hit and result['method']=='first'),**result)


if __name__=='__main__':
    rows=list(evaluate(Path(sys.argv[1])))
    write(rows,Path(sys.argv[2]))
    report(rows)
