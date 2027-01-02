"""recordings -> click tables. usage: clicks705.py list.csv shard nshard snddir outdir"""
import sys,os,time; import numpy as np,pandas as pd,clicks
f,sh,ns,snd,out=sys.argv[1:6]; os.makedirs(out,exist_ok=True); t0=time.time(); n=0
for x in list(pd.read_csv(f).itertuples())[int(sh)::int(ns)]:
    b=x.file.split('/')[-1]; o=f'{out}/{b[:-5]}.npz'; p=f'{snd}/{b}'
    if os.path.exists(o) or not os.path.exists(p): continue
    X,fs=clicks.load([p]); r=clicks.detect(X,fs); n+=1
    np.savez_compressed(o,t=r[0],d=r[1],res=r[2],cor=r[3],snr=r[4],noise=r[5],fs=fs,dur=len(X)/fs,sha=x.sha256)
    print(b,f'{len(X)/fs:.0f}s fs{fs} ch{X.shape[1]} clicks {len(r[0])} closing {np.mean(r[2]<25e-6):.2f} [{time.time()-t0:.0f}s]',flush=True)
