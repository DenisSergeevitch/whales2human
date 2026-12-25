"""Check whether the two historical resemblances might follow a previous call."""
import csv
import hashlib
from collections import defaultdict, Counter
from datetime import datetime
from itertools import accumulate
from math import dist, log
from statistics import median, mean
from pathlib import Path
import sys
import numpy as np
from scipy import signal, ndimage
from scipy.io import wavfile

D, O = map(Path, sys.argv[1:])
E = Path(__file__).parent


def read(path):
    with path.open(encoding="utf-8-sig",newline="") as stream:
        return list(csv.DictReader(stream))


def write(name,data):
    with (O/name).open("w") as stream:
        w=csv.DictWriter(stream,fieldnames=list(dict.fromkeys(k for r in data for k in r)),
                         lineterminator="\n")
        w.writeheader()
        w.writerows(data)


H={r["codaNUM2018"]:r for r in read(D/"DominicaCodas.csv")[:4930]}
links=read(E/"borrow-links.csv")
epoch="2010-02-11"
names=["5562","6035","6058"]
credits=defaultdict(set)
for u,r in H.items():
    r["day"]=datetime.strptime(r["Date"],"%d/%m/%Y").date().isoformat()
    g=tuple(float(r[f"ICI{k}"]) for k in range(1,min(10,int(r["nClicks"]))))
    r["g"]=g
    if r["Unit"] and r["IDN"].isdigit() and len(r["IDN"])==4 and len(g)==4 and min(g)>0:
        credits[r["day"],g].add(r["IDN"])
        r["x"]=tuple(log(x/sum(g)) for x in g)
train={i:[r for r in H.values() if r["Unit"]=="U" and r["IDN"]==i and r["day"]<epoch
          and r["CodaType"]=="5R1" and credits[r["day"],r["g"]]=={i}] for i in names}
days=sorted({r["day"] for v in train.values() for r in v})
ids=[r["uid"] for r in links if r["key"]=="2" and r["role_available"]=="1"
     and H[r["uid"]]["CodaType"]=="5R1"]
assert len(ids)==41
print("earlier dates",{k:dict(Counter(r["day"] for r in v)) for k,v in train.items()})
scores=[]
for drop in ["base","median",*days]:
    f=median if drop=="median" else mean
    pool={i:[r["x"] for r in v if r["day"]!=drop] for i,v in train.items()}
    templates={i:tuple(map(f,zip(*q))) for i,q in pool.items()}
    for uid in ids:
        a=H[uid]["IDN"]
        row=dict(uid=uid,caller=a,exclude_or_method=drop,
                 counts="|".join(str(len(pool[i])) for i in names))
        scores.append(row)
        if min(map(len,pool.values()))<3:
            continue
        d={i:dist(H[uid]["x"],templates[i]) for i in names}
        b,c=sorted([i for i in names if i!=a],key=d.get)
        hit=(d[b]<d[a] and d[b]<d[c] and d[b]<dist(templates[a],templates[b])
             and d[c]>dist(templates[a],templates[c]))
        row.update(target=b,closest=min(names,key=d.get),copy=int(hit))
        if drop=="base" and hit:
            print("copy",row)
write("stability.csv",scores)
base={s["uid"]:s for s in scores if s["exclude_or_method"]=="base"}
original={r["uid"]:r for r in read(O/"resemblances.csv")
          if r["level"]=="file" and r["mode"]=="5R1"}
assert set(base)==set(original)
assert all((str(s["copy"]),s["target"])==(original[u]["copy"],original[u]["neighbor"])
           for u,s in base.items())

blocks=defaultdict(list)
for r in links:
    if r["key"]=="2" and r["group"]:
        blocks[r["group"]].append((int(r["relative_ns"])/1e9,r["uid"]))
pairs=[]
for group,rows in blocks.items():
    v=sorted(rows)
    for (t,u),(tt,w) in zip(v,v[1:]):
        if u not in base or w not in base or H[u]["IDN"]==H[w]["IDN"]:
            continue
        gap=tt-t-sum(H[u]["g"])
        alt=[z for z in ids if H[z]["IDN"]==H[w]["IDN"]]
        distances={z:dist(H[z]["x"],H[u]["x"]) for z in alt}
        rk=sum(s<=distances[w] for s in distances.values())
        pairs.append(dict(group=group,first=u,second=w,first_id=H[u]["IDN"],second_id=H[w]["IDN"],
                          gap_s=round(gap,7),d=round(distances[w],6),rank=rk,total=len(alt),
                          median_d=round(median(distances.values()),6),
                          first_copy=base[u]["copy"],second_copy=base[w]["copy"]))
