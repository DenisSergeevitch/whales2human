"""second version, after looking up the author's rules: slow clicks are taken from the usual click band. my own detector (../depth/clicks.py) plus the share of the energy of 2-7.6 kHz below 4 kHz.
usage: sclicks2.py files.csv shard nshard outdir snddir [keep]"""
import sys,os,time,hashlib; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/../depth']
import numpy as np,pandas as pd,clicks
from scipy.signal import butter,sosfiltfilt
def low(x,fs,t,h=48):
    y=sosfiltfilt(butter(4,(2000,7600),'band',fs=fs,output='sos'),x,axis=0).astype('f4'); f=np.fft.rfftfreq(256,1/fs); g=(f>=2000)&(f<=7600); b=g&(f<4000); k=np.clip(np.round(t*fs).astype(int),h,len(x)-2*h); w=np.hanning(2*h)[None,:,None]; o=[]
    for i in range(0,len(k),4000): P=(np.abs(np.fft.rfft(y[k[i:i+4000,None]+np.arange(-h//2,2*h-h//2)]*w,256,axis=1))**2).sum(2); o.append(P[:,b].sum(1)/(P[:,g].sum(1)+1e-30))
    return np.concatenate(o) if o else np.zeros(0)
def work(x,fs): q=clicks.detect(x,fs); return dict(t=q[0],d=q[1],res=q[2],cor=q[3],snr=q[4],noise=q[5],low=low(x,fs,q[0]),fs=fs,dur=len(x)/fs)
if __name__=='__main__':
    f,sh,ns,out,snd=sys.argv[1:6]; keep=len(sys.argv)>6; D=pd.read_csv(f); os.makedirs(out,exist_ok=True); t0=time.time()
    for r in list(D.itertuples())[int(sh)::int(ns)]:
        o=f'{out}/{r.deployment}-{r.file}.npz'
        if os.path.exists(o): continue
        d=f'{snd}/{r.deployment}'; os.makedirs(d,exist_ok=True); p=clicks.fetch(r.name,r.md5,d); sha=hashlib.sha256(open(p,'rb').read()).hexdigest(); x,fs=clicks.load([p]); z=work(x,fs); np.savez_compressed(o,**z,sha=sha)
        if not keep: os.remove(p)
        print(r.deployment,r.file,f"{z['dur']:.0f}s clicks {len(z['t'])} low {np.mean(z['low']>.55):.2f} [{time.time()-t0:.0f}s]",flush=True)
