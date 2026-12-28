import pickle,sys,numpy as np,pandas as pd,os
sys.path.insert(0,'.'); import chain; from chain import lander,far
for r in ('384','705'):
    u=pickle.load(open(f'box/dev{r}.pkl','rb')); cal=u['cal']; T=pd.read_csv('../../repo/experiments/adeon/pace-development.csv'); names=sorted(u['rec'])
    tab={n:np.load(f'box/dev{r}/{n}.npz')['d'] for n in names}; ok=[n for n in names if len(tab[n])<=40000 and (tab[n][:,8]<4.2).sum()>=30]
    f=lambda ns: far.calibrate([tab[n][tab[n][:,8]<4.2] for n in ns])
    c0=f(ok); G=lambda c: c['T'].T@c['T']                      # frame-free shape of the array
    raw=lambda c: np.linalg.inv(c['T'])@c['up']                 # up in raw slowness coordinates
    rng=np.random.default_rng(0)
    for k in range(4):
        ns=list(rng.choice(ok,len(ok)//2,replace=False)); c=f(ns); M=c0['T']; a=M@raw(c); b=M@raw(c0); a/=np.linalg.norm(a); b/=np.linalg.norm(b)
        print(r,'half of',len(ok),'files: array shape off by %.2f%%'%(100*np.abs(np.linalg.eigvals(np.linalg.solve(G(c0),G(c)))-1).max()),'vertical off by %.1f degrees'%np.degrees(np.arccos(min(1,abs(a@b)))))
    P=[]                                                        # published bearing against mine, recordings with the same single whale
    for n in names:
        q=T[T.recording==n]; w=u['rec'][n]['whales']
        for _,x in q.iterrows():
            m=[v for v in w if abs(v['interval']/x.pace-1)<.02]
            if len(m)==1: P.append((x.bearing,float(m[0]['row'][6])))
    print(sorted(P))
