"""Reused stereo cuts, mixture construction, waveform-only picker and scorer."""
import csv
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import numpy as np
from scipy.io.wavfile import read
from scipy.ndimage import uniform_filter1d
from scipy.signal import find_peaks

HANN = np.hanning(384)[:,None]
MANIFEST = '8b603dbe7e3c7debd6acd6f8a047ba6da3f2b6a35df81c95e58bd1e2d7a18b04'


def load(folder):
    root = Path(folder)
    wavs = sorted(root.glob('*.wav'))
    paths = wavs + sorted(root.glob('*_selections.txt'))
    manifest = ''.join(f'{sha256(p.read_bytes()).hexdigest()}  {p.name}\n' for p in paths)
    if sha256(manifest.encode()).hexdigest() != MANIFEST:
        raise ValueError('Expected the pinned twenty WAVs and selections')
    clips = {}
    for p in wavs:
        fs, x = read(p)
        if fs != 48000 or x.shape[1:] != (2,):
            continue
        with (root/(p.stem+'_selections.txt')).open() as f:
            t = sorted(round(fs*(float(r['End Time (s)'])-.010))
                       for r in csv.DictReader(f,delimiter='\t'))
        if len(t)<2 or t[0]<192 or t[-1]+192>len(x) or min(np.diff(t))<384:
            continue
        patches = np.stack([x[j-192:j+192]*HANN for j in t])
        scale = np.linalg.norm(patches,axis=(1,2))
        if min(scale)>0:
            clips[p.stem] = np.array(t)-t[0], patches/scale[:,None,None]
    return clips


def mix(a, b, offset, gain=1., mono=False):
    times = [a[0]+4800,b[0]+4800+offset]
    x = np.zeros((int(max(t[-1] for t in times))+4800,2))
    templates = np.stack([a[1][0],b[1][0]])
    for ts, (_,patches), weight in zip(times,(a,b),(1.,gain)):
        for j,p in zip(ts,patches):
            x[j-192:j+192] += weight*p
    if mono:
        x[:,1] = x[:,0]
        templates[:,:,1] = templates[:,:,0]
    return x,templates,times


def unit(x):
    n = np.linalg.norm(x, axis=-1, keepdims=True)
    return x/np.where(n>0,n,1.)


def feature(patches):
    f = np.fft.rfft(patches,axis=1)[:,16:129,:]
    return unit(f),unit(np.linalg.norm(f,axis=2))


def detect(audio, templates):
    power = uniform_filter1d(np.mean(audio**2,axis=1),24,mode='nearest')
    threshold = max(15*np.median(power),.01*power.max())
    peaks, _ = find_peaks(power,height=threshold,distance=864)
    picks = []
    for p in peaks:
        if 192<=p<=len(audio)-192:
            w = audio[p-192:p+192]*HANN
            if np.linalg.norm(w)>0:
                picks.append((int(p),w/np.linalg.norm(w)))
    if not picks:
        return [],[],[]
    tx,tm = feature(templates)
    x,m = feature(np.stack([p for _,p in picks]))
    corr = np.sum(x[:,None]*tx.conj(),axis=3)
    spatial = np.mean(abs(corr)**2,axis=2)
    # Identical channels have no stereo contrast. Avoid floating tie breaks.
    if np.array_equal(templates[:,:,0],templates[:,:,1]) and np.array_equal(audio[:,0],audio[:,1]):
        spatial[:] = 0.
    distance = np.linalg.norm(m[:,None]-tm,axis=2)
    return [p for p,_ in picks], spatial.argmax(1).tolist(), distance.argmin(1).tolist()


def spans(peaks, labels):
    groups = [[t for t,j in zip(peaks,labels) if j==i] for i in range(2)]
    return [(g[0],g[-1]) if len(g)>=2 else None for g in groups]


def hits(pred, times):
    return [s is not None and max(abs(s[0]-t[0]),abs(s[1]-t[-1]))<=240
            for s,t in zip(pred,times)]


def match(peaks, times):
    expected = sorted(np.concatenate(times))
    i = count = 0
    for t in peaks:
        while i<len(expected) and expected[i]<t-240:
            i+=1
        if i<len(expected) and expected[i]<=t+240:
            count+=1
            i+=1
    return count
