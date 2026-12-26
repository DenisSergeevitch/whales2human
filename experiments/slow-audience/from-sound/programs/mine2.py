"""usage: mine2.py outdir files.csv dst"""
import sys,os,json; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/../depth',H+'/../gulf']
import numpy as np,pandas as pd,track,calib,beams,rule2
out,files,dst=sys.argv[1:4]; F=pd.read_csv(files); A=[];B=[];C=[]
for dep in sorted(set(F.deployment)):
    L=[(r.recording,np.load(f'{out}/{dep}-{r.file}.npz')) for r in F[F.deployment==dep].itertuples() if os.path.exists(f'{out}/{dep}-{r.file}.npz')]
    if not L: continue
    cal=f'{out}/{dep}-calib.json'
    if os.path.exists(cal): j=json.load(open(cal)); S,up=np.array(j['S']),np.array(j['up'])
    else:
        S,sh,n=calib.shape(L); U=[]
        for _,z in L: g=(z['res']<25e-6)&(z['low']>.4)&(z['snr']>15); u,nn=track.direc(z['d'][g],S); u=u[np.abs(nn-1)<.1]; U.append(u[np.random.default_rng(0).permutation(len(u))[:2000]])
        up=beams.ring(np.concatenate(U)); json.dump(dict(S=S.tolist(),up=up.tolist(),share=float(sh),n=int(n)),open(cal,'w')); print(dep,len(L),'recordings, clicks',n,'on ellipsoid %.3f'%sh,'spacing cm',np.round(150000/np.sqrt(np.diag(S)),1),'tilt %.1f'%np.degrees(np.arccos(up[0])),flush=True)
    for rec,z in L:
        q=rule2.load(z,S,up); R=rule2.rows(*q); jit=np.mean([len(rule2.rows(*q,jitter=np.random.default_rng(k))) for k in range(10)]); W=rule2.whales(q[0],q[1]); A.append(dict(recording=rec,seconds=float(z['dur']),alone=len(q[0]),rows=len(R),chance=jit)); B+=[dict(recording=rec,**r) for r in R]; C+=[dict(recording=rec,whale=k,bearing=b) for k,b in enumerate(W)]
for n,x in (('rec',A),('rows',B),('whales',C)): pd.DataFrame(x).to_csv(f'{dst}-{n}.csv',index=False)
print('recordings',len(A),'rows',len(B),'chance rows %.1f'%sum(a['chance'] for a in A),'whales',len(C))
