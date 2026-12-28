"""Fixed opening ablations in disjoint triples. No variable mask features."""
from collections import Counter
from math import log2
from pathlib import Path
import runpy
from statistics import mean
import sys
import numpy as np
import soundfile as sf

MODES = ("whole","background","click","sham","mask","after")
GROUPS = ["May20","May23","CETI22","CETI23"]


def features(f, clicks, all_marks, check):
    r=f.samplerate
    w=round(.008*r)
    if r<18000 or 3*w!=round(.024*r) or min(np.diff(clicks))<3*w:
        return None
    values=[]
    for c in clicks:
        a,b=c-w,c+2*w
        if a<0 or b>len(f) or np.sum((all_marks>=a)&(all_marks<b))!=1:
            return None
        f.seek(int(a))
        x=f.read(3*w,dtype="float32",always_2d=True)[:,0].astype(float)
        y=x.reshape(3,w)
        z=np.zeros_like(y)
        z[1,0]=1.
        waves=np.stack([y,y*[ [1],[0],[1] ],y*[ [0],[1],[0] ],
                        y*[ [0],[1],[1] ],z,y*[ [0],[0],[1] ]]).reshape(6,-1)
        power=np.linalg.norm(waves,axis=1)
        if power.min()==0:
            return None
        waves*=power[0]/power[:,None]
        assert np.allclose(np.linalg.norm(waves,axis=1),power[0])
        hz = np.fft.rfftfreq(3*w,1/r)
        high=(hz>=5000)&(hz<9000)
        band=(hz>=1000)&(hz<9000)
        def measure(buf):
            sp=np.abs(np.fft.rfft(buf))**2
            return sp[:,high].sum(1),sp[:,band].sum(1)
        num,den=measure(waves)
        if min(den)<=0:
            return None
        frac=num/den
        if check:
            n,d=measure(waves*1.7)
            assert np.allclose(n/d,frac)
            # Full complex transform, both signs of frequency.
            h=np.abs(np.fft.fftfreq(3*w,1/r))
            spec=np.abs(np.fft.fft(waves))**2
            ratio=spec[:,(h>=5000)&(h<9000)].sum(1)/spec[:,(h>=1000)&(h<9000)].sum(1)
            assert np.allclose(ratio,frac)
        frac[4]=.5
        values.append(frac)
    return np.median(values,axis=0)


def extract(folder,parent):
    source=runpy.run_path(str(parent))
    groups=[]
    for tag,path,rows in source["blocks"](folder,False):
        marks=np.array([t for r in rows for t in r["s"]])
        current=[]
        with sf.SoundFile(path) as f:
            for r in rows:
                if not r["use"]:
                    current.clear()
                    continue
                current.append(r)
                if len(current)==3:
                    a,b,c=current
                    current.clear()
                    v=features(f,a["s"][:3],marks,True)
                    groups.append((tag,min(2,max(0,b["n"]-4)),min(2,max(0,c["n"]-4)),v))
    assert len(groups)==283
    print("candidates",Counter(t[0] for t in groups))
    kept=[t for t in groups if t[3] is not None]
    print("retained",Counter(t[0] for t in kept))
    return (np.array(x) for x in zip(*kept))


def score(g,b,z,X):
    results={}
    for tag in GROUPS:
        train=g!=tag
        ix=np.where(~train)[0]
        if not len(ix):
            continue
        context=X>np.median(X[train],axis=0)
        a=np.ones((3,3))
        np.add.at(a,(b[train],z[train]),1)
        p=a/a.sum(1,keepdims=True)
        gains=[]
        for k in context.T:
            h=k.astype(int)
            c=np.broadcast_to(6*p,(2,3,3)).copy()
            np.add.at(c,(h[train],b[train],z[train]),1)
            q=c/c.sum(2,keepdims=True)
            gains.append(mean(log2(q[h[i],b[i],z[i]]/p[b[i],z[i]]) for i in ix))
        results[tag]=gains
    m=np.array(list(results.values()))
    avg=m.mean(0)
    pool=np.average(m,axis=0,weights=[sum(g==k) for k in results])
    for name,vals in zip(MODES,np.vstack((m,avg,pool)).T):
        print(name, *(f"{v:+.6f}" for v in vals))
    good=(len(m)==4 and min(Counter(g).values())>=5 and m[:,[0,2]].min()>0
          and min(avg[0],avg[2])>=max(avg[1],avg[3])+.01)
    print("specificity",bool(good),"max background tail mask",f"{max(avg[1],avg[5],avg[4]):+.6f}")


if __name__=="__main__":
    g,b,z,x=extract(Path(sys.argv[1]), Path(sys.argv[2]))
    print("gains May20 May23 CETI22 CETI23 equal pooled")
    print("actual")
    score(g,b,z,x)
    cut=.5
    if min(sum(x[:,2]>.5),sum(x[:,2]<=.5))<10:
        cut=np.median(x[:,2])
    inj=(x[:,2]>cut).astype(int)
    print("injected threshold fraction positive",f"{cut:.6f}",sum(inj))
    score(g,b,inj,x)
    print("rotated")
    for k in GROUPS:
        h=g==k
        inj[h]=np.roll(inj[h],sum(h)//2)
    score(g,b,inj,x)
