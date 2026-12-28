"""Own measure of the sound after a click. energy.py SET PART PARTS -> energy-SET-PART.npz + .json
Per train: energy E(t) from -700 to +900 ms, every 0.5 ms, summed over four hydrophones in 2 ms, median and mean over clicks, odd and even clicks apart.
Matched filter: each click's following sound correlated with the mean click of its train (all four hydrophones, each with its own mean click), squared envelope, median over clicks."""
import sys, json, pathlib, numpy as np, soundfile as sf
from scipy.signal import butter, sosfiltfilt, hilbert
from scipy.fft import rfft, irfft, next_fast_len
FS=16000; S=pathlib.Path(__import__('os').environ['TICKS']); T=S/'third'
SOS=butter(4,[1500,7600],'band',fs=FS,output='sos'); A,B=int(.7*FS),int(.9*FS); STEP=8
def sound(r): return sosfiltfilt(SOS,sf.read(S/f"sound/{r['recorder']}.{r['recording']}.flac",dtype='float32',always_2d=True)[0].T,axis=1).astype('f4')
def align(y,k,back=80,on=200,slack=60):
    """Shift every click to where all four hydrophones together fit the mean click best; the mean starts from the click with the greatest sum of likenesses"""
    w=np.stack([y[:,i-back-slack:i+on+slack] for i in k]); w/=np.sqrt((w**2).sum((1,2),keepdims=True)); n=next_fast_len(w.shape[2]+back+on); F=rfft(w,n,axis=2)
    first=w[:,:,slack:slack+back+on]; m=first[np.argmax((w[:,:,slack:slack+back+16]**2).sum((1,2)))]
    for _ in range(6):
        c=irfft((F*np.conj(rfft(m,n,axis=1))[None]).sum(1),n,axis=1)[:,:2*slack+1]; s=c.argmax(1); new=np.stack([v[:,a:a+back+on] for v,a in zip(w,s)]).mean(0); m=new/np.sqrt((new**2).sum())
    return k+s-slack, m, c.max(1)
def one(r,t,y):
    n=y.shape[1]; k=np.round(t*FS).astype(int); k=k[(k>A+200)&(k<n-B-400)]
    if len(k)<15: return None
    k,m,like=align(y,k)
    e=np.abs(hilbert(m,axis=1))**2; peak=int(e.sum(0).argmax())-80                       # zero is the loudest point of the mean click
    k=k+peak; cs=np.cumsum(np.pad((y.astype('f8')**2).mean(0),(17,16)))                     # 2 ms sums
    p=(cs[32:]-cs[:-32])/32; at=np.arange(-A,B,STEP); E=np.maximum(p[k[:,None]+at[None]],0)
    # matched filter
    m=m[:,max(80+peak-24,0):80+peak+136]; off=min(80+peak,24); L=A+B+400; nf=next_fast_len(L+400); M=np.conj(rfft(m,nf,axis=1)); Q=np.empty((len(k),len(at)),'f4'); f=np.fft.rfftfreq(nf)
    H=np.ones(nf//2+1)*2; H[0]=1
    for i,q in enumerate(k):
        X=(rfft(y[:,q-A-off:q-A-off+L],nf,axis=1)*M).sum(0); z=np.zeros(nf,complex); z[:nf//2+1]=X*H; z=np.abs(np.fft.ifft(z))**2; Q[i]=z[at+A]
    g=lambda Z:(np.median(Z,0),Z.mean(0),np.median(Z[::2],0),np.median(Z[1::2],0))
    return dict(E=np.array(g(E),'f8'),Q=np.array(g(Q),'f8'),m=m,like=float(np.median(like)),n=len(k),k=k)
def main(which,part,parts):
    rows=[]
    for n in ('VAC2018-510','VAC2019-510'):
        for i,r in enumerate(json.load(open(T/f'trains-{n}.json'))):
            s={x[0] for x in r['sets'] if x[1]!='usual'}; u=any(x[1]=='usual' for x in r['sets'])
            kind='fresh' if 'fresh' in s else 'old' if s else 'usual' if u else 'other'
            if kind==which: rows.append(dict(r,i=i,kind=kind))
    recs=sorted({(r['recorder'],r['recording']) for r in rows})[part::parts]; out,E,Q,M=[],[],[],[]
    z={n:np.load(T/f'trains-{n}.npz') for n in ('VAC2018-510','VAC2019-510')}
    for c in recs:
        x=[r for r in rows if (r['recorder'],r['recording'])==c]; y=sound(x[0])
        for r in x:
            d=one(r,z[r['recorder']][f"t{r['i']}"],y)
            if d is None: print('too few',c); continue
            out.append(dict(r,n=d['n'],like=d['like'],k=d['k'].tolist())); E.append(d['E']); Q.append(d['Q']); q=np.zeros((4,160)); q[:,:d['m'].shape[1]]=d['m']; M.append(q)
    json.dump(out,open(T/f'energy-{which}-{part}.json','w')); np.savez(T/f'energy-{which}-{part}.npz',E=E,Q=Q,M=M); print(which,part,len(out))
if __name__=='__main__': main(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]))
