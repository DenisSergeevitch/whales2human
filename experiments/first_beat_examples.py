"""Descriptive timing and waveform audit only, after prediction."""
import csv
from collections import defaultdict, Counter
from itertools import product,accumulate
from pathlib import Path
from statistics import median,mean
import sys
import hashlib
import numpy as np
from scipy import signal,ndimage
from scipy.io import wavfile
sys.path.insert(0,str(Path(__file__).parent.resolve()))
import first_beat as fb  # noqa: E402

D,O,W=map(Path,sys.argv[1:])
def save(name,rows):
    fb.pd.DataFrame(rows).to_csv(O/name,index=False)

blocks,marks=fb.load(D)
events={x.uid:x for v in blocks.values() for x in v}
runs=[]
def good(z):
    return z.valid and z.train_ok and not z.dual and z.marks[-1]<(fb.CUT.get(z.tag,1e9)-30)*fb.S and all(
        fb.number(marks[z.tag],v,2_000_000)==1 for v in z.marks)
for strict in [False,True]:
    for (tag,rec),v in blocks.items():
        prev=-4
        for i,(a,b) in enumerate(zip(v,v[1:])):
            if not (a.valid and b.valid and a.role>1 and b.role==1 and a.g and
                    a.t+fb.L<b.t<a.marks[1]):
                continue
            if strict and not (good(a) and good(b)):
                continue
            if i!=prev+2 or v[prev].role!=a.role:
                runs.append(dict(strict=strict,day=a.day,rec=rec,first=a.uid,n=0))
            runs[-1]["n"]+=1
            prev=i
    print("runs",strict,Counter(r["n"] for r in runs if r["strict"]==strict))
    print("long",sorted([r for r in runs if r["strict"]==strict],key=lambda r:-r["n"])[:4])
save("runs.csv",runs)
h={int(r["codaNUM2018"]):r for r in csv.DictReader((D/fb.SOURCE).open())}
def onset(i):
    return round(float(h[i]["TsTo"])*fb.S)
def gaps(i):
    return tuple(round(float(h[i][f"ICI{k}"])*fb.S) for k in range(1,min(41,int(h[i]["nClicks"]))))
a0,b0=[[i for i in h if h[i]["Tag"]==label] for label in ["sw090a","sw090b"]]
def pairs(i,j,n=None):
    g,p=gaps(i),gaps(j)
    return len(g)==len(p) and len(g)>=2 and max(abs(x-y) for x,y in zip(g[:n],p[:n]))<=2_000_000
