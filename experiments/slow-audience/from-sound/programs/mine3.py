"""rows and whales from click3.py by rule2.py, with the page's array (array.json) or my own of the second run. usage: mine3.py outdir files.csv page|own dst [dir of my calib files]"""
import sys,os,json; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/../depth',H+'/../gulf']
import numpy as np,pandas as pd,track,rule2
out,files,arr,dst=sys.argv[1:5]; F=pd.read_csv(files); PG=json.load(open(H+'/../../repo/experiments/slow-listeners/array.json')); Y=dict(nec511='2022',nec700='2023',nec370='2024'); A=[];B=[];C=[]
def load(z,dep):
    if arr=='page':
        j=PG[Y[dep]]; q=z['slow']@np.array(j['T']).T; n=np.linalg.norm(q,axis=1); u=q/n[:,None]; up=np.array(j['up']); a=np.cross(up,[1.,0,0] if abs(up[0])<.9 else [0,1.,0]); a/=np.linalg.norm(a); az=np.degrees(np.arctan2(u@np.cross(up,a),u@a))
    else:
        j=json.load(open(f'{sys.argv[5]}/{dep}-calib.json')); u,n=track.direc(z['d'],np.array(j['S'])); az,_=track.angles(u,np.array(j['up']))
    g=(np.abs(n-1)<.12)&(z['db']>11.8)&(z['like']>.4); return z['t'][g],az[g],z['db'][g],z['low'][g]
for r in F.itertuples():
    p=f'{out}/{r.deployment}-{r.file}.npz'
    if not os.path.exists(p): continue
    z=np.load(p); q=load(z,r.deployment); R=rule2.rows(*q); jit=np.mean([len(rule2.rows(*q,jitter=np.random.default_rng(k))) for k in range(10)]); A.append(dict(recording=r.recording,seconds=float(z['dur']),alone=len(q[0]),rows=len(R),chance=jit)); B+=[dict(recording=r.recording,**x) for x in R]; C+=[dict(recording=r.recording,whale=k,bearing=b) for k,b in enumerate(rule2.whales(q[0],q[1]))]
for n,x in (('rec',A),('rows',B),('whales',C)): pd.DataFrame(x).to_csv(f'{dst}-{n}.csv',index=False)
print('recordings',len(A),'rows',len(B),'chance rows %.1f'%sum(a['chance'] for a in A),'whales',len(C))
