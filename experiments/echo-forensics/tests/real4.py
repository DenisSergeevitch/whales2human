"""real4.py: what helps, on the single Bahamas whale (AUTEC set 2, the whale used to build version 3, so not a test). Truth: arrival times at four microphones, bent rays"""
import numpy as np,subprocess,os,ray_check as R
from concurrent.futures import ThreadPoolExecutor
EXE=os.environ['EF'];W='water=../cache/count/water_autec.txt';Z=R.Z;t=Z['C'];idx=np.flatnonzero(t<=580)[::4];x=None;V=[];C=[]
for i in idx:v,c=R.fit(i,'bent',x);x=v/[1000,1000,100];V.append(v);C.append(c)
V=np.array(V);g=np.array(C)<5;idx,V=idx[g],V[g];print('moments',len(idx),'depth',V[:,2].min().round(),V[:,2].max().round())
def one(a):
    k,opt,ex=a;m=R.Pm[k];r=np.hypot(*(V[:,:2]-m[:2]).T);z=V[:,2];an=np.degrees(np.arctan2(m[2]-z,r));j=np.isfinite(Z['e'+k][idx]);S=[f"{t[i]:.1f} {Z['e'+k][i]*1e3:.1f} -"+(f' angle={q:.2f}:2' if 'a' in ex else '')+(f' range={d:.0f}:200' if 'r' in ex else '')+(' depth=700:250' if 'd' in ex else '') for i,q,d,o in zip(idx,an,r,j) if o]
    p=subprocess.run(['nice',EXE,'track',f'depth={m[2]+15:.0f}','far=8000','height=15',*opt],input='\n'.join(S),capture_output=True,text=True);assert not p.returncode,p.stderr
    a=np.array([[float(v) for v in l.split()] for l in p.stdout.splitlines()[2:]]);z,r=z[j],r[j];return np.mean((a[:,13]-5<=z)&(z<=a[:,14]+5)),np.mean((a[:,15]-25<=r)&(r<=a[:,16]+25)),np.median(a[:,14]-a[:,13]),np.median(a[:,16]-a[:,15]),np.median(np.abs(a[:,2]-z))
for n,o,ex in(('line, one speed 1495',['speed=1495'],''),('line, real water',[W],''),('+ usual depth 700+-250 (books)',[W],'d'),('+ click angle +-2 deg',[W],'a'),('+ distance +-200 m',[W],'r'),('one speed + distance',['speed=1495'],'r'),('+ angle and distance',[W],'ar')):
    with ThreadPoolExecutor(4) as e:q=np.array(list(e.map(one,[(k,o,ex) for k in 'GHIJ'])))
    print(f'{n}: depth inside {q[:,0].mean():.2f} distance inside {q[:,1].mean():.2f} | width depth {q[:,2].mean():.0f} distance {q[:,3].mean():.0f} | middle depth off by {q[:,4].mean():.0f} m',flush=True)