write("order.csv",pairs)
print("different-role consecutive pairs",len(pairs))

tags={r["codaNUM2018"]:r for r in read(D/"dswp-2014-2016-retagged-maor-2025.csv")}
sys.path.insert(0,str(E.resolve()))
import contact_signals as core  # noqa: E402
valid={str(c.code) for group in core.streams(D/core.TIMES).values() for c in group if c.ok}
early=[]
for r in read(O/"screens.csv"):
    if (r["sample"],r["mode"],r["buffer"],r["status"])!=("tags","1+1+3","0","already started"):
        continue
    cue=tags[r["uid"]]
    clicks=list(accumulate([float(cue[f"ICI{i}"]) for i in range(1,5)],initial=0))
    dt=float(tags[r["next_uid"]]["TsTo"])-float(cue["TsTo"])
    early.append(dict(uid=r["uid"],copy=r["copy"],disagree=r["disagree"],
                      next_uid=r["next_uid"],next_valid=int(r["next_uid"] in valid),onset_delta_s=round(dt,6),
                      clicks_before=sum(x<dt for x in clicks),during=int(dt<clicks[-1]),
                      next_is_older=int(r["next_role"]==r["older"]),
                      next_is_recent=int(r["next_role"]==r["recent"])))
write("early.csv",early)
print("all early",Counter((v["during"],v["next_is_older"],v["next_is_recent"]) for v in early))
print("early conflicts",[v for v in early if v["copy"]==v["disagree"]=="1"])

# Join only exact overlapping WAV samples. Fit no individual offsets.
audio=defaultdict(list)
for r in read(E/"borrow-audio.csv"):
    path=D/"wav"/(r["clip"]+".wav")
    assert hashlib.sha256(path.read_bytes()).hexdigest()==r["sha256"]
    fs,signal_in=wavfile.read(path)
    assert fs==int(r["hz"])
    audio[r["group"]].append((int(r["start_frame"]),r["uid"],fs,signal_in))
scores=[]
for key,clips in audio.items():
    clips.sort(key=lambda z:z[0])
    _,_,fs,x=clips[0]
    for i,_,rate,y in clips[1:]:
        assert rate==fs and i<len(x)
        n=min(len(y),len(x)-i)
        assert np.array_equal(x[i:i+n],y[:n])
        x=np.concatenate((x,y[n:]))
    if x.ndim==1:
        x=x[:,None]
    filt=signal.butter(4,[2000,17000],fs=fs,btype="bandpass",output="sos")
    bp=signal.sosfiltfilt(filt,x.astype(float),axis=0)
    rms=np.sqrt(np.clip(ndimage.uniform_filter1d(bp*bp,size=round(.0005*fs),axis=0),1e-12,None))
    w=round(.002*fs)
    peaks=ndimage.maximum_filter1d(np.exp(np.log(rms/np.median(rms,axis=0)).mean(axis=1)),2*w+1)
    for factor in [1.,44.1/48,48/44.1]:
        idx=[i+round(.5*fs)+np.rint(np.r_[0,np.cumsum(H[u]["g"])]*factor*fs).astype(int)
             for i,u,_,_ in clips]
        marks=np.concatenate(idx)
        shift=np.arange(-1800,1801)/4.
        matrix=marks[None,:]+np.rint(fs*shift[:,None]/1000).astype(int)
        keep=(matrix.min(axis=1)>=w)&(matrix.max(axis=1)<len(x)-w)
        shift=shift[keep]
        q=peaks[matrix[keep]]
        support=(q>=4).sum(axis=1)
        best=np.lexsort((np.log(q).mean(axis=1),support))[-1]
        for j in [np.flatnonzero(shift==0)[0],best]:
            hits=[sum(z>=4) for z in np.split(q[j],np.cumsum(list(map(len,idx)))[:-1])]
            scores.append(dict(group=key,factor=factor,shift_ms=shift[j],hits=support[j],
                               total=len(marks),uids="|".join(a[1] for a in clips),
                               by_uid="|".join(map(str,hits))))
write("audio.csv",scores)
