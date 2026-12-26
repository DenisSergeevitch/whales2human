"""recording -> clicks with delays (clicks.py, unchanged) and, for every 30 s, the noise between the clicks: mean cross spectra of the four hydrophones over the quieter half of the frames.
usage: read.py shard nshard [delete]   takes data/snd/<recording>.<channel>.flac when <recording>.ok is there; ends when all of data/list/hat-order.csv is done"""
import sys,os,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,pandas as pd,clicks
from scipy.signal import get_window
def noise(x,fs,win=30.,n=512):
    w=get_window('hann',n).astype('f4'); m=int(win*fs); f=np.fft.rfftfreq(n,1/fs); b=(f>=1400)&(f<=3700); O=[]
    for a in range(0,len(x)-m+1,m):
        i=np.arange(a,a+m-n+1,n//2); X=np.fft.rfft(x[i[:,None]+np.arange(n)]*w[None,:,None],axis=1).astype('c8'); e=(np.abs(X[:,b])**2).sum((1,2)); q=X[e<=np.median(e)]; O.append(np.einsum('tfa,tfb->fab',q,np.conj(q))/len(q))
    return np.array(O,'c8')
if __name__=='__main__':
    sh,ns=int(sys.argv[1]),int(sys.argv[2]); dele=len(sys.argv)>3; os.makedirs('data/clk',exist_ok=True); L=list(dict.fromkeys(pd.read_csv('data/list/hat-order.csv').recording))[sh::ns]; t0=time.time(); idle=0; D=pd.read_csv('data/list/hat-order.csv'); stay=set(D[(D.set=='A')&D.sha256.notna()].recording)   # the sound of the pinned recordings stays for a second look
    while L:
        todo=[r for r in L if os.path.exists(f'data/snd/{r}.ok') and not os.path.exists(f'data/clk/{r}.npz')]
        if not todo:
            time.sleep(5); idle+=5; L=[r for r in L if not os.path.exists(f'data/clk/{r}.npz')]
            if idle>600: print('waited 10 minutes, still missing',len(L)); break
            continue
        idle=0
        for r in todo:
            ps=[f'data/snd/{r}.{c}.flac' for c in (1,2,3,4)]; x,fs=clicks.load(ps); q=clicks.detect(x,fs); N=noise(x,fs)
            np.savez(f'data/clk/{r}.tmp.npz',t=q[0],d=q[1],res=q[2].astype('f4'),cor=q[3].astype('f4'),snr=q[4].astype('f4'),noise=q[5].astype('f4'),fs=fs,dur=len(x)/fs); np.save(f'data/clk/{r}.noise.npy',N); os.rename(f'data/clk/{r}.tmp.npz',f'data/clk/{r}.npz')
            if dele and r not in stay: [os.remove(p) for p in ps]; os.remove(f'data/snd/{r}.ok')
            L.remove(r); print(r,f'{len(x)/fs:.0f}s fs{fs} clicks {len(q[0])} closing {np.mean(q[2]<25e-6):.2f} [{time.time()-t0:.0f}s]',flush=True)
