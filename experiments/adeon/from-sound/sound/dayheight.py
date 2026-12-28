"""critic's point 5: could all heights of one day be off together? The echo tells: a common error of the height moves the height at which the echo comes, against the one its delay asks for (misfit). No score.
Sensitivity from the real tracks: 0.5 and 1 degree added to every height of click and echo. Then: how much do the days' mean misfits differ, beyond chance?"""
import json,glob,sys; import numpy as np,finder,geom,pipeline as P,final
def expect(tau,e1,H=868.): return finder.fix(tau,np.radians(e1),H)[3]
D=final.load('trk/base'); info=[(d['day'],p['misfit'],len(t),f) for d in D for p,t,f in zip(d['info'],d['tracks'],d['far'])]; day=np.array([i[0] for i in info]); m=np.array([i[1] for i in info]); n=np.array([i[2] for i in info],float); f=np.array([i[3] for i in info]); g=f<=3500
# sensitivity: whales at 1.5, 2.5, 3.5 km and 200, 370, 600 m deep
print('range depth | misfit and depth change when all heights are 1 degree too high (straight paths)')
for r in (1500.,2500.,3500.):
    for z in (200.,370.,600.):
        t=(np.hypot(r,868+z)-np.hypot(r,868-z))/1500; e1=np.degrees(np.arctan2(868-z,r)); e2=np.degrees(np.arctan2(868+z,r)); h=e1+1; R,zz,rr,p=finder.fix(np.array([t]),np.radians(np.array([h])),868.); print(f'{r:.0f} {z:.0f} | {e2+1-p[0]:+.2f} deg, {zz[0]-z:+.0f} m, range {rr[0]/r-1:+.0%}')
for name,k in (('all',np.ones(len(m),bool)),('within 3,500 m',g)):
    u,q=np.unique(day[k],return_inverse=True); c=np.bincount(q); a=np.bincount(q,m[k])/c; w=c>=5; s2=np.array([m[k][q==i].var(ddof=1)/c[i] if c[i]>1 else np.nan for i in range(len(u))]); print(name,len(u),'dates,',w.sum(),'with 5 whales or more; spread of their mean misfit',np.std(a[w]).round(2),'deg, expected by chance',np.sqrt(np.mean(s2[w])).round(2),'| one whale',np.std(m[k]).round(2)); print('   ',[(x[3:],round(y,2),z) for x,y,z,v in zip(u,a,c,w) if v])
