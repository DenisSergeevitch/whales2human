"""draft's tracker, but the echo is sought OFF seconds too late in the right direction: every track found so is false. usage ghost.py out.csv dep..."""
import sys,json,numpy as np,pandas as pd; B='../'; sys.path.insert(0,B+'ready/depth-from-sound/evidence/programs'); sys.dont_write_bytecode=True
import track,calib
from numba import njit
OFF=[0.]
@njit(cache=False)
def pr(t,az,el,sel,H,taumax,tolaz,tolel,c,rot,off):
    I=[];J=[];n=len(t); j0=0
    for i in range(n):
        while j0<n and t[j0]<t[i]+off: j0+=1
        if not sel[i] or el[i]<-3: continue
        s1=np.sin(np.radians(el[i])); j=max(j0,i+1)
        while j<n and t[j]-t[i]-off<=taumax:
            tau=t[j]-t[i]-off
            if tau>=.008 and el[j]>el[i]:
                den=2*c*tau+4*H*s1
                if den>0:
                    R=(4*H*H-(c*tau)**2)/den; z=H-R*s1
                    if R>0 and z>0:
                        e2=np.degrees(np.arcsin(min(1.,(H+z)/(R+c*tau)))); da=abs((az[j]-az[i]-rot+180)%360-180)*np.cos(np.radians(el[j]))
                        if abs(e2-el[j])<tolel and da<tolaz: I.append(i); J.append(j)
            j+=1
    return I,J
track.pairs=lambda t,az,el,sel,H,tm,ta,te,c,rot=0.: pr(t,az,el,sel,H,tm,ta,te,c,rot,OFF[0])
smp=pd.read_csv(B+'ready/depth-from-sound/evidence/sample.csv'); o=[]
for dep in sys.argv[2:]:
    H=790. if dep[:3]=='sav' else 460.; j=json.load(open(B+f'work/depth/upfit-{dep}.json')); S,up=np.array(j['S']),np.array(j['up'])
    for f in smp[(smp.deployment==dep)&(smp.group=='pairs')].file:
        z=np.load(B+f'work/depth/out/{dep}-{f}.npz'); g=z['res']<25e-6; t,d=z['t'][g],z['d'][g]; u,nn=track.direc(d,S); q=np.abs(nn-1)<.15; t,u=t[q],u[q]
        if len(t)<50: continue
        for OFF[0] in (0.,4.3,6.9):
            ws,(az,el,sel)=track.whales(t,u,up,H)
            for w in ws:
                w['tau']=w['tau']-OFF[0]; p=track.place(w,az,el,H); o.append(dict(off=OFF[0],deployment=dep,file=f,enter=bool(p['n']>=40 and p['t1']-p['t0']>=90 and p['depth']>=150 and p['range']<=4000 and p['sure']),n=p['n'],depth=p['depth'],range=p['range'],bearing=p['bearing']))
o=pd.DataFrame(o); o.to_csv(sys.argv[1],index=False); print(o.groupby(['deployment','off']).enter.agg(['size','sum']).to_string())
