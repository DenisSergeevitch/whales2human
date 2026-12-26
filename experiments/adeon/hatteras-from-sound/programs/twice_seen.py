"""after the first score: how often is a planted whale in two directions told? The made-up recordings of the kind "twice" (one whale also heard 12 to 40 degrees away, 0.15 to 2 s behind); pairs in which one track is the whale and the other its second direction, by nearest true bearing. usage: twice_seen.py dir"""
import sys,glob; sys.path.insert(0,'work'); import numpy as np,pandas as pd,chain,twins; from chain import turn
n=told=0; o=w=0; nr=0
for i,f in enumerate(sorted(glob.glob(sys.argv[1]+'/twice-*.npz'))):
    z=dict(np.load(f)); S,up,_=chain.array([z]); R,c=chain.whales(z,S,up); q=pd.DataFrame(z['truth'],columns='k second b n'.split()); m=pd.DataFrame(R,columns='w second b n'.split()); j=q.merge(m,on='second',suffixes=('','_m')); nr+=1
    rot=np.arange(-180,180.); r0=rot[int(np.argmax([np.clip(1-np.abs(turn(j.b-j.b_m-r))/6,0,1).sum() for r in rot]))]; j['e']=np.abs(turn(j.b-j.b_m-r0)); j=j[(j.e<4)&(j.n>=8)]
    who={t:g.groupby('k').size().idxmax() for t,g in j.groupby('w')}; P=chain.pairs(pd.DataFrame([('r','d',*x) for x in R],columns='recording station_day whale second bearing n'.split()))
    for r in P.itertuples():
        t=twins.told(*twins.tie(c[r.a][:,0],c[r.b][:,0]))!=''; k={who.get(r.a),who.get(r.b)}
        if k=={0,100}: n+=1; told+=t
        else: o+=1; w+=t
print(nr,'recordings;',n,'pairs of tracks are one whale in two directions, told',told,'; other pairs',o,', told',w)
