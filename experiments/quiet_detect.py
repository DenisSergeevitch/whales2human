"""Audio-only search for short coherent click trains in S62R. No XLS reads."""
import argparse
import csv
import hashlib
import math
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from statistics import median

import numpy as np
from scipy import ndimage, signal
from scipy.io import wavfile

FS = 96000
MS = 96
FILTER = signal.butter(4,[3000,24000],fs=FS,btype="bandpass",output="sos")


def files(root,suffix):
    manifest = Path(__file__).with_name("paired-opening.sha256")
    items = [(root/Path(p).name,h) for h,p in
             (s.split() for s in manifest.read_text().splitlines())
             if p.startswith("Remote/") and p.endswith(suffix)]
    assert len(items)==33 and len(set(p for p,_ in items))==33
    for path,h in items:
        with path.open("rb") as f:
            if hashlib.file_digest(f,"sha256").hexdigest()!=h:
                raise ValueError(path.name)
        yield path


def audio(path):
    fs,y = wavfile.read(path,mmap=True)
    assert fs==FS and y.dtype==np.int16
    return y if y.ndim==1 else y[:,0]


@dataclass(eq=False)
class Pulse:
    t: int
    db: float
    snr: float
    lag: float
    strength: float
    x: np.ndarray


def pulses(y):
    """Fixed boundaries on a single recorder. Use padding only for filtering."""
    events = []
    for left in range(0,len(y),6*FS):
        right = min(left+6*FS,len(y))
        a,b = max(0,left-FS//10),min(len(y),right+FS//10)
        z = signal.sosfiltfilt(FILTER,y[a:b])
        rms = np.sqrt(np.maximum(0,ndimage.uniform_filter1d(z*z,32)))
        # Local background in 100 ms tiles, smoothed over half a second.
        n = len(rms)//9600
        bg = np.median(rms[:n*9600].reshape(n,9600),axis=1)
        bg = np.maximum(1,ndimage.median_filter(bg,size=5,mode="nearest"))
        peaks = signal.find_peaks(rms,distance=2*MS,height=7*bg.min())[0]
        for k in peaks:
            if not left<=a+k<right or k<14*MS or k+8*MS>=len(z):
                continue
            noise = bg[min(k//9600,len(bg)-1)]
            if rms[k]<7*noise or np.max(rms[k-13*MS:k-2*MS])>1.4*rms[k]:
                continue
            # A positive recurrence in the first 5.5 ms, independently of cadence.
            v = z[k-60:k+528]
            ac = np.correlate(v,v,mode="full")[len(v)-1:]
            lag = 173+int(ac[173:500].argmax())
            strength = ac[lag]/ac[0]
            if strength<.08:
                continue
            events.append(Pulse(int(k+a),20*math.log10(rms[k]),20*math.log10(rms[k]/noise),
                          lag/MS,strength,z[k-72:k+120].copy()))
    return events


def similarity(a,b):
    u,v = a.x[16:-16],b.x
    den = np.sqrt((u@u)*np.convolve(v*v,np.ones(len(u)),mode="valid"))
    return float((np.correlate(v,u)/np.maximum(1e-12,den)).max())


def chains(events):
    """Connect on short waveform, repetition lag and level, never on labels."""
    edges = [[] for _ in events]
    before = [[] for _ in events]
    for i,p in enumerate(events):
        for j in range(i+1,len(events)):
            q = events[j]
            gap = (q.t-p.t)/FS
            if gap>.45:
                break
            if gap<.06 or abs(q.db-p.db)>9 or abs(q.lag-p.lag)>.19:
                continue
            sim = similarity(p,q)
            if sim>=.64:
                edges[i].append((j,sim))
                before[j].append(i)
    proposals = []
    for i,p in enumerate(events):
        ids,scores = [i],[]
        while len(ids)<=7:
            lag = median(events[k].lag for k in ids)
            level = median(events[k].db for k in ids)
            possible = [(sim-.8*(events[j].t-events[ids[-1]].t)/FS,j,sim)
                        for j,sim in edges[ids[-1]] if abs(events[j].lag-lag)<=.16
                        and abs(events[j].db-level)<=9]
            if not possible:
                break
            _,j,sim = max(possible)
            ids.append(j)
            scores.append(sim)
        if not 4<=len(ids)<=7:
            continue
        calls = [events[k] for k in ids]
        lag = median(c.lag for c in calls)
        level = median(c.db for c in calls)
        # Avoid pieces of long regular trains or arbitrary cuts of one click stream.
        if any(abs(events[k].lag-lag)<=.16 and abs(events[k].db-level)<=9 for k in before[i]):
            continue
        gaps = np.diff([p.t for p in calls])/FS
        if (sum(gaps)>2 or max(gaps)>4*min(gaps) or min(gaps)>.245
                or median(scores)<.72 or median(c.strength for c in calls)<.14):
            continue
        proposals.append((len(ids),median(scores),level,ids))
    used = set()
    result = []
    for n,quality,db,ids in sorted(proposals,reverse=True):
        if used.intersection(ids):
            continue
        used.update(ids)
        calls = [events[k] for k in ids]
        result.append(dict(times=np.array([p.t/FS for p in calls]),db=db,
                      ipi=median(p.lag for p in calls),snr=median(p.snr for p in calls),
                      corr=quality,strength=median(p.strength for p in calls)))
    return sorted(result,key=lambda v:v["times"][0])


def copies(a,b,tol=.003):
    """Most marks coincide up to a nearly constant shift."""
    diffs = np.sort((a[:,None]-b[None,:]).ravel())
    need = max(3,math.ceil(.75*min(len(a),len(b))))
    return bool(np.any(diffs[need-1:]-diffs[:1-need]<=tol))


def detect(y):
    events = pulses(y)
    possible = chains(events)
    retained = []
    for row in sorted(possible,key=lambda v:-v["db"]):
        if any(abs(row["times"][0]-other["times"][0])<=1.0
               and copies(row["times"],other["times"]) for other in retained):
            continue
        retained.append(row)
    return sorted(retained,key=lambda v:v["times"][0]),len(events),len(possible)


def main(root,out):
    counts = Counter()
    with out.open("w",newline="",encoding="utf8") as f:
        writer = csv.DictWriter(f,fieldnames=["rec","times","db","ipi","snr","corr","strength"])
        writer.writeheader()
        for path in files(root,".WAV"):
            y = audio(path)
            rows,n,k = detect(y)
            print(path.stem,len(y),n,k,len(rows),flush=True)
            counts.update(files=1,peaks=n,chains=k,retained=len(rows))
            for r in rows:
                r["times"] = " ".join(f"{x:.7f}" for x in r["times"])
                writer.writerow(dict(rec=path.stem,**r))
    print(counts)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root",type=Path)
    parser.add_argument("out",type=Path)
    args = parser.parse_args()
    main(args.root,args.out)
