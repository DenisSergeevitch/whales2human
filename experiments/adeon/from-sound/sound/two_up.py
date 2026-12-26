"""after the first score: the upright of AMAR384 in the weeks of 28 October to 16 November 2019 without its own echoes, carried over from AMAR705 by the whales that both landers heard.
A whale placed by AMAR705 must be seen by AMAR384 in the direction that its place asks for: three angles of the array and the two steps between the landers are fitted. usage: two_up.py [two|twg] (0|1)   0: AMAR705 with the upright of these weeks, 1: with that of the scored season"""
import sys,json,glob,pickle; import numpy as np,pandas as pd,two,geom,pipeline as P
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rot
ang=two.ang; stem,use=(sys.argv+['two','1'])[1:3] if len(sys.argv)>2 else ('two','1'); use=int(use); O=json.load(open({'two':'dev/two-calib.json','twg':'dev/two-calib-guide.json'}[stem])); c705=('705','season705')[use]
A=sorted(sum((pickle.load(open(f,'rb')) for f in sorted(glob.glob(f'dev/{stem}-?.pkl'))),[]),key=lambda x:x[0]); T=pd.read_csv(f'dev/{stem}-windows-{use}.csv'); N=pd.read_csv(f'dev/{stem}-recs-{use}.csv').set_index('rec'); rows=[]
for a,b,p,q,qs in A:
    g=T[T.rec==a]
    if not len(g): continue
    q=(q,qs)[use]; ua={}; t,d,res,_,_,_=two.load(a); t,u=P.good(t,d,res,np.array(O['384']['S'])); lag=(P.stamp(a)-P.stamp(b))*3600.+N.off[a]
    for (i,j),h in g.groupby(['i','j']):
        x=np.unique(p['tracks'][i]); k=np.searchsorted(t,x); k=k[(k<len(t))]
        for r in h.itertuples():
            m=k[(t[k]>=r.k*30)&(t[k]<r.k*30+30)]
            if len(m)<4: continue
            v=np.median(u[m],0); rows.append((a[8:16],a,i,j,*(v/np.linalg.norm(v)),r.xb,r.yb,r.db))
W=pd.DataFrame(rows,columns='day rec i j ux uy uz xb yb db'.split()); u=W[['ux','uy','uz']].values; X=np.c_[W.xb,W.yb,868-W.db]; r=np.hypot(X[:,0],X[:,1]); H=868.
def pred(p): d=X-np.r_[p[3],p[4],0]; d/=np.linalg.norm(d,axis=1)[:,None]; return d
def err(p,k=slice(None)): return np.degrees((u@Rot.from_rotvec(p[:3]).as_matrix().T-pred(p))[k])
def solve(k,p0): return least_squares(lambda p:err(p,k).ravel(),p0,loss='soft_l1',f_scale=1.5,x_scale=(.01,.01,.01,50,50)).x
F=geom.frame(np.array(O['384']['up'])); best=None
for turn in np.arange(0,360,30.):
    M=Rot.from_euler('z',turn,degrees=True).as_matrix()@F
    if np.linalg.det(M)<0: M=M  # frame() is right-handed
    p=solve(slice(None),np.r_[Rot.from_matrix(M).as_rotvec(),0,0]); c=np.sum(np.sqrt(1+(err(p)/1.5)**2)-1)
    if best is None or c<best[0]: best=(c,p)
p=best[1]; upr=lambda p:Rot.from_rotvec(p[:3]).as_matrix()[2]; e=np.degrees(np.arccos(np.clip((u@Rot.from_rotvec(p[:3]).as_matrix().T*pred(p)).sum(1),-1,1))); own=np.array(O['384']['up'])
print(f'{stem}, AMAR705 {("these weeks","scored season")[use]}: {len(W)} half minutes, {W.groupby(["rec","i","j"]).ngroups} whales, {W.day.nunique()} dates; direction apart: middle {np.median(e):.2f} deg, 90% {np.percentile(e,90):.1f}; landers apart {np.hypot(p[3],p[4]):.0f} m')
print('  upright of AMAR384 by the other lander',np.round(upr(p),3),'lean from the mast %.1f'%ang(upr(p),(1,0,0)),'| by its own echoes',np.round(own,3),'%.1f'%ang(own,(1,0,0)),'| apart %.1f'%ang(own,upr(p)))
rng=np.random.default_rng(5); D=W.day.values; ud=np.unique(D); B=[]
for _ in range(200): k=np.concatenate([np.flatnonzero(D==d) for d in rng.choice(ud,len(ud))]); B.append(upr(solve(k,p)))
print('  dates drawn again: within %.1f deg (95%%); lean from the mast %.1f to %.1f'%(np.percentile([ang(b,upr(p)) for b in B],95),*np.percentile([ang(b,(1,0,0)) for b in B],[2.5,97.5])))
G=json.load(open('dev/lean384.json')); f=np.array(G['to 26 August 2019']['up']); fb=np.array(G['to 26 August 2019']['drawn']); x=[ang(b,fb[rng.integers(len(fb))]) for b in B for _ in range(20)]; print('  from the upright of the first months, by its own echoes: %.1f degrees (%.1f to %.1f, dates of both drawn again)'%(ang(f,upr(p)),*np.percentile(x,[2.5,97.5])))
for lo,hi in ((0,2500),(2500,4000),(4000,9000)):
    k=(r>=lo)&(r<hi)
    if k.sum()>30: s=solve(k,p); print(f'  only whales {lo}-{hi} m: {k.sum()} half minutes, upright',np.round(upr(s),3),'lean %.1f'%ang(upr(s),(1,0,0)))
try:
    Q=np.load('dev/Q384.npy'); V=json.load(open('dev/their_verticals.json')); [print('  the author\'s upright',k,np.round(Q@(np.array(v)/np.linalg.norm(v)),3),'from this one %.1f'%ang(upr(p),Q@(np.array(v)/np.linalg.norm(v)))) for k,v in V.items()]
except FileNotFoundError: pass
