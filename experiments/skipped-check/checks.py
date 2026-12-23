"""Additional checks after the six candidates were located."""
import runpy
from pathlib import Path
import numpy as np
from scipy import signal,ndimage
from collections import Counter
import csv
ns=runpy.run_path(str(Path(__file__).with_name('blind.py')))
pk,raw,ticks,p,F,save,details,ctrl,centers,focal=[ns[k] for k in ['pk','raw','ticks','p','F','save','details','ctrl','centers','focal']]
def suppress(z):
    return [u for u in z if not any(w['db']>u['db'] and abs(w['sample']-u['sample'])<900 for w in z)]
passed=[u for u in details if u['pass3']]
kept=suppress(passed)
print('proposed after tail screen',len(kept))
grids=[]
for radius in (18,30,45,60):
    for delay in (3,5,10,15):
        for m in (1,2):
            def qualifies(r):
                if radius==30:a,b=r['row11'],r['row10']
                else:a,b=r['r11_'+str(radius)],r['r10_'+str(radius)]
                return a>=.75 and a-b>=.15 and abs(r['delta_ms'])>delay and (radius==30 and r['matches']>=m or radius!=30 and m==1)
            if radius!=30 and m>1: continue
            z=[u for u in details if qualifies(u)]
            grids.append(dict(width_ms=radius/30,veto_ms=delay,min_refs=m,selected=len(z),collapsed=len(suppress(z)),
                              times=' '.join(str(u['s']) for u in suppress(z))))
save('grid',grids)
causal=signal.sosfilt(signal.butter(4,(3000,20000),btype='bandpass',fs=F,output='sos'),raw)
causal_power=ndimage.uniform_filter1d(causal*causal,15)
raw_energy=np.diff(raw,prepend=raw[0])**2
def metric(v,u):
    sn=v[u-30:u+31]
    bg=v[u-300:u-120]
    peak=u+np.argmax(sn)-30
    return peak,round(10*np.log10(max(sn)/max(1e-18,max(bg))),2)
check=[]
for r in passed:
    u=r['sample']
    a,d=metric(raw_energy,u)
    b,e=metric(causal_power,u)
    lag=[(u-q)/60 for q in pk if u-900<q<u and p[q]>p[u]]
    tail=p[u+180:u+231]
    check.append(dict(sample=u,t=r['s'],selected=int(r in kept),stronger_predecessor_ms=round(min(lag),2) if lag else '',
                 diff_peak=a,diff_db=d,causal_peak=b,causal_db=e,
                 secondary_ms=round((180+np.argmax(tail))/60,3),secondary_rel_db=round(10*np.log10(max(tail)/p[u]),2)))
save('power',check)
marks=ns['marks']
ref=[]
for j in range(3,19):
    for i,q in enumerate(centers[j]):
        t=ns['info'](q)
        ref.append(dict(row=j,click=i+1,focal=focal[j],time=round(q/F,7),n11=t['matches'],score11=t['row11'],score10=t['row10'],
                   discriminated=int(t['row11']>=.75 and t['diff']>=.15)))
save('references',ref)
neighbor=[]
for j in ticks:
    start=ticks[j][0]-30000
    stop=ticks[j][-1]+30000
    a=[u for u in passed+ctrl if start<=u['sample']<=stop]
    z=suppress(a)
    neighbor.append(dict(row=j,focal=focal[j],start=round(start/F,7),stop=round(stop/F,7),
                         original=len(a),after=len(z),times=' '.join(str(u['s']) for u in z)))
save('neighbors',neighbor)
print('after tail counts',Counter(r['after'] for r in neighbor))
