"""recording -> click times, delays between hydrophones, loudness. usage: clicks.py files.csv shard nshard outdir snddir [keep]
files.csv: deployment,file,name,md5 (one row a file; separate channel files have four rows)"""
import sys,os,hashlib,base64,urllib.request,time,io
import numpy as np,pandas as pd,soundfile as sf
from scipy.signal import butter,sosfiltfilt,find_peaks
from scipy.ndimage import median_filter,uniform_filter1d
PAIRS=[(0,1),(0,2),(0,3),(1,2),(1,3),(2,3)]
def band(fs): return (2000,7500) if fs>=16000 else (1400,3700)
def fetch(name,md5,d):
    p=f'{d}/{name.split("/")[-1]}'
    if '.1/' in name or '.2/' in name or '.3/' in name or '.4/' in name: p=f'{d}/ch{name.split("/audio/")[1].split("/")[1][-1]}-{name.split("/")[-1]}'
    if not os.path.exists(p):
        b=urllib.request.urlopen('https://storage.googleapis.com/noaa-passive-bioacoustic/'+urllib.request.quote(name),timeout=120).read()
        assert base64.b64encode(hashlib.md5(b).digest()).decode()==md5,'md5 '+name
        open(p+'.part','wb').write(b); os.rename(p+'.part',p)
    return p
def load(ps):
    X=[sf.read(p,dtype='float32',always_2d=True) for p in ps]; fs=X[0][1]; n=min(len(x) for x,_ in X)
    return np.concatenate([x[:n] for x,_ in X],1),fs
def detect(x,fs,thr=8.,sep=.010,W=.008):
    y=sosfiltfilt(butter(4,band(fs),'band',fs=fs,output='sos'),x,axis=0).astype('f4')
    e=uniform_filter1d((y**2).sum(1),max(3,int(fs*.001))); b=int(fs*.01); m=len(e)//b
    q=median_filter(np.median(e[:m*b].reshape(m,b),1),51,mode='nearest'); noise=np.interp(np.arange(len(e)),(np.arange(m)+.5)*b,q)+1e-20
    s=e/noise; pk,_=find_peaks(s,height=thr,distance=int(sep*fs)); h=int(W*fs/2); pk=pk[(pk>h+2)&(pk<len(e)-h-2)]
    N=4*h if 4*h>=128 else 128; N=int(2**np.ceil(np.log2(N))); U=16; w=np.hanning(2*h+2)[1:-1]; L=int(np.ceil(.00056*fs*U)); T=[];Q=[]
    for k in range(0,len(pk),4000):
        g=y[pk[k:k+4000,None]+np.arange(-h,h)]*w[None,:,None]; F=np.fft.rfft(g,N,axis=1); en=np.sqrt((g**2).sum(1)); t=[];c=[]
        for a,z in PAIRS:
            r=np.fft.irfft(F[:,:,a]*np.conj(F[:,:,z]),N*U,axis=1)*U; r=np.concatenate([r[:,-L:],r[:,:L+1]],1); i=r[:,1:-1].argmax(1)+1; j=np.arange(len(r))
            l,m0,u=r[j,i-1],r[j,i],r[j,i+1]; d=(l-u)/(2*(l-2*m0+u)+1e-30); t.append((i-L+np.clip(d,-1,1))/(fs*U)); c.append(m0/(en[:,a]*en[:,z]+1e-30))
        T.append(np.array(t).T); Q.append(np.array(c).T)
    T=np.concatenate(T) if T else np.zeros((0,6)); Q=np.concatenate(Q) if Q else np.zeros((0,6))
    A=np.zeros((6,4)); 
    for k,(a,z) in enumerate(PAIRS): A[k,a]=1; A[k,z]=-1
    P=np.linalg.pinv(A); tk=T@P.T; res=np.sqrt(((T-tk@A.T)**2).mean(1))
    return pk/fs,tk[:,[0,1,3]]-tk[:,[2]],res,Q.mean(1),s[pk],noise[pk]
if __name__=='__main__':
    f,sh,ns,out,snd=sys.argv[1:6]; keep=len(sys.argv)>6; D=pd.read_csv(f); os.makedirs(out,exist_ok=True); os.makedirs(snd,exist_ok=True); t0=time.time()
    ks=sorted(set(zip(D.deployment,D.file)))[int(sh)::int(ns)]
    for dep,fi in ks:
        o=f'{out}/{dep}-{fi}.npz'
        if os.path.exists(o): continue
        g=D[(D.deployment==dep)&(D.file==fi)].sort_values('name'); d=f'{snd}/{dep}'; os.makedirs(d,exist_ok=True)
        ps=[fetch(n,m,d) for n,m in zip(g.name,g.md5)]; sha=[hashlib.sha256(open(p,'rb').read()).hexdigest() for p in ps]
        x,fs=load(ps); r=detect(x,fs)
        np.savez_compressed(o,t=r[0],d=r[1].astype('f8'),res=r[2],cor=r[3],snr=r[4],noise=r[5],fs=fs,dur=len(x)/fs,nch=x.shape[1],sha=np.array(sha),names=np.array(list(g.name)))
        if not keep: [os.remove(p) for p in ps]
        print(dep,fi,f'{len(x)/fs:.0f}s fs{fs} ch{x.shape[1]} clicks {len(r[0])} closing {np.mean(r[2]<25e-6):.2f} [{time.time()-t0:.0f}s]',flush=True)
