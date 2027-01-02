"""Study 191. Use the two input directories and a new output path as in README."""
import ast
import csv
import hashlib
import runpy
import sys
from datetime import datetime
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq
import soundfile as sf
from scipy.ndimage import gaussian_filter1d, median_filter

HERE=Path(__file__).resolve().parent
DATA=Path(sys.argv[1])
REPO=Path(sys.argv[2])
FS=16000

def check(path,digest):
    with open(path,"rb") as stream:
        if hashlib.file_digest(stream,"sha256").hexdigest()!=digest:
            raise ValueError(f"input changed: {path.name}")
    return path

manifest=check(HERE/'audio.sha256','38284b236db83a50775980af5161b3d1865e6bc3a4775e64305c68085a722d35')
pins={name:digest for digest,name in map(str.split,manifest.read_text().splitlines())}
shortlist=check(REPO/'ble-stable-pairs/shortlist.csv','bb655907e3574168c986cba514fe7b448bdf7188d56ed0396ee5dd1a70d290a4')
with shortlist.open() as f:
    panel=list(csv.DictReader(f))
pipeline=check(REPO/'dual-viewpoint-ipi/pipeline.py','7afb19a24c6088635595bbc64d40ab8c65bc1700da0b0cd458edc0f6aaf3f567')
upstream=runpy.run_path(str(pipeline))['coherent_ipi']
if len(panel)!=17 or len(pins)!=30:
    raise ValueError("incomplete inputs")

# Complex lag projection. Match T-3412 discretization.
lag=np.arange(1.,20.5+1e-9,.02)
freq=np.fft.rfftfreq(8192,1/FS)
band=(freq>1200)&(freq<7500)
kernel=np.exp(2j*np.pi*(freq[band,None]*lag[None,:])*.001)
kernel*=np.hanning(band.sum())[:,None]
taper=np.ones(384)
taper[:13]=np.sin(np.arange(13)*np.pi/26)**2
taper[-24:]=np.cos(np.arange(24)*np.pi/48)**2
roi=(lag>=2.2)&(lag<=10)
L=lag[roi]

def estimate(cuts):
    if len(cuts)<10:
        return float("nan"),0.
    centered=cuts-cuts.mean(axis=-1)[:,None]
    power=abs(np.fft.rfft(centered*taper,n=8192)[:,band])**2
    log=np.log(power+1e-18)
    z=(log-log.mean(axis=-1)[:,None])@kernel
    z/=np.sqrt(np.mean(abs(z)**2,axis=1))[:,None]+1e-18
    z/=np.maximum(1.,abs(z)/2)
    density=abs(z.mean(axis=0))**2*len(z)
    curve=gaussian_filter1d(density/np.maximum(1,median_filter(density,size=201)),4)[roi]
    best=curve.argmax()
    t=L[best]
    rivals=(abs(L-t)>.35)&(abs(L-2*t)>.45)&(abs(L-3*t)>.55)
    return float(t),float(curve[best]/max(3.,curve[rivals].max()))

def control():
    rng=np.random.default_rng(4207)
    recovered=[]
    for target in (4,6):
        values=[]
        for rep in range(2):
            x=.001*rng.standard_normal((40,384))
            pulses=rng.standard_normal((40,16))
            delay=target*16
            x[:,32:48]+=pulses
            x[:,32+delay:48+delay]+=.75*pulses
            lag0,q=estimate(x)
            values.append(lag0)
            print("planted ms, replicate, estimate, quality",target,rep,round(lag0,3),round(q,3))
            if not (abs(lag0-target)<=.15 and q>=2):
                raise ValueError("positive control")
        recovered.append(values)
    if any(abs(a-b)<=.15 for a,b in zip(*recovered)):
        raise ValueError("control swap")
    t,q=estimate(rng.normal(size=(40,384)))
    print("noise only ms and quality",round(t,3),round(q,3),"accepted",q>=2)

if sys.argv[3]=="--control":
    control()
    sys.exit()

def clicks():
    result={}
    for side,stem,digest in [
        ("A","BLE2018-384","25e5e0070b5186a761e2e917a7b77800d824b531a34e4dfaf346671e39d05fd4"),
        ("B","BLE2019-705","52991c7b17f5306b5c2b410b2bf3e795e2d6cd0e6f0ef7e3a60a7ad6afec94e8")]:
        stamps=sorted({r[side] for r in panel})
        path=check(DATA/(stem+".parquet"),digest)
        table=pq.read_table(path,columns=["recording","second","whale","echo"],
                            filters=[("recording","in",stamps),("echo","=",False)])
        seconds=table["second"].to_numpy().astype(float)
        labels=table["whale"].to_numpy()
        records=np.asarray(table["recording"].to_pylist())
        for stamp in stamps:
            keep=(records==stamp)&np.isfinite(seconds)
            result[side,stamp]=(np.rint(1e6*seconds[keep]).astype(np.int64),labels[keep])
    return result

def extract():
    tracks=clicks()
    used=set()
    for idx,r in enumerate(panel,1):
        group=ast.literal_eval(r["original_group"])
        start=datetime.strptime(r["utc"],"%Y-%m-%dT%H:%M:%SZ")
        for side,serial,delta,col in [("A",384,51,0),("B",705,0,1)]:
            stamp=r[side]
            name=f"AMAR{serial}.{stamp}.flac"
            offset=int((start-datetime.strptime(stamp,"%Y%m%dT%H%M%SZ")).total_seconds())+delta
            if offset<0 or (side=="A" and offset!=int(r['m'])*60):
                raise ValueError("minute offset")
            path=DATA/name
            if name not in used:
                check(path,pins[name])
                used.add(name)
            with sf.SoundFile(path) as f:
                if (f.samplerate,f.channels,f.subtype)!=(FS,4,"PCM_24"):
                    raise ValueError("unexpected encoding")
                first=max(offset-1,0)
                f.seek(first*FS)
                x=f.read((offset+61-first)*FS,dtype="float64")
            times,ids=tracks[side,stamp]
            rel=times-offset*1000000
            for track,label in enumerate(group[col::2],1):
                for block,(lo,hi) in enumerate([(0,29),(31,60)]):
                    keep=(ids==label)&(rel>=lo*1000000)&(rel<hi*1000000)
                    stamps=(np.unique(times[keep])-first*1000000)/1e6
                    sample=np.rint(stamps*FS).astype(int)
                    good=sample[(sample>=32)&(sample+352<len(x))]
                    ix=good[:,None]+np.arange(-32,352)
                    for c in (1,2):
                        channel=x[:,c-1]
                        t,q=estimate(channel[ix])
                        v,w,_=upstream(stamps,channel,FS,(1200.,7500.))
                        np.testing.assert_allclose([t,q],[v,w],atol=1e-8,rtol=1e-8,equal_nan=True)
                        yield (idx,c,track,side,block,len(ix),"" if np.isnan(t) else round(t,2),q)
    if used!=set(pins):
        raise ValueError("unused recording")

if __name__=="__main__":
    control()
    rows=list(extract())
    if len(rows)!=272:
        raise ValueError("expected 272 blocks")
    with open(sys.argv[3],"x",newline="") as f:
        out=csv.writer(f,lineterminator="\n")
        out.writerow("row channel track receiver block n ipi_ms q".split())
        out.writerows(rows)
    print("verified blocks",len(rows),"including insufficient",sum(r[5]<10 for r in rows))
    runpy.run_path(str(HERE/"score.py"))["report"](rows)