diff=sorted(onset(j)-onset(i) for i in a0 for j in b0 if pairs(i,j))
cluster=max(([y for y in diff if x<=y<=x+3*fb.S] for x in diff),key=len)
offset=median(cluster)
print("clock",offset/fb.S,len(cluster))
def match(i):
    hits=[j for j in b0 if abs(onset(j)-onset(i)-offset)<=fb.S//2 and pairs(i,j,2)]
    if len(hits)!=1:
        return None,None
    k=hits[0]
    assert sum(abs(onset(k)-onset(j)-offset)<=fb.S//2 and pairs(j,k,2) for j in a0)==1
    return k,max(abs(x-y) for x,y in zip(gaps(i),gaps(k)))/1e6
v=blocks["090a","sw090a001_5117"]
records=[]
for n,(a,b) in enumerate(zip(v[::2],v[1::2]),1):
    if (a.role,b.role)!=(2,1):
        break
    s,e=match(a.uid)
    t,f=match(b.uid)
    row=dict(i=n,uid=a.uid,b=b.uid,start_s=a.t/fb.S,second_ms=a.g[0]/1e6,lag_ms=(b.t-a.t)/1e6,
             strict=int(good(a) and good(b)),dual=int(a.dual or b.dual),
             other_a=s,other_b=t,err_a_ms=e,err_b_ms=f)
    if s and t:
        row.update(partner_lag_ms=(onset(t)-onset(s))/1e6,partner_second_ms=gaps(s)[0]/1e6,
                   other_roles=h[s]["Whale"]+"/"+h[t]["Whale"])
    if n>=4:
        raw=(2*v[2*n-3].t-v[2*n-5].t-a.t)/1e6
        row.update(advance=raw,clock=max(10,raw),last=records[-1]["lag_ms"],
                   half=(max(10,raw)+records[-1]["lag_ms"])/2,
                   rolling=median(r["lag_ms"] for r in records))
    records.append(row)
assert len(records)==9
save("pinchy.csv",records)
for key in ["advance","clock","last","half","rolling"]:
    print(key,"MAE",mean(abs(r["lag_ms"]-r[key]) for r in records[3:]))

# Check 13 marks on the same local track. A separate raw source exists for three.
screen=list(csv.DictReader((O/"matched-ns.csv").open()))
examples=[]
for r in screen:
    if int(r["lag"])>260_000_000:
        continue
    a,b=events[int(r["uid"])],events[int(r["target"])]
    prior=[c for c in blocks[a.tag,a.rec] if c.role==1 and c.t<a.t]
    pre=[c for c in blocks[a.tag,a.rec] if c.role!=1 and c.t<prior[-1].t]
    examples.append(dict(uid=a.uid,target=b.uid,day=a.day,lag_ms=(b.t-a.t)/1e6,
                         second_ms=a.g[0]/1e6,advance_ms=(2*prior[-1].t-prior[-2].t-a.t)/1e6,
                         prior_lag_ms=(prior[-1].t-pre[-1].t)/1e6 if pre else None))
save("thirteen.csv",examples)

def pulse(z,t):
    y=signal.sosfiltfilt(signal.butter(4,[3000,20000],fs=120000,btype="bandpass",output="sos"),z[t-3600:t+3600])
    power=ndimage.uniform_filter1d(y*y,30)
    p=3360+np.argmax(power[3360:3841])
    if power[p]<=0 or power[p]<16*np.median(power):
        return None
    return y[p-84:p+84]

def score(x,y):
    matrix=np.lib.stride_tricks.sliding_window_view(y,120)
    u=x[24:-24]
    return np.max(abs(matrix@u)/np.maximum(np.linalg.norm(matrix,axis=1)*np.linalg.norm(u),1e-18))

wave=[]
for r in examples:
    if not 4931<=r["uid"]<=5149:
        continue
    ia,ib=r["uid"],r["target"]
    src=[W/f"{k-3727}.wav" for k in (ia,ib)]
    fs,x=wavfile.read(src[0])
    rate,y=wavfile.read(src[1])
    assert fs==rate==120000
    shift=round((onset(ib)-onset(ia))*fs/fb.S)
    count=min(len(x)-shift,len(y))
    assert count>0 and np.array_equal(x[shift:shift+count],y[:count])
    times=[60000,60000+round(gaps(ia)[0]*fs/fb.S),60000+shift,60000+shift+round(gaps(ib)[0]*fs/fb.S)]
    for ch in range(2):
        z=x[:,ch].astype(float)/(-np.iinfo(x.dtype).min)
        waves=[pulse(z,t) for t in times]
        row=dict(uid=ia,target=ib,channel=ch+1,matched_frames=count,
                 sha_a=hashlib.sha256(src[0].read_bytes()).hexdigest(),
                 sha_b=hashlib.sha256(src[1].read_bytes()).hexdigest(),
                 clipped=int(any(np.max(abs(z[t-240:t+241]))>=.999 for t in times)),status="weak")
        if all(u is not None for u in waves):
            within=min(score(*waves[:2]),score(*waves[2:]))
            across=max(score(u,v) for u,v in product(waves[:2],waves[2:]))
            row.update(within=within,across=across,status="pass" if within>=.65 and across<.55 else "uncertain")
        wave.append(row)
        print("wave",ia,ch+1,row["status"],row.get("within"),row.get("across"))
save("stereo.csv",wave)
