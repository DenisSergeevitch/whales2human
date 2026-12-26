"""did AMAR384 lean another way from autumn 2019 on? Its upright from its own clicks and surface echoes, for three periods, with one array shape. usage: lean384.py seek N | lean384.py fit
Same rules as for AMAR705; no direction is taken from anybody: the start is searched on a grid of all directions within 60 degrees of the array's first axis."""
import sys,glob,json; import numpy as np,pipeline as P
H=868.; ang=lambda a,b:float(np.degrees(np.arccos(np.clip(np.dot(a,b),-1,1))))
def load():
    G={'to 26 August 2019':[],'3 to 23 October 2019':[],'28 October to 16 November 2019':[]}
    for f in sorted(glob.glob('../data/clk3/AMAR384.*.npz')+glob.glob('../data/clk2/AMAR384.*.npz')):
        z=np.load(f); d=f.split('AMAR384.')[1][:8]; k=list(G)[0 if d<='20190826' else 1 if d<='20191023' else 2]; G[k].append((d,(z['t'],z['d'],z['res'],z['cor'],z['snr'])))
    return G
def grid(step=12.,wide=60.):
    out=[(1.,0,0)]
    for r in np.arange(step,wide+.1,step):
        m=max(6,int(round(2*np.pi*np.sin(np.radians(r))/np.radians(step)))); out+=[(np.cos(np.radians(r)),np.sin(np.radians(r))*np.cos(a),np.sin(np.radians(r))*np.sin(a)) for a in 2*np.pi*np.arange(m)/m]
    return np.array(out)
def seek(Z,g):
    """echoes found from every start, wide tolerance"""
    return np.array([P.looks(Z,u,H,12.)[0] for u in g])
if __name__=='__main__':
    G=load(); L=sum(([l for _,l in v] for v in G.values()),[]); S,sh,n=P.shape(L,1500); g=grid()
    if sys.argv[1]=='seek':
        i=int(sys.argv[2]); k=list(G)[i]; Z=[P.good(*l[:3],S) for _,l in G[k]]; Z=sorted(Z,key=lambda z:-len(z[0]))[:10]; c=seek(Z,g); o=np.argsort(-c)[:4]; json.dump(dict(period=k,starts=g[o].tolist(),echoes=c[o].tolist()),open(f'dev/lean-seek-{i}.json','w')); print(k,len(g),'starts; echoes found from the best four',c[o].tolist(),'middle',int(np.median(c)),'their distance from the best',[round(ang(g[o[0]],g[x]),1) for x in o]); sys.exit()
    print(f'one array shape from {len(L)} recordings: {n} loud clicks, {sh:.2%} on the ellipsoid'); U={}
    for i,(k,v) in enumerate(G.items()):
        S1,s1,_=P.shape([l for _,l in v],1500); Z=[P.good(*l[:3],S) for _,l in v]; day=np.array([d for d,_ in v]); T=[P.vertical(Z,H,s) for s in json.load(open(f'dev/lean-seek-{i}.json'))['starts'][:3]]; T=[t for t in T if t[0] is not None]; T.sort(key=lambda t:-t[2][-1][1]); up,A,h=T[0]; rng=np.random.default_rng(4); ud=np.unique(day); kd=day[A[:,8].astype(int)]; B=[]
        for _ in range(200): x=np.concatenate([np.flatnonzero(kd==d) for d in rng.choice(ud,len(ud))]); B.append(P.lean(A[x],up,H) if len(x)>=6 else up)
        own=P.vertical([P.good(*l[:3],S1) for _,l in v],H,up)[0]; U[k]=(up,np.array(B),Z); print(f'{k}: {len(v)} recordings, {len(ud)} dates, own shape {s1:.2%}; upright {np.round(up,4).tolist()} from {h[-1][1]} echoes, misfit across {h[-1][3]} and in height {h[-1][4]} deg; days drawn again: within {np.percentile([ang(up,b) for b in B],95):.2f} deg (95%); other starts {[round(ang(up,t[0]),2) for t in T[1:]]} deg away; with this period\'s own shape {ang(up,own):.2f} deg away')
    json.dump({k:dict(up=v[0].tolist(),drawn=v[1].tolist()) for k,v in U.items()},open('dev/lean384.json','w'))
    K=list(U)
    for a in range(3):
        for b in range(a): x=[ang(p,q) for p,q in zip(U[K[a]][1],U[K[b]][1])]; print(f'{K[b]} | {K[a]}: {ang(U[K[a]][0],U[K[b]][0]):.1f} degrees ({np.percentile(x,2.5):.1f} to {np.percentile(x,97.5):.1f}, days drawn again)')
    for a in range(3): print(K[a],'echoes found and their misfit in height with the upright of each period:',[(P.looks(U[K[a]][2],U[K[b]][0],H,6.)[0],round(float(np.median(np.abs(P.resid(P.looks(U[K[a]][2],U[K[b]][0],H,6.)[1],U[K[b]][0],H)[1]))),2)) for b in range(3)])
