"""Do my calls have their overtones where a B call must have them? 120 calls a year (score 12 and more, seed 1581). The sound from 3 to 8 s after the start is turned by k/3 of the
call's own fitted curve; if there is an overtone, its strength stands at offset 0. No vote on the slope (plan v2)."""
import sys;sys.path.insert(0,'work');import numpy as np,pandas as pd
from line_fit import ols,s
C=pd.read_csv('data/my_calls.csv');C=C[C.score>=12].copy();C['year']=C.date.str[:4].astype(int);C=C.groupby('year',group_keys=False)[C.columns.tolist()].apply(lambda q:q.sample(min(120,len(q)),random_state=1581))
K=(1,2,3,4,5,6);N=8192;fq=np.fft.fftfreq(N,1/250);q=np.abs(fq)<=3;of=fq[q];o=np.argsort(of);P={(k,y):[] for k in K for y in C.year.unique()}
for (d,h),g in C.groupby(['date','hour']):
    z=np.load(f'data/sample/{d}_{h:02d}.npz');x=z['x'].astype(float);t0=int(z['t0'])
    for r in g.itertuples():
        i=int((r.day_s-t0+3)*250);y=x[i:i+1250]
        if len(y)<1250:continue
        u=(np.arange(1250)-625)/250;w=np.hanning(1250)
        for k in K:
            p=np.abs(np.fft.fft(y*w*np.exp(-2j*np.pi*k/3*(r.mid_hz*u+.5*r.mid_rate*u*u)),N)[q][o])**2;f=np.abs(of[o]);P[(k,r.year)].append(p/np.median(p[f>1]))
of=of[o]
for k in K:
    A=np.concatenate([np.array(v) for (a,y),v in P.items() if a==k]);m=np.log10(A).mean(0)*10;c=np.abs(of)<=.15*max(1,k/3);share=(A[:,c].max(1)>4).mean();ctl=(A[:,np.abs(of-2)<=.15*max(1,k/3)].max(1)>4).mean();j=m.argmax();print(f'overtone {k}, near {k*14.3:.0f} Hz: calls {len(A)}, mean strength at the right place {m[np.abs(of).argmin()]:+.1f} dB, elsewhere {m[np.abs(of)>1].mean():+.1f} dB, peak at offset {of[j]:+.2f} Hz; strong at the right place in {share:.0%} of calls, 2 Hz beside it in {ctl:.0%}')
R={}
for y in sorted(C.year.unique()):
    A=np.array(P[(2,y)]);m=np.log10(A).mean(0);w=np.clip(m-m[np.abs(of)>1].max(),0,None);R[y]=round(float((of*w).sum()/w.sum()),3) if w.sum()>0 else None
print('offset of the second (near 29 Hz) by year',R)
