"""Predict the withheld sensor from the other three, at two exact mirror directions."""
from collections import defaultdict
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path
import sys

import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt

sys.path.insert(0, str(Path(__file__).resolve().parent))
from roster import verified

RATE = 16000
SENSORS = np.array([[0,0,.504], [.487,0,0], [0,0,0], [0,.488,0]])
FILTER = butter(4, (2000,7600), fs=RATE, btype="bandpass", output="sos")


def direction(bearing, height):
    t, a, b, j = np.deg2rad([1.7, 125, bearing-90, height])
    up = np.array([np.sin(t)*np.cos(a), np.sin(t)*np.sin(a), np.cos(t)])
    e = np.cross(up, [1,0,0])
    e /= np.linalg.norm(e)
    return np.cos(j)*(np.cos(b)*e + np.sin(b)*np.cross(up,e)) + np.sin(j)*up


def offsets(u, k):
    tri = [v for v in range(4) if v != k]
    a,b,c = SENSORS[tri]
    normal = np.cross(b-a, c-a)
    normal /= np.linalg.norm(normal)
    w = u - 2*np.dot(u,normal)*normal
    delay = -(RATE/1500)*(SENSORS-(a+b+c)/3) @ np.stack((u,w),axis=1)
    assert abs(np.linalg.norm(w)-1) < 1e-12
    assert np.max(abs(delay[tri,0]-delay[tri,1])) < 1e-12
    return tri, delay


def read(path, group):
    seconds = {p.time//RATE + i for p in group for i in (-1,0,1)}
    buffers = {}
    with sf.SoundFile(path) as f:
        assert f.samplerate == RATE and f.channels == 4 and f.format == "FLAC"
        assert min(seconds) >= 0 and (max(seconds)+1)*RATE <= f.frames
        state = np.zeros((len(FILTER),2,4))
        for first in range(0, max(seconds)+1, 10):
            x = f.read(10*RATE, dtype="int32").astype(float) / 2**31
            y, state = sosfilt(FILTER,x,axis=0,zi=state)
            for second in seconds.intersection(range(first, first+10)):
                start = (second-first)*RATE
                buffers[second] = (x[start:start+RATE].copy(), y[start:start+RATE].copy())
    return buffers


def dot(a,b):
    scale = np.linalg.norm(a)*np.linalg.norm(b)
    return float(a@b)/scale if scale else float("nan")


def winner(a,b):
    if not (np.isfinite(a) and np.isfinite(b)):
        return 0
    left, right = a*a, b*b
    if left >= .25 and left-right >= .10:
        return 1
    if right >= .25 and right-left >= .10:
        return -1
    return 0


@dataclass(frozen=True)
class Reading:
    peak: int
    lag: float
    a: float
    b: float
    earlier: int
    vote: int
    later: int
    signed: int


def evaluate(x, y, origin, q, tri, k, delays, fixed=None):
    # Work in a three-second buffer, retaining the same absolute sample zero.
    mid = q - origin
    second = (q//RATE)*RATE-origin
    assert 275 <= mid < len(x)-275 and 0 <= second <= len(x)-RATE
    background = y[second:second+RATE,tri]
    noise = np.median((background**2).reshape(-1,8,3).mean(axis=(1,2)))
    grid = np.arange(mid-240-16, mid+240+24)
    def shifted(channel, delay):
        d = int(np.floor(delay))
        r = delay-d
        return (1-r)*y[grid+d,channel] + r*y[grid+d+1,channel]

    kept = np.stack([shifted(i,delays[i,0]) for i in tri],axis=1)
    trace = kept.sum(axis=1)
    energy = np.convolve(trace**2/3, np.ones(8)/8, mode="valid")[12:12+481]
    which = int(np.argmax(energy)) if fixed is None else fixed-q+240
    assert 0 <= which <= 480
    i = mid-240+which
    power_ok = noise>0 and energy[which]>=4*noise and np.max(abs(x[i-32:i+32]))<.999
    held = [shifted(k,d) for d in delays[k]]
    votes = []
    for d in (-1,0,1):
        window = slice(which+4+d,which+36+d)
        face = kept[window].T
        good = power_ok and all(dot(u,v)>=.35 for u,v in combinations(face,2))
        a,b = [dot(trace[window], z[window]) for z in held]
        votes.append(winner(a,b) if good else 0)
        if d==0:
            nominal = a,b
            signed = winner(max(a,0.),max(b,0.)) if good else 0
    return Reading(origin+i, abs(delays[k,0]-delays[k,1]), *nominal, *votes, signed)


def analyze(tables, audio):
    results = defaultdict(dict)
    for name, group in sorted(verified(tables,audio).items()):
        if not group:
            continue
        buffers = read(audio/name,group)
        for p in group:
            sec = p.time//RATE
            x,y = (np.concatenate([buffers[s][i] for s in (sec-1,sec,sec+1)]) for i in (0,1))
            u = direction(p.bearing,p.height)
            for k in range(4):
                tri, delays = offsets(u,k)
                for shift in ((0,) if p.kind=="visible" else (0,-1920,1920)):
                    results[p][k,shift] = evaluate(x,y,(sec-1)*RATE,p.time+shift,tri,k,delays)
    return dict(sorted(results.items(),key=lambda item:item[0].index))


if __name__ == "__main__":
    from summary import report
    report(analyze(*map(Path,sys.argv[1:])),direction)
