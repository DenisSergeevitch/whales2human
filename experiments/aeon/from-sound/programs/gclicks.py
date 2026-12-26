"""clicks of the Gulf recordings with middle frequency. usage: gclicks.py files.csv shard nshard outdir snddir [keep]"""
import sys,os,time,hashlib; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../depth'))
import numpy as np,pandas as pd,clicks
def centre(x,fs,t,lo=1000,hi=8000):
    h=int(.004*fs); w=np.hanning(2*h); f=np.fft.rfftfreq(256,1/fs); b=(f>=lo)&(f<min(hi,fs/2-100)); o=[]; k=np.round(t*fs).astype(int); off=int(.025*fs); k2=np.clip(k-off,h,None)
    for i in range(0,len(k),5000):
        P=lambda q:(np.abs(np.fft.rfft(x[np.clip(q[:,None]+np.arange(-h,h),0,len(x)-1)]*w[None,:,None],256,axis=1))**2).sum(2)[:,b]
        p=np.clip(P(k[i:i+5000])-P(k2[i:i+5000]),0,None); o.append((p*f[b]).sum(1)/(p.sum(1)+1e-30))
    return np.concatenate(o) if o else np.zeros(0)
f,sh,ns,out,snd=sys.argv[1:6]; keep=len(sys.argv)>6; D=pd.read_csv(f); os.makedirs(out,exist_ok=True); t0=time.time()
for r in list(D.itertuples())[int(sh)::int(ns)]:
    o=f'{out}/{r.deployment}-{r.file}.npz'
    if os.path.exists(o): continue
    d=f'{snd}/{r.deployment}'; os.makedirs(d,exist_ok=True); p=clicks.fetch(r.name,r.md5,d); sha=hashlib.sha256(open(p,'rb').read()).hexdigest(); x,fs=clicks.load([p]); q=clicks.detect(x,fs); c=centre(x,fs,q[0])
    np.savez_compressed(o,t=q[0],d=q[1],res=q[2],cor=q[3],snr=q[4],noise=q[5],cen=c,fs=fs,dur=len(x)/fs,nch=x.shape[1],sha=sha)
    if not keep: os.remove(p)
    print(r.deployment,r.file,f'{len(x)/fs:.0f}s clicks {len(c)} below 4.6k {np.mean(c<4600):.2f} closing {np.mean(q[2]<25e-6):.2f} [{time.time()-t0:.0f}s]',flush=True)
