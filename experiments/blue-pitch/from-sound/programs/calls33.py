"""The 33 sample calls of the page, one by one: fetch 10 min on either side from MBARI's file, run the frozen finder on them (list from 5 up), draw them blind.
usage: calls33.py get | look OFFSET"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,pandas as pd,hashlib,concurrent.futures as cf
from scipy.signal import upfirdn
import fetch as G,finder as F
D=pd.read_csv('repo/experiments/blue-pitch/sample_calls.csv');os.makedirs('data/s33',exist_ok=True)
def one(i):
    r=D.loc[i];f=f'data/s33/{i:02d}.npz'
    if os.path.exists(f):return
    q=r.source_file.split('/')[-1];ymd=q.split('-')[1][:8] if q.startswith('MARS') else q;s=r.sample_offset/2000;a=max(0,int(s)-600);b=min(86400,int(s)+600)
    d=G.get(f'{G.BASE}{ymd[:4]}/{ymd[4:6]}/MARS-{ymd}T000000Z-2kHz.wav',332+a*6000,332+b*6000-1);u=np.frombuffer(d,np.uint8).reshape(-1,3)
    v=((u[:,0].astype(np.int32)<<8|u[:,1].astype(np.int32)<<16|u[:,2].astype(np.int32)<<24)>>8).astype(float);v-=v.mean()
    y=upfirdn(G.TAPS,v,1,8)[(len(G.TAPS)-1)//16:][:len(v)//8].astype(np.float32);np.savez(f,x=y,t0=a,t=s-a,sha=hashlib.sha256(d).hexdigest())
if sys.argv[1]=='get':
    with cf.ThreadPoolExecutor(8) as p:list(p.map(one,range(len(D))))
    print(len(D),'pieces; offset column equals start time x 2000 in',int((abs(D.sample_offset-D.start_s*2000)<=1).sum()))
else:
    from draw import sheet
    off=float(sys.argv[2]);R=[];it=[];g=np.random.default_rng(1580);o=g.permutation(len(D));sh=g.uniform(-2.5,2.5,len(D)).round(2)
    for k,i in enumerate(o):
        z=np.load(f'data/s33/{i:02d}.npz');x=z['x'].astype(float);t=float(z['t'])+off;L=F.run(f'data/s33/{i:02d}.npz',5,False,x);n=[h for h in L if abs(h[1]-t)<=4];h=max(n,key=lambda h:h[2]) if n else None;far=min(L,key=lambda h:abs(h[1]-t)) if L else None
        r=D.loc[i];R.append(dict(row=i,id=500+k,year=r.year,time_utc=r.time_utc,author_score=r.match_score,author_pitch=r.start_pitch_hz,shift=sh[k],my_score=h[2] if h else None,dt=round(h[1]-t,2) if h else None,my_start=h[5] if h else None,my_middle=h[15] if h else None,nearest_other=None if h or not far else round(far[1]-t,1),nearest_score=None if h or not far else far[2],sha256=str(z['sha'])))
        a=int(max(0,(t-60)*250));it.append((500+k,x[a:int((t+60)*250)],t-a/250,sh[k]))
    T=pd.DataFrame(R).sort_values('row');T.to_csv('data/calls33.csv',index=False);print(T.drop(columns=['sha256','shift','id']).to_string())
    for k in range(0,len(it),6):sheet(it[k:k+6],f'pictures/sheet_{91+k//6}.png')
