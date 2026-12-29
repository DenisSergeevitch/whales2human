"""clocks.py: do the listed click times belong to the sound? For each file with 4+ calls: mean level at the clicks for shifts of -3..3 s"""
import pandas as pd,numpy as np,soundfile as sf,os
from scipy import signal
A=pd.read_pickle('../cache/count/all_codas.pkl');A=A[~A.hold&A.path.str.contains('aud/|raw/ext')];O=[]
for p,q in A.groupby('path'):
    x,fs=sf.read(p,dtype='float32',always_2d=True,stop=int(300*sf.info(p).samplerate));x=x[:,0];h=fs//1000;y=np.abs(signal.sosfilt(signal.butter(4,[2000,min(20000,.45*fs)],'band',fs=fs,output='sos'),x));m=len(y)//h;e=20*np.log10(y[:m*h].reshape(m,h).max(1)+1e-7);e=np.clip(e-np.median(e),0,40);e=np.maximum.reduce([e,np.r_[e[1:],0],np.r_[0,e[:-1]]])
    k=np.unique((np.concatenate(q.t.values)*1e3).astype(int));S=np.arange(-3000,3001);v=np.array([e[k[(k+s>=0)&(k+s<m)]+s].mean() if ((k+s>=0)&(k+s<m)).mean()>.6 else 0 for s in S]);b=S[v.argmax()];z=np.flatnonzero(x!=0)
    O.append((os.path.basename(p),q.kind.iloc[0],len(q),v[2998:3003].max(),b,v.max(),z[0]/fs if len(z) else 0))
O=pd.DataFrame(O,columns='file kind calls at_listed best_shift_ms at_best silent_start'.split());O.to_pickle('../cache/count/clocks.pkl');b=O[(O.best_shift_ms.abs()>12)&(O.at_best>O.at_listed+8)];print('files',len(O),'wrong clock',len(b));print(b.sort_values('calls',ascending=False).round(2).head(25).to_string());print('silent start over .5 s',O[O.silent_start>.5].file.tolist())
