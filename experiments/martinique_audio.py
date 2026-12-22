"""Look for a calibrated excerpt without using the held clicks to choose its start."""
from pathlib import Path
import hashlib
import sys
import numpy as np
from scipy import signal, ndimage
import soundfile as sf
from .martinique import load


def peaks(path):
    x, rate = sf.read(path)
    assert x.shape[1]==2
    filt = signal.butter(4, [2000,15000], fs=rate, btype='bandpass', output='sos')
    data = signal.sosfilt(filt, x, axis=0)
    p = ndimage.uniform_filter1d(data**2, round(.0004*rate), axis=0)
    for ch in range(2):
        v = p[:,ch]
        maxima = ndimage.maximum_filter1d(v, 2*round(.010*rate)+1)
        ix = np.flatnonzero((v==maxima)&(v>=25*np.median(v)))
        yield np.rint(ix*1e6/rate).astype(int)


def support(idx, times, limit, lo, hi):
    # All integer ms clip start times for each pair within 3000 us.
    # Peak suppression ensures that an annotation cannot count twice.
    raw = idx[(idx>=lo-3000)&(idx<hi+3000)]
    offsets = times[:,None]-raw
    left = np.maximum((offsets-3000+999)//1000,(times[:,None]-hi)//1000+1)
    right = np.minimum((offsets+3000)//1000,(times[:,None]-lo)//1000)
    good = right>=left
    delta = np.zeros(limit+2,int)
    np.add.at(delta,np.clip(left[good],0,limit+1),1)
    np.add.at(delta,np.clip(right[good]+1,0,limit+1),-1)
    return np.cumsum(delta)[:-1]


def examine(g, channels, duration):
    t = np.array(g.time)
    end = int(duration*1e6)
    last = (g.seconds*10**6-end)//1000
    bounds = [(200000,5200000),(5500000,min(end,11000000))]
    fit = support(channels[0],t,last,*bounds[0])
    shift = int(fit.argmax())
    alt = int(np.argmax(np.where(abs(np.arange(len(fit))-shift)<11000,-1,fit)))
    values = []
    for lo,hi in bounds:
        markers = t[(t>=lo+shift*1000)&(t<hi+shift*1000)]
        values.append(len(markers))
        for pool in channels:
            values.append(sum(np.min(abs(pool-(m-shift*1000)),initial=10**9)<=3000 for m in markers))
    assert values[1]==fit[shift]
    control = int(support(channels[0],t,last,*bounds[1])[alt])
    return shift,*values,alt,control


def run(root):
    tracks = [g for g in load(root) if g.date in ('20240201','20240321')]
    table = {}
    manifest = Path(__file__).with_name('martinique.sha256')
    for line in manifest.read_text().splitlines():
        name, sha = line.split()
        path = root/name
        assert hashlib.sha256(path.read_bytes()).hexdigest()==sha
        clip = int(name[-7:-4])
        points = list(peaks(path))
        info = sf.info(path)
        print('clip',clip,info.samplerate,info.frames,*map(len,points))
        for g in tracks:
            table[g.row,clip] = examine(g,points,info.duration)
    for g in tracks:
        target = 5 if g.date=='20240201' else 8
        other = max(table[g.row,k][5] for k in range(1,11) if k not in (5,8))
        print('clock',g.row,target,*table[g.row,target],other)


if __name__ == '__main__':
    run(Path(sys.argv[1]))
