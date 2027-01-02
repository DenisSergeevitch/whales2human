"""is the late-echo test blind? the echoes of the whales found are moved OFF s later, everything else stays; then the echo is sought OFF s later. usage: ghost_plant.py out.csv shard nshard"""
import sys,json; import numpy as np,pandas as pd,finder,geom
D='../data/dev/'; dst,sh,ns=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); S=pd.read_csv(D+'sample.csv'); rows=[]
for x in list(S[S.group=='pairs'].itertuples())[sh::ns]:
    H=790. if x.deployment[:3]=='sav' else 460.; j=json.load(open(f'{D}upfit-{x.deployment}.json')); z=np.load(f'{D}clicks/{x.deployment}-{x.file}.npz'); g=z['res']<25e-6; t,d=z['t'][g],z['d'][g]
    if len(t)<50: continue
    u,nn=geom.direc(d,np.array(j['S'])); k=np.abs(nn-1)<.15; t,u=t[k],u[k]; up=np.array(j['up'])
    W,_=finder.whales(t,u,up,H); W=[w for w in W if finder.full(finder.place(w,_[0],_[1],H))]
    for off in (4.3,6.9):
        t2=t.copy(); mv=np.zeros(len(t),bool)
        for w in W: mv[w['j']]=True
        t2[mv]+=off; o=np.argsort(t2,kind='stable'); V,(az,el,sel)=finder.whales(t2[o],u[o],up,H,off); P=[p for p in (finder.place(v,az,el,H) for v in V) if finder.full(p)]
        rows.append((x.deployment,x.file,off,len(W),len(P)))
pd.DataFrame(rows,columns='dep file off real again'.split()).to_csv(dst,index=False)
