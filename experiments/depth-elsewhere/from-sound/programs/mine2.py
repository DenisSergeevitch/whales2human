"""my whales with the second vertical (upfit.py); otherwise as mine.py. usage: mine2.py dst.csv 790 460 dep1,dep2"""
import sys,json,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,pandas as pd,calib,track
dst=sys.argv[1]; Hs=dict(sav=float(sys.argv[2]),wil=float(sys.argv[3])); rows=[]
real=track.pairs; T=[0.]; track.pairs=lambda t,az,el,sel,H,tm,ta,te,c,rot=0.: real(t,az,el,sel,H,tm,ta,te,c,rot+T[0])
for dep in sys.argv[4].split(','):
    H=Hs[dep[:3]]; j=json.load(open(f'upfit-{dep}.json')); S,up=np.array(j['S']),np.array(j['up'])
    for f,z in calib.load('out',dep):
        g=z['res']<25e-6; t,d=z['t'][g],z['d'][g]; u,nn=track.direc(d,S); q=np.abs(nn-1)<.15; t,u=t[q],u[q]
        if len(t)<50: continue
        for T[0] in (0.,90.,150.,210.,270.):   # 0 = real; the others are wrong directions: chance whales
            ws,(az,el,sel)=track.whales(t,u,up,H)
            for w in ws: rows.append(dict(turn=T[0],deployment=dep,file=f,share=len(w['t'])/max(1,np.ptp(w['t'])),**track.place(w,az,el,H)))
W=pd.DataFrame(rows); W['enter']=(W.n>=40)&(W.t1-W.t0>=90)&(W.depth>=150)&(W.range<=4000)&W.sure; W.to_csv(dst,index=False)
print(W.groupby(['deployment','turn']).enter.agg(['size','sum']).unstack().to_string())
