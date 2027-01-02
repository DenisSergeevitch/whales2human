"""clicks by the page's rules (lander.detect, usable, directions), written again by me from reading them. rules: plan-third.md. usage: click3.py files.csv shard nshard outdir snddir [keep]"""
import sys,os,time,hashlib,json; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/../depth']
import numpy as np,pandas as pd,clicks
from scipy.signal import butter,sosfilt
P=clicks.PAIRS; v=np.array([[1,1,1],[1,-1,-1],[-1,1,-1],[-1,-1,1]],float)*.589/np.sqrt(8); B=np.array([v[j]-v[i] for i,j in P]); I=np.linalg.pinv(B)
A=np.zeros((6,4)); 
for k,(i,j) in enumerate(P): A[k,i]=1; A[k,j]=-1
A=np.linalg.pinv(A)
def detect(x,fs):
    assert fs==16000 and x.shape[1]==4; y=sosfilt(butter(4,(2000,7600),'band',fs=fs,output='sos'),x.astype('f8'),axis=0); c=np.r_[0,np.cumsum((y**2).sum(1))]; n=len(y); a=np.clip(np.arange(n)-4,0,n); b=np.clip(np.arange(n)+4,0,n); e=(c[b]-c[a])/8
    m=int(np.ceil(n/fs)); no=np.array([np.median(e[k*fs:(k+1)*fs:8]) for k in range(m)]); no[no<=0]=np.inf; N=no[np.arange(n)//fs]
    q=np.flatnonzero((e[1:-1]>15*N[1:-1])&(e[1:-1]>=e[:-2])&(e[1:-1]>e[2:]))+1; pk=[]
    for i in q:                                                # of two maxima less than 8 ms apart the louder stays
        if pk and i-pk[-1]<128:
            if e[i]>e[pk[-1]]: pk[-1]=i
        else: pk.append(i)
    pk=np.array(pk,int); pk=pk[(pk>60)&(pk<n-73)]; w=np.hanning(96)[None,:,None]; T=[];Q=[];lo=[]; f=np.fft.rfftfreq(256,1/fs); g=(f>=2000)&(f<=7600)
    for s in range(0,len(pk),3000):
        z=y[pk[s:s+3000,None]+np.arange(-24,72)]*w; F=np.fft.rfft(z,256,axis=1); en=np.sqrt((z**2).sum(1)); t=[];r_=[]
        for i,j in P:
            r=np.fft.irfft(F[:,:,j]*np.conj(F[:,:,i]),4096,axis=1)*16; r=np.concatenate([r[:,-160:],r[:,:161]],1); o=np.arange(len(r)); k0=(r[:,16:-16:16].argmax(1)+1)*16; W=r[o[:,None],k0[:,None]+np.arange(-16,17)]; k=W.argmax(1); q=np.clip(k,1,31); l,mid,u=W[o,q-1],W[o,q],W[o,q+1]; t.append((k0-160+q-16+np.clip(.5*(l-u)/(l-2*mid+u+1e-30),-1,1))/16); r_.append(W[o,k]/(en[:,i]*en[:,j]+1e-30))   # best whole sample first, then 1/16 sample around it
        T.append(np.array(t).T); Q.append(np.array(r_).T); W=(np.abs(F)**2).sum(2); lo.append(W[:,g&(f<4000)].sum(1)/W[:,g].sum(1))
    if not len(pk): return dict(t=np.zeros(0),db=np.zeros(0),slow=np.zeros((0,3)),d=np.zeros((0,3)),like=np.zeros(0),low=np.zeros(0))
    T,Q,lo=np.concatenate(T),np.concatenate(Q),np.concatenate(lo); s=-(T/fs)@I.T; res=np.sqrt(((T/fs+s@B.T)**2).mean(1))*fs; sp=np.linalg.norm(s,axis=1)*1500; k=(res<.5)&(sp>.4)&(sp<1.6)&(Q.min(1)>.35); tk=(-T/fs)@A.T
    return dict(t=pk[k]/fs,db=10*np.log10(e[pk]/N[pk])[k],slow=s[k]*1500,d=(tk[:,[0,1,3]]-tk[:,[2]])[k],like=Q.min(1)[k],low=lo[k])
if __name__=='__main__':
    f,sh,ns,out,snd=sys.argv[1:6]; keep=len(sys.argv)>6; D=pd.read_csv(f); os.makedirs(out,exist_ok=True); t0=time.time()
    for r in list(D.itertuples())[int(sh)::int(ns)]:
        o=f'{out}/{r.deployment}-{r.file}.npz'
        if os.path.exists(o): continue
        d=f'{snd}/{r.deployment}'; os.makedirs(d,exist_ok=True); p=clicks.fetch(r.name,r.md5,d); sha=hashlib.sha256(open(p,'rb').read()).hexdigest(); x,fs=clicks.load([p]); z=detect(x,fs); np.savez_compressed(o,**z,dur=len(x)/fs,sha=sha)
        if not keep: os.remove(p)
        print(r.deployment,r.file,f"{len(x)/fs:.0f}s clicks {len(z['t'])} [{time.time()-t0:.0f}s]",flush=True)
