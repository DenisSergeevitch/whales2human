"""all my whales of the sample. usage: mine.py out whales.csv [Hsav Hwil]"""
import sys,json,glob,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,pandas as pd,calib,track
out,dst=sys.argv[1:3]; Hs=dict(sav=float(sys.argv[3]),wil=float(sys.argv[4])) if len(sys.argv)>4 else dict(sav=790.,wil=460.)
smp=pd.read_csv('sample.csv'); rows=[];R=[]; only=sys.argv[5].split(',') if len(sys.argv)>5 else sorted(set(smp.deployment))
for dep in only:
    H=Hs[dep[:3]]; L=calib.load(out,dep); S,sh,n=calib.shape(L); sets=[(z['t'][z['res']<25e-6],z['d'][z['res']<25e-6]) for _,z in L]; up,k,h=calib.vertical(sets,S,H)
    print(dep,len(L),'recordings, clicks',n,'on ellipsoid %.3f'%sh,'spacing cm',np.round(150000/np.sqrt(np.diag(S)),1),'vertical',None if up is None else np.round(up,3),'tracks',k,'tilt %.1f'%(h[-1][2] if h else np.nan),'spread %.1f'%(h[-1][1] if h else np.nan),flush=True)
    json.dump(dict(S=S.tolist(),up=None if up is None else up.tolist(),share=float(sh),n=n,tracks=k,hist=h),open(f'{out}/{dep}-calib.json','w'))
    if up is None: continue
    for f,z in L:
        g=z['res']<25e-6; t,d=z['t'][g],z['d'][g]; u,nn=track.direc(d,S); q=np.abs(nn-1)<.15; t,u=t[q],u[q]; R.append(dict(deployment=dep,file=f,seconds=float(z['dur']),clicks=len(t),all=len(z['t'])))
        if len(t)<50: continue
        ws,(az,el,sel)=track.whales(t,u,up,H)
        for w in ws: rows.append(dict(deployment=dep,file=f,**track.place(w,az,el,H)))
W=pd.DataFrame(rows); W['enter']=(W.n>=40)&(W.t1-W.t0>=90)&(W.depth>=150)&(W.range<=4000)&W.sure
W.to_csv(dst,index=False); pd.DataFrame(R).to_csv(dst.replace('.csv','-rec.csv'),index=False)
