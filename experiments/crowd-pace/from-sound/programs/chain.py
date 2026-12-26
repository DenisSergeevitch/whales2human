"""The author's own finder (lander.detect, lander.usable, far.tracks, pace.one of experiments/adeon, unchanged) on a sound array instead of a download. No network needed."""
import os,sys
os.environ.setdefault('OMP_NUM_THREADS','1'); os.environ.setdefault('NUMBA_NUM_THREADS','1'); os.environ.setdefault('OPENBLAS_NUM_THREADS','1'); os.environ.setdefault('VECLIB_MAXIMUM_THREADS','1')
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'src'))
import numpy as np, soundfile as sf
import lander,far,pace
def sound(path):
    with sf.SoundFile(path) as f:
        assert f.samplerate==lander.FS and f.channels==4
        return f.read(-1,dtype='float32').T
def clicks(x):
    """as scan.detect for a four-channel file, without the download"""
    silent,nf=lander.quiet(x,lander.SOS); d=np.zeros((0,10))
    if not silent: d,nf=lander.detect(x,sos=lander.SOS); d=lander.usable(d)
    return d.astype('f4'),(10*np.log10(nf+1e-20)).astype('f4')
def save(path,d,noise): np.savez(path,d=d,noise=noise)
def whales(path,cal,site='ble'):
    """path: npz named RECORDER.STAMP.npz. Rows as pace.table writes them: recording, day, hour, whale, start, end, bearing, pace, steady, early, late, snr, noise"""
    from pathlib import Path
    path=Path(path); stem,w=far.one((path,cal))
    return pace.one((path,cal,site+stem.split('.')[1][:8],w)) if w else []
def uneven(t,m):
    """as dolphins.steps: median difference of one interval to the next, over the interval m; intervals within 30% of m, at least 10 pairs"""
    i=np.diff(t); ok=(i>0.7*m)&(i<1.3*m); j=ok[1:]&ok[:-1]
    return float(np.median(abs(np.diff(i))[j])/m) if j.sum()>=10 else float('nan')
def beam(d,cal):
    """directions as pace.one takes them"""
    d,u=lander.directions(d,cal,11.8); k=d[:,8]<pace.KHZ; d,u=d[k],u[k]
    return d,u,lander.azel(u,cal['up'])[0]
def found(d,noise,cal,name,box):
    """Whales of one table of clicks: the author's rows, and for each the times of the clicks that made it and of every click in its beam. box: a folder for the npz that pace.one reads"""
    p=os.path.join(box,name+'.npz'); save(p,d,noise)
    from pathlib import Path
    stem,w=far.one((Path(p),cal)); rows=pace.one((Path(p),cal,'ble'+name.split('.')[1][:8],w)) if w else []
    os.remove(p); out=[]
    if rows: e,u,az=beam(d,cal)
    for r in rows:
        x=w[r[3]]; t,s=pace.clicks(e,u,az,x)
        tt=e[:,0].astype(float); k=(tt>=x[0,0]-30)&(tt<=x[-1,0]+30); k[k]=abs(pace.turn(az[k]-np.interp(tt[k],x[:,0],x[:,1])))<pace.HALF
        i,_=pace.pace(t); out.append(dict(row=r,interval=float(np.median(i)),uneven=uneven(t,float(np.median(i))),clicks=t,all=np.sort(tt[k]),path=x))
    return out
