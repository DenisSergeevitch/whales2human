"""noisy.py SOUND CLICKS CAL.pkl PART PARTS GAIN_DB : before any mix. How many lone whales are still found when made-up noise of the recording's own colour is added (GAIN_DB over its own noise)? Prints no interval."""
import csv,glob,os,sys,pickle
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,chain
from scipy.signal import stft
S,C,K,a,b,g=*sys.argv[1:4],int(sys.argv[4]),int(sys.argv[5]),float(sys.argv[6]); H=os.path.dirname(os.path.abspath(__file__)); cal=pickle.load(open(K,'rb'))['cal']; r=C[1:]
L=[s['recording'] for s in csv.DictReader(open(f'{H}/sample-{r}.csv')) if s['group']=='lone']; box=f'noisy{a}.{g}.box'; os.makedirs(box,exist_ok=True)
for n in [n for n in L if os.path.exists(f'{S}/{n}.flac')][a::b]:
    x=chain.sound(f'{S}/{n}.flac'); d,nf=chain.clicks(x); w0=chain.found(d,nf,cal,n,box)
    if len(w0)!=1: print(n,'unmixed',len(w0)); continue
    e=d.copy(); e[:,1]-=3; w1=chain.found(e,nf,cal,n,box); rng=np.random.default_rng(int(n[-7:-1])); z=[]
    for c in range(4):
        f,t,q=stft(x[c],16000,nperseg=1024); m=np.sqrt(np.median(abs(q)**2,1)); W=rng.normal(size=x.shape[1]); Z=np.fft.rfft(W); z.append(np.fft.irfft(Z*np.interp(np.fft.rfftfreq(len(W),1/16000),f,m),len(W)))
    z=np.array(z,dtype='f4'); k=10**((np.median(nf)-np.median(chain.lander.detect(z,sos=chain.lander.SOS)[1] if 0 else 10*np.log10(np.median(chain.lander._energy(np.stack([chain.lander._band(z[c],chain.lander.SOS) for c in range(4)]),8))+1e-20)))/20+g/20)
    d,nf2=chain.clicks(x+(z*k).astype('f4')); w2=chain.found(d,nf2,cal,n,box); print(n,'snr',w0[0]['row'][11],'3 dB weaker',len(w1),'noise added',round(float(np.median(nf2)-np.median(nf)),1),'found',len(w2),flush=True)
os.rmdir(box)
