"""Review two supplied four-mark histories on one channel, in 96 kHz samples."""
import argparse
import json
import numpy as np
from scipy import signal, ndimage
import soundfile as sf

FS = 96000


def load(path,start=0,end=None):
    with sf.SoundFile(path) as f:
        rate = f.samplerate
        if rate < 50000:
            raise ValueError('Need more than 48 kHz audio')
        f.seek(start*rate)
        raw = f.read(-1 if end is None else (end-start)*rate,always_2d=True)[:,0].copy()
    x = signal.resample_poly(raw,FS,rate)
    filt = signal.butter(4,[3500,24000],fs=FS,btype='bandpass',output='sos')
    v = signal.sosfilt(filt,x)
    q = FS//4
    power = np.maximum(ndimage.uniform_filter1d(v*v,19),1e-20)
    base = np.r_[np.inf,np.median(power[:len(v)//q*q].reshape(-1,q),axis=1)]
    idx = np.flatnonzero(power==ndimage.maximum_filter1d(power,385))
    idx = idx[(idx>=2880)&(idx<len(v)-2880)]
    peaks = idx[power[idx]>=18*base[idx//q]]
    return x,peaks+start*FS


def spectra(x,idx):
    v = x[idx[:,None]+np.arange(-384,384)]
    v -= v.mean(1,keepdims=True)
    power = abs(np.fft.rfft(v*np.hanning(768),1024,axis=1))**2
    hz = np.fft.rfftfreq(1024,1/FS)
    edges = np.linspace(3500,24000,13)
    z = np.stack([10*np.log10(power[:,(hz>=l)&(hz<h)].mean(1)+1e-12)
                  for l,h in zip(edges,edges[1:])],axis=1)
    return z-z.mean(1,keepdims=True)


def options(audio,start,hist):
    x,peaks = audio
    issue = hist[0,-1]+4800
    for marks in hist:
        gaps = np.diff(marks)
        typical = np.median(gaps)
        tol = max(2880,2*np.median(abs(gaps-typical)))
        forecast = marks[-1]+typical
        candidates = peaks[(peaks>issue)&(peaks<=marks[-1]+144000)&(abs(peaks-forecast)<=tol)]
        v = spectra(x,np.r_[marks,candidates]-start*FS)
        center = np.median(v[:4],axis=0)
        dist = np.linalg.norm(v-center,axis=1)
        radius = 2*np.median(dist[:4])
        yield sorted((int(abs(p-forecast)),int(p),bool(d<=radius)) for p,d in zip(candidates,dist[4:]))


def select(groups,joint=True,remove=None):
    picks = [next(((p,e) for e,p,ok in g if (ok or not joint) and
                   (remove is None or abs(p-remove)>96)),None) for g in groups]
    if all(picks) and picks[0][0]==picks[1][0]:
        return [None,None]
    return picks


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file')
    for key in ('a','b'):
        parser.add_argument('--'+key,type=float,nargs=4,required=True,help='seconds, A ends later')
    args = parser.parse_args()
    h = np.rint(np.array([args.a,args.b])*FS).astype(int)
    gaps = np.diff(h,axis=1)
    if (h.min()<384 or not 4800<=h[0,-1]-h[1,-1]<=48000 or gaps.min()<28800
            or gaps.max()>134400 or np.any(2*gaps.max(1)>3*gaps.min(1))):
        parser.error('Expected two regular #443 histories with A ending 50–500 ms later')
    start = max(0,int(h.min()//FS)-1)
    audio = load(args.file,start,int(h.max()//FS)+3)
    if len(audio[0])+start*FS<h.max()+144000+2880:
        parser.error('Incomplete search window')
    picks = select(list(options(audio,start,h)))
    print(json.dumps(dict(zip(('A','B'),[{'review_seconds':p[0]/FS if p else None,
                            'identity':None} for p in picks]))))
