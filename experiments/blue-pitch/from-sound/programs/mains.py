# The clock, tested with mains hum: power lines run at 60.00 Hz on average, so a wrong clock would move the hum.
# For every hour: spectra of 131 s pieces, each divided by the median of its surroundings (0.5 Hz to both sides), capped, averaged.
# For every year: mean of the hours; the place of the peak near 60 Hz (and 30, 12), with a bootstrap over hours.
import glob,os,sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np,pandas as pd
from scipy.ndimage import gaussian_filter1d
N=32768;FS=250.;f=np.fft.rfftfreq(N,1/FS);win=np.hanning(N)
BANDS={60:(56,64),30:(28,32),12:(11,13)}
def one(p):
    z=np.load(p);k=[q for q in z.files if z[q].ndim==1 and z[q].size>500000][0]
    x=z[k].astype(float);out={}
    P=[np.abs(np.fft.rfft((x[i:i+N]-x[i:i+N].mean())*win))**2 for i in range(0,len(x)-N+1,N//2)]
    if not P:return None
    P=np.array(P)
    for b,(lo,hi) in BANDS.items():
        m=np.flatnonzero((f>=lo-1)&(f<=hi+1));Q=P[:,m]
        w=132;L=np.array([[np.median(r[max(0,j-w//2):j+w//2+1]) for j in range(0,len(r),11)] for r in Q])
        base=np.array([np.interp(np.arange(Q.shape[1]),np.arange(0,Q.shape[1],11),l) for l in L])
        R=np.minimum(Q/np.maximum(base,1e-30),20);keep=(f[m]>=lo)&(f[m]<=hi);out[b]=R.mean(0)[keep]
    return os.path.basename(p),out
if __name__=='__main__':
    ps=sorted(glob.glob('data/sample/*.npz'))
    with ProcessPoolExecutor(4) as ex:r=[q for q in ex.map(one,ps,chunksize=8) if q]
    names=[a for a,_ in r];np.savez('data/mains.npz',names=names,**{f'b{b}':np.array([o[b] for _,o in r]) for b in BANDS})
    print(len(names),'hours')
