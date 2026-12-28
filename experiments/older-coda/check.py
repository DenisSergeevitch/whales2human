"""Purged order test on recorded click counts."""
from collections import defaultdict, Counter
from hashlib import file_digest, sha256
from math import isfinite, log2
from pathlib import Path
from random import Random
from statistics import mean
import runpy
import sys

import soundfile as sf

GROUPS = ["May20","May23","CETI22","CETI23"]


def blocks(folder, verbose=True):
    paths = defaultdict(dict)
    for file,key in (("may-audio","S04"), ("inputs","S04"), ("paired-opening","Remote")):
        for line in Path("experiments", file+".sha256").read_text().splitlines():
            if " "+key+"/" not in line:
                continue
            h,name=line.split()
            p=folder/Path(name).name
            with p.open("rb") as f:
                if file_digest(f,"sha256").hexdigest()!=h:
                    raise ValueError("check "+p.name)
            paths[p.stem][p.suffix]=p
    assert len(paths)==60 and all(len(v)==2 for v in paths.values())
    read = runpy.run_path("experiments/s04_biff.py")["read_first_sheet"]
    data, hashes = [],Counter()
    for stem, files in sorted(paths.items()):
        may=stem.startswith("sw")
        group=("May20" if stem.startswith("sw140") else "May23") if may else stem[:6]
        assert group in GROUPS
        audio = files[".flac" if may else ".WAV"]
        marks=defaultdict(list)
        for (i,j),v in sorted(read(files[".xls"]).items()):
            if i>=int(may) and j>=4*may and isinstance(v,(int,float)) and isfinite(v):
                marks[i].append(v)
        rows=[]
        with sf.SoundFile(audio) as f:
            rate=f.samplerate
            for i, times in sorted(marks.items(),key=lambda it:(it[1][0],it[0])):
                samples = [round(t*rate) for t in times]
                a,b = samples[0]-round(.002*rate),samples[-1]+round(.018*rate)
                good = (len(samples)>=3 and all(l<r for l,r in zip(samples,samples[1:]))
                        and a>=0 and b<=len(f))
                digest=None
                if good:
                    f.seek(a)
                    x=f.read(b-a,dtype="float32",always_2d=True)[:,0]
                    digest=sha256(x.astype("<f4").tobytes()).digest()
                    hashes[digest]+=1
                rows.append(dict(n=len(samples),a=a,b=b,s=samples,ok=good,d=digest,over=False))
        for j,r in enumerate(rows):
            if r["ok"]:
                for t in rows[j+1:]:
                    if t["a"]>=r["b"]:
                        break
                    if t["ok"]:
                        t["over"]=r["over"]=True
        data.append((group,audio,rows))
    audit=defaultdict(Counter)
    for group,audio,rows in data:
        a=audit[group]
        a["files"]+=1
        for r in rows:
            r["dup"]=hashes[r["d"]]>1
            r["use"]=r["ok"] and not r["over"] and not r["dup"]
            a.update(dict(rows=1,marks=r["n"],invalid=int(not r["ok"]),overlap=int(r["over"]),
                          duplicate=int(r["dup"]),kept=int(r["use"])))
    if verbose:
        for g in GROUPS:
            print(g,dict(audit[g]))
    return data


def runs(data, strict):
    for g,_,rows in data:
        seq=[]
        for r in rows+[None]:
            if r and r["use" if strict else "ok"]:
                seq.append(min(2,max(0,r["n"]-4)))
            else:
                if len(seq)>=3:
                    yield g,seq
                seq=[]


def triplecounts(panel,step):
    out={g:Counter() for g in GROUPS}
    for g,s in panel:
        out[g].update(tuple(s[j:j+3]) for j in range(0,len(s)-2,step))
    return out


def score(panel,step=3,printout=False):
    tables=triplecounts(panel,step)
    scores=[]
    for g,test in tables.items():
        train=sum((t for k,t in tables.items() if k!=g),Counter())
        ab,b,bc=Counter(),Counter(),Counter()
        for (x,y,z),n in train.items():
            ab[x,y]+=n
            b[y]+=n
            bc[y,z]+=n
        n=test.total()
        if not n:
            if printout:
                print(g,0,"unavailable")
            continue
        bits=0
        for (x,y,z),k in sorted(test.items()):
            p=(bc[y,z]+1)/(b[y]+3)
            q=(train[x,y,z]+6*p)/(ab[x,y]+6)
            bits+=k*log2(q/p)
            assert abs(q/p - (train[x,y,z]*(b[y]+3)/(bc[y,z]+1)+6)/(ab[x,y]+6))<1e-12
        scores.append((g,n,bits/n))
        if printout:
            print(g,n,f"{bits/n:+.6f}")
    avg=mean(v for _,_,v in scores)
    omissions=[mean(x for h,_,x in scores if h!=g) for g,_,_ in scores]
    if printout:
        print("total equal pooled",sum(n for _,n,_ in scores),f"{avg:+.6f}",
              f"{sum(n*v for _,n,v in scores)/sum(n for _,n,_ in scores):+.6f}")
        print("omit in group order",*(f"{v:+.6f}" for v in omissions))
    return avg,len(scores)==4 and min(v for _,_,v in scores)>0 and min(omissions)>0


def trail(s,rng):
    edges=[[],[],[]]
    for x,y in zip(s,s[1:]):
        edges[x].append(y)
    for line in edges:
        rng.shuffle(line)
    stack=[s[0]]
    rev=[]
    while stack:
        e=edges[stack[-1]]
        if e:
            stack.append(e.pop())
        else:
            rev.append(stack.pop())
    t=rev[::-1]
    assert (t[0],t[-1])==(s[0],s[-1])
    assert Counter(zip(t,t[1:]))==Counter(zip(s,s[1:]))
    return t


def main(folder):
    data=blocks(folder)
    panel=list(runs(data,True))
    print("strict disjoint")
    observed,positive=score(panel,3,True)
    rng=Random(12701)
    changed=0
    refs=[]
    for i in range(499):
        mock=[(g,trail(s,rng)) for g,s in panel]
        changed+=sum(x!=y for x,y in zip(panel,mock))
        refs.append(score(mock)[0])
    above=sum(x>=observed for x in refs)
    print("segments changed fraction",len(panel),f"{changed/(499*len(panel)):.6f}")
    print("reference mean 95th rank pass",f"{mean(refs):+.6f}",f"{sorted(refs)[474]:+.6f}",
          (1+above)/500, positive and 499-above>.95*499)
    print("strict sliding")
    score(panel,1,True)
    print("permissive disjoint")
    score(list(runs(data,False)),3,True)


if __name__=="__main__":
    main(Path(sys.argv[1]))
