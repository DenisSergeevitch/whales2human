"""Leave a recording block out when fitting the tag's lateral response."""
from collections import Counter, defaultdict
import csv
from decimal import Decimal
from hashlib import sha256
from itertools import product
from pathlib import Path
import sys
from typing import NamedTuple

import numpy as np
from scipy.io import loadmat, wavfile
from scipy.signal import butter, sosfiltfilt

FS = 120000
MANIFEST = "1511145cda657fe198c5b96239d6ff5cba6b3770441ed182686dc362dab8f383"
MOTION = "3d3e087e4a81676b1d643f9f92687da0fd6879458521642f6cadafb7111f8861"
BAND = butter(4, (2000,45000), btype="bandpass", fs=FS, output="sos")
# Integer lags in 1/32-sample ticks, restricted to +/- 40 microseconds.
LIMIT = 40*FS*32//1000000
TICKS = np.arange(-LIMIT,LIMIT+1)


class Call(NamedTuple):
    line: int
    rec: str
    role: int
    start: Decimal
    count: int
    lag: float
    rotation: float
    level: float


def verify(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError("Input mismatch: "+path.name)


def frame(a,m):
    def unit(x):
        length = np.linalg.norm(x)
        if not (np.isfinite(length) and length>0):
            raise ValueError("degenerate sensor frame")
        return x/length
    u,v = unit(a),unit(np.cross(a,m))
    return np.column_stack([u,v,np.cross(u,v)])


def delay(segment):
    left,right = segment.T * np.hanning(120)
    x,y = np.fft.rfft([left,right],n=240)
    corr = np.fft.irfft(x.conj()*y,n=240*32)[TICKS]*32
    peak = np.argmax(corr)
    norm = np.linalg.norm(left)*np.linalg.norm(right)
    if peak==0 or peak==2*LIMIT or norm==0 or corr[peak]<.70*norm:
        return None
    return TICKS[peak]*1e6/(32*FS)


def timings(r):
    t = [float(r["TsTo"])]
    for k in range(1,min(41,int(float(r["nClicks"])))):
        gap = float(r[f"ICI{k}"] or 0)
        if not gap>0:
            break
        t.append(t[-1]+gap)
    return t


def extract(path, row, times, others, audit):
    hz,pcm = wavfile.read(path)
    if hz!=FS or pcm.dtype!=np.int16 or pcm.shape[1]!=2:
        raise ValueError(path.name)
    if abs(len(pcm)-FS*(1+float(row["Duration"])))>2.5:
        raise ValueError("Wrong join: "+path.name)
    raw = pcm/32768.
    y = sosfiltfilt(BAND,raw,axis=0)
    floor = np.median(abs(y),axis=0)
    envelope = abs(y).sum(axis=1)
    accepted = []
    for t in times:
        audit["marks"]+=1
        k = round(FS*(t-times[0]+.5))
        if k-240<1200 or k+241>len(y)-1200:
            audit["edge"]+=1
            continue
        if np.any((others>=t-.003)&(others<t+.003)):
            audit["collision"]+=1
            continue
        p = k-240+np.argmax(envelope[k-240:k+241])
        if abs(raw[p-60:p+61]).max()>=.999:
            audit["clipping"]+=1
            continue
        if np.any(abs(y[p-3:p+4]).max(axis=0)<=10*floor):
            audit["weak"]+=1
            continue
        dt = delay(y[p-60:p+60])
        if dt is None:
            audit["correlation"]+=1
            continue
        audit["accepted"]+=1
        accepted.append((dt,envelope[p]))
    return accepted


def measure(root,manifest):
    verify(manifest,MANIFEST)
    for entry in manifest.read_text().splitlines():
        digest,filename = entry.split()
        verify(root/filename,digest)
    file = root/"S06/sw15_061bprh10.mat"
    verify(file,MOTION)
    motion = loadmat(file,variable_names=["A","M","Aw","Mw","fs"])
    if motion["fs"].item()!=10:
        raise ValueError("motion rate")
    with (root/"S19A/dswp-2014-2016-retagged-maor-2025.csv").open() as f:
        rows = {i:r for i,r in enumerate(csv.DictReader(f),2) if r["Tag"]=="sw061b"}
    times = {i:timings(r) for i,r in rows.items()}
    marks = np.array([(i,t) for i in rows for t in times[i]])
    recs = list(dict.fromkeys(rows[i]["REC"] for i in range(2,220)))
    order = sorted(range(2,220),key=lambda i:(recs.index(rows[i]["REC"]),
                                             int(rows[i]["Whale"]),i))
    clips = [c for c in range(1204,1423) if c!=1390]
    audit, excluded = Counter(),Counter()
    calls = []
    for i,c in zip(order,clips,strict=True):
        row = rows[i]
        if times[i][0]<60 or times[i][-1]>26678:
            excluded["outside"]+=1
            continue
        others = marks[marks[:,0]!=i,1]
        values = extract(root/f"S07/{c}.wav",row,times[i],others,audit)
        if len(values)<3:
            excluded["under three marks"]+=1
            continue
        start = Decimal(row["TsTo"])
        k = int(10*start)
        try:
            tag = frame(motion["A"][k],motion["M"][k])
            body = frame(motion["Aw"][k],motion["Mw"][k])
        except ValueError:
            excluded["frame"]+=1
            continue
        if row["Focal"] not in ("0.0","1.0"):
            excluded["unknown role"]+=1
            continue
        lag,level = np.median(values,axis=0)
        calls.append(Call(i,row["REC"],int(float(row["Focal"])),start,len(values),
                          lag,(body@tag.T)[0,1],level))
    print("clicks",dict(sorted(audit.items())))
    print("joined",len(order),"measured",len(calls),"excluded",dict(excluded))
    return recs,calls


def fit(recs,groups,held):
    points = []
    for rec in recs:
        if rec==held:
            continue
        focal = [(c.rotation,c.lag) for c in groups[rec] if c.role]
        if len(focal)>=5:
            points.append(np.median(focal,axis=0))
    if len(points)<3:
        return None
    x,y = np.array(points).T
    dx = x-x.mean()
    if dx@dx==0:
        return None
    slope = dx@(y-y.mean())/(dx@dx)
    return len(points),y.mean()-slope*x.mean(),slope,np.median(y)


def pairs(recs,calls):
    grouped = defaultdict(list)
    for c in calls:
        grouped[c.rec].append(c)
    data = {}
    for rec in recs:
        model = fit(recs,grouped,rec)
        positives = [c for c in grouped[rec] if c.role]
        negatives = [c for c in grouped[rec] if not c.role]
        nearby = [(a,b) for a,b in product(positives,negatives) if abs(a.start-b.start)<=1]
        distant = len(positives)*len(negatives)-len(nearby)
        if model is None:
            print(rec,"no fit, skipped pairs",len(nearby),"outside 1s",distant)
            continue
        n,b0,b1,fixed = model
        print(rec,"train",n,"intercept/slope/fixed",
              f"{b0:.4f} {b1:.4f} {fixed:.4f}","focal/other",len(positives),len(negatives),
              "outside 1s",distant,"near",len(nearby),
              "within 4us",sum(abs(a.lag-b.lag)<=4 for a,b in nearby))
        def costs(c):
            return np.array([abs(c.lag-(b0+b1*c.rotation)),abs(c.lag-fixed),-c.level])
        data[rec] = []
        for a,b in sorted(nearby,key=lambda p:(abs(p[0].start-p[1].start),p[0].line,p[1].line)):
            diff = costs(b)-costs(a)
            data[rec].append((a,b,(np.sign(diff)+1)/2))
    return data


def fmt(values):
    return " ".join(f"{x:.4f}" for x in values)


def show(data,separated,disjoint):
    print("require >4us",separated,"disjoint",disjoint,"order rotation fixed level")
    blocks,pooled = {},[]
    for rec,options in data.items():
        used,scores = set(),[]
        for a,b,points in options:
            if separated and abs(a.lag-b.lag)<=4:
                continue
            if disjoint and (a.line in used or b.line in used):
                continue
            used.update([a.line,b.line])
            scores.append(points)
            if separated and not disjoint and min(points)<1:
                print("miss/tie lines",a.line,b.line,"credit",fmt(points))
        if scores:
            pooled.extend(scores)
            blocks[rec] = np.mean(scores,axis=0)
            print(rec,"pairs",len(scores),"credit",fmt(np.sum(scores,axis=0)))
        else:
            print(rec,"pairs 0")
    if not blocks:
        print("no pairs")
        return
    print("pooled n",len(pooled),"credit",fmt(np.sum(pooled,axis=0)),
          "mean",fmt(np.mean(pooled,axis=0)))
    print("equal REC n",len(blocks),"mean",fmt(np.mean(list(blocks.values()),axis=0)))
    if len(blocks)>1:
        for rec in blocks:
            print("omit",rec,fmt(np.mean([v for k,v in blocks.items() if k!=rec],axis=0)))


if __name__=="__main__":
    data = pairs(*measure(Path(sys.argv[1]),Path(sys.argv[2])))
    for separated in (True,False):
        for disjoint in (False,True):
            show(data,separated,disjoint)
