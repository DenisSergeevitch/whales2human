"""after the first score: the author's directions (open #2968, both.csv.gz) beside ours in the same recordings of the two landers, matched by the delay of the echo; one turn (and mirror) between the frames; then all uprights in one frame. usage: theirframe.py"""
import json; import numpy as np,pandas as pd,pipeline as P,geom,lean384,finder,two
H=868.; ang=lean384.ang; O=json.load(open('dev/two-calib.json')); d=pd.read_csv('../data/pr2968/both.csv.gz').iloc[1:]; V=json.loads(open('dev/their_verticals.json').read()); q=lambda v:np.array(v)/np.linalg.norm(v)
def ortho(a,b):
    U,_,W=np.linalg.svd(a.T@b); return (U@W).T          # b = Q a, mirror allowed
for lander,c in (('384',1),('705',2)):
    S,up=np.array(O[lander]['S']),np.array(O[lander]['up']); rec=d[f'recording_{lander}'].values; X=[];Y=[];EX=[];EY=[]
    for r in sorted(set(rec)):
        try: z=two.load(r)
        except FileNotFoundError: continue
        t,u=P.good(*z[:3],S); n,A=P.looks([(t,u)],up,H,8.) if len(t) else (0,[])
        if not len(A): continue
        for g in d[rec==r].itertuples():
            tau=getattr(g,f'delay{c}'); k=np.flatnonzero(np.abs(A[:,6]-tau)<.0007)
            if len(k)==1: X.append([getattr(g,f'{e}{c}') for e in ('dx','dy','dz')]); Y.append(A[k[0],:3]); EX.append([getattr(g,f'{e}{c}') for e in ('ex','ey','ez')]); EY.append(A[k[0],3:6])
    X,Y,EX,EY=(np.array(x,float) for x in (X,Y,EX,EY)); XX,YY=np.r_[X,EX],np.r_[Y,EY]; best=None; rng=np.random.default_rng(0)
    for _ in range(3000):
        i=rng.choice(len(X),2,replace=False); i=np.r_[i,i+len(X)]; Q=ortho(XX[i],YY[i]); e=np.degrees(np.arccos(np.clip((XX@Q.T*YY).sum(1),-1,1))); s=(e<4).sum()
        if best is None or s>best[0]: best=(s,Q)
    Q=best[1]
    for _ in range(10): e=np.degrees(np.arccos(np.clip((XX@Q.T*YY).sum(1),-1,1))); g=e<5; Q=ortho(XX[g],YY[g])
    print(lander,len(X),'half minutes matched by the delay, within 5 deg',int(g.sum()),'of',len(g),'directions; middle difference %.2f deg'%np.median(e[g]),'det %.0f'%np.linalg.det(Q)); np.save(f'dev/Q{lander}.npy',Q)
    if lander=='384':
        for k,v in V.items(): print('   their upright',k,'in our frame',np.round(Q@q(v),3),'lean from the mast %.1f'%ang(Q@q(v),(1,0,0)))
    else:
        for k,v in dict(season=d.attrs.get('x',(.36927,.77908,-.50662))).items(): print('   their upright',k,'in our frame',np.round(Q@q(v),3),'lean from the mast %.1f'%ang(Q@q(v),(1,0,0)),'; from ours of these weeks %.1f, of the scored season %.1f'%(ang(Q@q(v),up),ang(Q@q(v),np.array(O['season705']['up']))))
