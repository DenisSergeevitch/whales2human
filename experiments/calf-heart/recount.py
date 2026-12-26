"""The same rule counted again by other means, no code shared with heart.py.
Differences: the rate is changed by linear steps on the clock and not by a polyphase filter; the band is cut in the Fourier domain; the envelope is smoothed by a Gaussian; the surface is a running minimum;
self-likeness is Pearson's r between the window and itself moved by a lag; chance is made by dealing pieces of 1 to 3 s with another generator.
usage: recount.py FOLDER TAG"""
import sys,pathlib,numpy as np
from scipy.ndimage import gaussian_filter1d,uniform_filter1d,percentile_filter
folder,tag=sys.argv[1:3]; rng=np.random.default_rng(7); HZ=20
def series(f):
    with np.load(f) as z: raw=z['x'].astype(np.int32)&0xffff; clock=z['t'][:,0]
    raw=raw.reshape(len(raw)*10,8); step=np.median(np.diff(clock))/120; hz=1/step
    acc=raw[:,2:5]-32768.; size=np.sqrt((acc*acc).sum(1)); one=np.median(size); pr=raw[:,0].astype(float); wrong=(size<.4*one)|(size>1.6*one)|(np.abs(pr-np.median(pr))>4000); wrong=uniform_filter1d(wrong.astype(float),5)>0; good=np.where(~wrong)[0]; every=np.arange(len(pr))
    acc=np.stack([np.interp(every,good,acc[good,c]) for c in range(3)])/one; pr=np.interp(every,good,pr[good]); n=len(pr); power=np.zeros(n); fr=np.fft.rfftfreq(n,step); keep=1/(1+(3/np.maximum(fr,1e-9))**12)/(1+(fr/12)**12)
    for c in range(3): power+=np.fft.irfft(np.fft.rfft(acc[c]-acc[c].mean())*np.sqrt(keep),n)**2
    grid=np.arange(0,n*step-.05,1/HZ); at=np.arange(n)*step; env=np.interp(grid,at,uniform_filter1d(power,max(1,round(hz/HZ)))); env=gaussian_filter1d(np.log(env+1e-12),1.1)
    press=np.interp(grid,at,gaussian_filter1d(pr,.4*hz)); sec=press[::HZ]; top=np.interp(grid,np.arange(len(sec)),percentile_filter(sec,5,size=1200,mode='nearest')); return env,press-top
def alike(w): 
    lo,hi=np.quantile(w,[.02,.95]); w=np.clip(w,lo,hi); t=np.arange(len(w)); w=w-np.polyval(np.polyfit(t,w,1),t); return np.array([np.corrcoef(w[:-k],w[k:])[0,1] if k else 1. for k in range(0,101)])
def verdict(w):
    c=alike(w); P=[k for k in range(16,100) if c[k]>=c[k-1] and c[k]>c[k+1]]
    if not P: return 0,None
    top=max(c[k] for k in P); 
    if top<=0: return 0,None
    k=next(k for k in P if c[k]>=.7*top); return c[k],k/HZ
def yes(v): return v[0]>=.30 and v[1] is not None and 1.3<=v[1]<=4.0
S=[(f.stem,)+series(f) for f in sorted(pathlib.Path(folder).glob(tag+'*.npz'))]; calm=[uniform_filter1d(e,100) for _,e,_ in S]; below=[d>12 for _,_,d in S]; floor=np.quantile(np.concatenate([c[b] for c,b in zip(calm,below)]),.02); W=[]
for (name,e,d),c,b in zip(S,calm,below):
    run=0; good=b&(c<floor+1.2)
    for i,g in enumerate(good):
        run=run+1 if g else 0
        if run==600: W.append(e[i-599:i+1]); run=0
V=[verdict(w) for w in W]; per=np.array([v[1] for v in V if yes(v)])
def dealt(w):
    cut=np.cumsum(rng.uniform(20,60,40).astype(int)); part=np.split(w,cut[cut<len(w)]); return np.concatenate([part[j] for j in rng.permutation(len(part))])
if len(W)==0: print(tag,'no window'); raise SystemExit
chance=[sum(yes(verdict(dealt(w))) for w in W) for _ in range(199)]
print(tag,'windows',len(W),'beating',len(per),'dealt mean %.2f most %d'%(np.mean(chance),max(chance)),'period quartiles',np.round(np.quantile(per,[.25,.5,.75]),2) if len(per) else '','a minute %.1f'%(60/np.median(per)) if len(per) else '')
