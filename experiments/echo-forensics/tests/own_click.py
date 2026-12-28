"""own_click.py: can a found echo be the call's own next click? Level at the delay after clicks with no own click there"""
import pandas as pd,numpy as np,soundfile as sf
from scipy import signal
A=pd.read_pickle('../cache/count/all_echo.pkl');A['has_echo']=(A.echo|A.echo2)&(A.delay>45);O=[]   # run after summary.py, before final_table.py
for r in A[A.has_echo].itertuples():
    i=sf.info(r.path);fs=i.samplerate;t=np.array(r.t);s=max(0,t[0]-2);x,_=sf.read(r.path,start=int(s*fs),stop=int(min(i.duration,t[-1]+2.5)*fs),dtype='float32',always_2d=True)
    y=signal.sosfilt(signal.butter(4,[2000,min(20000,.45*fs)],'band',fs=fs,output='sos'),x[:,0]);h=fs//1000;m=len(y)//h;e=np.abs(y[:m*h]).reshape(m,h).max(1);d=20*np.log10(e/np.median(e)+1e-9)
    D=(t[None]-t[:,None])*1e3;own=(np.abs(D-r.delay)<=15).any(1);L=[]
    for u,o in zip(t,own):
        k=int((u-s)*1e3+r.delay)
        if not o and k+6<m:L.append(d[max(0,k-5):k+6].max())
    O.append((r.id,r.file,len(t),r.delay,int(own.sum()),len(L),round(float(np.median(L)),1) if L else np.nan,round(float(d[max(0,int((t[-1]-s)*1e3+r.delay)-5):int((t[-1]-s)*1e3+r.delay)+6].max()),1) if (t[-1]-s)*1e3+r.delay+6<m else np.nan))
O=pd.DataFrame(O,columns='id file clicks delay own free free_db last_db'.split());O['own_click']=(O.own>0)&~(O.free_db>=6);O.to_csv('own_click.csv',index=False);print(O.drop(columns='id').to_string())
