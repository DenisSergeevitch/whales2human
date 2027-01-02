"""after the first score: depth of the floor under AMAR705 and AMAR384 from the surface echoes in the same pairs of recordings, split at the move of AMAR384 on 5 November 2019, with the array shape of each recorder: own, swap (each with the other's), guide (right angles, arms of #2986). usage: floor_two.py before|after own|swap|guide"""
import sys,json; import numpy as np,pandas as pd,pipeline as P,geom
from scipy.optimize import least_squares
part,shape=sys.argv[1:3]; X=pd.read_csv('../data/list/two-pairs.csv'); X['d']=X.recording_705.str.split('.').str[1].str[:8]
X=X[X.d<'20191105'] if part=='before' else X[X.d>='20191105']; J=json.load(open('dev/two-calib.json')); arms=lambda up,x,y:np.diag([(1500/up)**2,(1500/x)**2,(1500/y)**2]); SH=dict(own={k:J[k]['S'] for k in ('705','384')},swap={'705':J['384']['S'],'384':J['705']['S']},guide={'705':arms(.504,.487,.488),'384':arms(.499,.488,.490)})[shape]
def fit(A,up0,H0):
    F=geom.frame(up0); mk=lambda p:(lambda v:v/np.linalg.norm(v))(F[2]+p[0]*F[0]+p[1]*F[1]); w=np.sqrt(A[:,7]/20)
    x=least_squares(lambda p:np.concatenate([q*w for q in P.resid(A,mk(p),H0*(1+p[2]))]),np.zeros(3),loss='soft_l1',f_scale=2.).x; return mk(x),H0*(1+x[2])
R={}
for k,c in (('705','recording_705'),('384','recording_384')):
    S,up=np.array(SH[k]),np.array(J[k]['up']); Z=[]
    for b in X[c]: z=np.load(f'../data/clk2/{b}.npz'); Z.append(P.good(z['t'],z['d'],z['res'],S))
    H=868.
    for tol in (14.,10.,7.,6.,6.): n,A=P.looks(Z,up,H,tol); up,H=fit(A,up,H)
    R[k]=(A,up,H)
rng=np.random.default_rng(2); n=len(X); D=[]; idx={k:{i:np.flatnonzero(R[k][0][:,8]==i) for i in range(n)} for k in R}
for _ in range(300):
    s=rng.integers(0,n,n); h=[fit(R[k][0][np.concatenate([idx[k][i] for i in s])],*R[k][1:])[1] for k in ('705','384')]; D.append(h[0]-h[1])
z=lambda A,up,H:np.median(np.hypot(*(lambda q:(q[2],q[1]))(__import__('finder').fix(A[:,6],np.radians(geom.angles(A[:,:3],up)[1]),H))))
an=lambda a,b:float(np.degrees(np.arccos(np.clip(np.dot(a,b),-1,1)))); print(f"{part} {shape} ({X.d.min()}-{X.d.max()}): {n} pairs; AMAR705 {R['705'][2]:.0f} m ({len(R['705'][0])} looks), AMAR384 {R['384'][2]:.0f} m ({len(R['384'][0])} looks); difference {R['705'][2]-R['384'][2]:+.0f} m, 95% {np.percentile(D,2.5):+.0f} to {np.percentile(D,97.5):+.0f}; 32 or more in {np.mean(np.array(D)>=32):.3f} of draws; upright from the three weeks' one: 705 {an(R["705"][1],np.array(J["705"]["up"])):.1f}, 384 {an(R["384"][1],np.array(J["384"]["up"])):.1f} deg",flush=True)
