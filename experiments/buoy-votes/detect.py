"""Coherent picks on a 3-side or 4-channel tetrahedron. See plan.md."""
from functools import lru_cache
import hashlib
from itertools import combinations

import numpy as np
from scipy.signal import butter, sosfilt

FS = 16000
N = 240 * FS
EDGE = .385
SPEED = 1468.
RADIUS = 2*np.sin(np.radians(3.))
XYZ = EDGE*np.array([[0.,0.,0.],[1.,0.,0.],[.5,np.sqrt(3)/2,0.],
                     [.5,np.sqrt(3)/6,np.sqrt(2/3)]])
BAND = butter(4,(2000.,7600.),'bandpass',fs=FS,output='sos')
FREQ = np.fft.rfftfreq(256,1./FS)
MASK = (FREQ>=2000)&(FREQ<=7600)
W = np.full(129,2/256.)
W[[0,-1]] = 1/256.
GRID = np.arange(-16,17)/16
TAPER = np.hanning(96)
LAGS = np.arange(-9,10)


def array(path,expected,positions=False):
    a = np.load(path,allow_pickle=False)
    shape,dtype = ((240,3),'<f8') if positions else ((N,),'<f4')
    if (a.shape!=shape or a.dtype.str!=dtype or not np.isfinite(a).all()
            or hashlib.sha256(a.tobytes()).hexdigest()!=expected):
        raise ValueError('Array integrity: '+path.name)
    return a


def peaks(power):
    """Centre i covers [i-4,i+4); suppress in chronological order."""
    stop = len(power)-72
    if stop < FS:
        return np.empty(0,dtype=int)
    noise = np.median(power.reshape(-1,FS//8,8).mean(axis=2),axis=1)
    p = np.convolve(power,np.ones(8)/8.,mode='valid')
    centre = p[FS-4:stop-3]
    candidates = np.flatnonzero((centre>=p[FS-5:stop-4]) & (centre>p[FS-3:stop-2]))+FS
    floor = noise[candidates//FS-1]
    mask = (floor>0)&(p[candidates-4]>15*floor)
    result = []
    prev = -128
    for i in candidates[mask]:
        if i-prev<128:
            continue
        prev = i
        if p[i-4]>10**1.18 * noise[i//FS-1]:
            result.append(i)
    return np.asarray(result,int)


@lru_cache(maxsize=2)
def design(n):
    i,j = np.array(list(combinations(range(n),2))).T
    model = -FS/SPEED*(XYZ[j]-XYZ[i])[:,:n-1]
    return i,j,model,np.linalg.pinv(model)


def pair_delays(x):
    """96-sample windows, channels by time. Return directions and a quality mask."""
    count,nch,_ = x.shape
    i,j,model,inv = design(nch)
    tapered = x*TAPER
    spec = np.fft.rfft(tapered,n=256)
    norms = np.linalg.norm(tapered,axis=2)
    passed = norms.min(axis=1)>0
    power = (abs(spec[:,:,MASK])**2).sum(axis=1)
    passed &= (power @ FREQ[MASK]) < (4600.*power.sum(axis=1))
    delays = np.empty((count,len(i)))
    idx = np.arange(count)
    base = 2j*np.pi*FREQ/FS
    interp = np.exp(base[:,None]*GRID)
    for col,(a,b) in enumerate(zip(i,j)):
        spectrum = spec[:,b]*np.conj(spec[:,a])
        coarse = LAGS[np.argmax(np.fft.irfft(spectrum,256)[:,LAGS%256],axis=1)]
        table = ((spectrum*W*np.exp(coarse[:,None]*base)) @ interp).real
        loc = table.argmax(axis=1)
        passed &= table[idx,loc]>.40*norms[:,a]*norms[:,b]
        middle = loc.clip(1,len(GRID)-2)
        before,at,after = [table[idx,middle+k] for k in (-1,0,1)]
        denom = before-2*at+after
        sub = np.divide(.5*(before-after),denom,out=np.zeros(count),where=denom!=0)
        delays[:,col] = coarse+GRID[middle]+np.clip(sub,-.5,.5)/16
    u = delays@inv.T
    length = np.linalg.norm(u,axis=1)
    rms = np.sqrt(np.mean((u@model.T-delays)**2,axis=1))
    passed &= (rms<.5)&(length<1.12)
    if nch==4:
        passed &= length>.88
    return u[:,:2],passed


def detect(raw):
    if raw.ndim!=2 or raw.shape[0] not in (3,4) or raw.shape[1]%FS:
        raise ValueError('Expected whole seconds on three or four channels')
    filtered = sosfilt(BAND,raw.astype(float,copy=False),axis=1)
    marks = peaks(np.einsum('ij,ij->j', filtered, filtered))
    accepted = []
    for first in range(0,len(marks),512):
        t = marks[first:first+512]
        safe = np.max(abs(raw[:,t[:,None]+np.arange(-32,32)]),axis=(0,2))<.999
        batch = filtered[:,t[:,None]+np.arange(-24,72)].transpose(1,0,2)
        xy,ok = pair_delays(batch)
        good = ok & safe
        accepted.extend(zip(t[good],*xy[good].T))
    return np.asarray(accepted,dtype=float).reshape(-1,3)


def one_device(folder,day,device,pins,four=False):
    load = lambda channel: array(folder/day/(device+'-'+channel+'.npy'),pins[day,device,channel])
    channels = ['A','B','C']+(['Top'] if four else [])
    return detect(np.stack([load(c) for c in channels]))
