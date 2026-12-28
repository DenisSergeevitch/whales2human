"""upright and depth of the lander together, from direct clicks and their surface echoes. usage: floor.py lander glob start_depth [period from to]"""
import sys,glob,json; import numpy as np,pipeline as P,geom
from scipy.optimize import least_squares
k,g,H=sys.argv[1],sys.argv[2],float(sys.argv[3]); lo,hi=(sys.argv[4],sys.argv[5]) if len(sys.argv)>5 else ('0','9'); J=json.load(open('dev/two-calib.json'))[k]; S,up=np.array(J['S']),np.array(J['up']); Z=[];N=[]
for f in sorted(glob.glob(g)):
    d=f.split('.')[-2]
    if not lo<=d<=hi: continue
    z=np.load(f); q=P.good(z['t'],z['d'],z['res'],S)
    if len(q[0])>=100: Z.append(q); N.append(d)
s=max(1,len(Z)//80); Z,N=Z[::s],N[::s]
def fit(A,up0,H0,x0=None):
    F=geom.frame(up0); mk=lambda p:(lambda v:v/np.linalg.norm(v))(F[2]+p[0]*F[0]+p[1]*F[1]); w=np.sqrt(A[:,7]/20)
    x=least_squares(lambda p:np.concatenate([q*w for q in P.resid(A,mk(p),H0*(1+p[2]))]),np.zeros(3) if x0 is None else x0,loss='soft_l1',f_scale=2.).x; return mk(x),H0*(1+x[2])
h=[]
for tol in (14.,10.,7.,6.,6.,6.): n,A=P.looks(Z,up,H,tol); up,H=fit(A,up,H); h.append(round(H,1))
a,b=P.resid(A,up,H); rng=np.random.default_rng(1); ids=np.unique(A[:,8]); idx={i:np.flatnonzero(A[:,8]==i) for i in ids}; B=[fit(A[np.concatenate([idx[i] for i in rng.choice(ids,len(ids))])],up,H)[1] for _ in range(200)]
print(f"AMAR{k} {g.split('/')[-2]} {lo}-{hi} start {sys.argv[3]}: {len(Z)} recordings, {len(ids)} with echoes, {len(A)} looks; depth {H:.0f} m, 95% {np.percentile(B,2.5):.0f} to {np.percentile(B,97.5):.0f}; steps {h}; middle misfit {np.median(np.abs(a)):.2f} {np.median(np.abs(b)):.2f} deg; upright {np.round(up,4)}",flush=True)
