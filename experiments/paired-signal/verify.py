"""Direct RDX3 column reads and independent replay using augmented least squares."""
from collections import Counter, defaultdict
from pathlib import Path
import csv
import gzip
import hashlib
import json
import math
import struct
import numpy as np

HERE=Path(__file__).resolve().parent
SOURCES=(
    ("input.RData","22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9"),
    ("Supplementary_data.Rdata","aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"))
PAIRS={"199":"05_199a 05_199b","182":"17_182a 17_182b","186":"17_186a 17_186b",
       "241":"19_241a 19_241b","244":"19_244a 19_245a","254":"19_254a 19_255b","259":"19_259a 19_259b"}


def strings(raw,k):
    kind,size=struct.unpack_from(">ii",raw,k)
    assert kind==16
    k+=8
    for _ in range(size):
        code,n=struct.unpack_from(">ii",raw,k)
        assert code&255==9 and -1<=n<2048
        k+=8
        yield raw[k:k+max(n,0)].decode("latin1")
        k+=max(n,0)


def numeric(raw,k):
    code,n=struct.unpack_from(">ii",raw,k)
    assert code&255==14
    return struct.unpack_from(">"+str(n)+"d",raw,k+8)


def tags(raw,k):
    kind,n=struct.unpack_from(">ii",raw,k)
    assert kind==781
    v=struct.unpack_from(">"+str(n)+"i",raw,k+8)
    pos=k+8+4*n
    offset=8 if n==53567 else 22
    names=list(strings(raw,pos+offset))
    assert min(v)>0 and max(v)<=len(names)
    return [names[i-1] for i in v]


def raw_data():
    for name,digest in SOURCES:
        with (HERE.parent/name).open("rb") as f:
            assert hashlib.file_digest(f,"sha256").hexdigest()==digest
    with gzip.open(HERE.parent/SOURCES[0][0]) as f:
        f.seek(177151528)
        m=f.read(2424705)
        f.seek(527381899)
        e=f.read(2071010)
    with gzip.open(HERE.parent/SOURCES[1][0]) as f:
        f.seek(48)
        d=f.read(1417488)
    # Byte locations are relative to each pinned R vector-list header.
    depths=defaultdict(dict)
    for stream,names,index in [(m,list(strings(m,298500)),2126289),(d,tags(d,141798),1275800)]:
        for tag,time,z in zip(names,numeric(stream,8),numeric(stream,index),strict=True):
            if tag.startswith("sw19_")!=(stream is d):continue
            u=round(time*1000)
            assert u not in depths[tag]
            depths[tag][u]=z
    ranges=defaultdict(list)
    cues=defaultdict(list)
    marks=defaultdict(list)
    for tag,time,duration,label in zip(tags(e,8),numeric(e,643626),numeric(e,1072246),
                                       strings(e,1500790),strict=True):
        if label=="CODA": cues[tag].append(round(1000*time))
        if duration>0 and math.isfinite(time+duration):
            start=round(time*1000)
            end=round((time+duration)*1000)
            ranges[tag].extend((start,end))
            if label=="BUZZ":
                marks[tag].append((end,duration))
    return depths,ranges,cues,marks


def motion(depth,t):
    v=[depth[t-i*60000] for i in range(6)]
    if not all(math.isfinite(x) and x>=0 for x in v):return None
    d=[v[j-1]-v[j] for j in range(5,0,-1)]
    return [v[0]]+d+[abs(d[-1]),abs(d[-1]-d[-2]),len([x for x in d if x>0])]


def activity(past,t,span=300000):
    within=[k for k,d in past if 0<=t-k<span]
    lag=(t-past[-1][0])/1000 if past else math.inf
    return [len(within),math.log(1+min(lag,1800))]


def reconstruct():
    depth,span,codas,buzz=raw_data()
    ev=[]
    dur=[]
    counts={}
    attr=Counter()
    for key,pair in PAIRS.items():
        first,second=["sw"+name for name in pair.split()]
        for A,B in [(first,second),(second,first)]:
            aa,bb=depth[A],depth[B]
            assert all(max(v)-min(v)==(len(v)-1)*60000 for v in (aa,bb))
            origin=min(aa)
            l=max(min(span[A]),min(span[B]))
            r=min(max(span[A]),max(span[B]))
            lo=max(min(aa),min(bb))
            hi=min(max(aa),max(bb))
            cues=[v for v in codas[A] if lo<=v<hi]
            bins=Counter()
            for u in cues:
                idx=(u+20000-min(bb)+59999)//60000
                bins[min(bb)+idx*60000]+=1
            count=windows=0
            for t in sorted(bb):
                q=t-20000
                p=q-((q-origin)%60000)
                reason=None
                if p not in aa or p-300000 not in aa or t-300000 not in bb:
                    reason="incomplete prior grid"
                elif q-120000<l or q>r:
                    reason="outside annotation span"
                elif t+60000 not in bb or not math.isfinite(bb[t+60000]):
                    reason="no follow-up pressure"
                else:
                    a=motion(aa,p)
                    b=motion(bb,t)
                    if a is None or b is None: reason="invalid pressure history"
                if bins[t]:
                    attr[reason or "eligible rows"]+=bins[t]
                grid=p in aa and p-300000 in aa and t-300000 in bb and t+60000 in bb
                if not grid:continue
                a,b=motion(aa,p),motion(bb,t)
                if a is None or b is None or not math.isfinite(bb[t+60000]):continue
                if reason is None:
                    windows+=1
                    count+=int(bins[t]>0)
                if min(a[0],b[0])<100:continue
                prevA=sorted(w for w in buzz[A] if w[0]<=q)
                prevB=sorted(w for w in buzz[B] if w[0]<=t)
                gap=a[0]-b[0]
                joint=[gap,abs(gap),a[5]*b[5]]
                y=abs(bb[t+60000]-2*bb[t]+bb[t-60000])
                if reason is None:
                    oldB=[w for w in prevB if w[0]<=q-60000]
                    oldA=[w for w in prevA if w[0]<=q-60000]
                    flags=[int(any(q-60000<k<=q for k,d in rows)) for rows in [prevB,prevA]]
                    flags.append(int(any(q-120000<k<=q-60000 for k,d in oldA)))
                    x=b+a+joint+activity(oldB,q-60000,240000)+activity(oldA,q-60000,240000)+flags
                    ev.append((key,B,t,x,y,None))
                if len(prevA)<3:continue
                h,g,f=prevA[-3:]
                if f[0]<=q-60000 or f[0]<=origin or h[0]<=q-1800000:continue
                if any(v[0]==w[0] for v,w in zip(prevA[-4:],prevA[-4:][1:])):continue
                x=b+activity(prevB,t)+a+activity(prevA,q)+joint+[(q-f[0])/1000,
                    math.log(g[1]),math.log(1+(f[0]-g[0])/1000),math.log(f[1]),math.log(h[1])]
                j=t+((origin-t)%60000)
                own=abs(aa[j+60000]-aa[j]-a[5]) if j+60000 in aa else None
                dur.append((key,B,t,x,y,own))
            assert sum(bins.values())==len(cues)
            counts[A]=[len(cues),count,windows]
    print("Coda records by exclusion",dict(attr),"retained tag-direction minutes",sum(r[1] for r in counts.values()))
    return ev,dur,counts


def check(dataset,scores,designs,target,forward=False):
    data=[r for r in dataset if r[target] is not None and math.isfinite(r[target])]
    assert all(n>=15 for n in Counter(r[0] for r in data).values())
    blocks=sorted({r[0] for r in data})
    average=[]
    for group in (['241'] if forward else blocks):
        train=['199','182','186'] if forward else [u for u in blocks if u!=group]
        test=[r for r in data if r[0]==group]
        pack=[[r for r in data if r[0]==s] for s in train]
        x=np.array([r[3] for seq in pack for r in seq])
        y=np.array([r[target] for seq in pack for r in seq])
        w=np.array([1/(len(seq)*len(pack)) for seq in pack for r in seq])
        target_x=np.array([r[3] for r in test])
        target_y=np.array([r[target] for r in test])
        stats=scores["folds"][group]
        assert len(test)==stats["n"]
        losses=[]
        for cols in designs:
            tr=x[:,cols]
            te=target_x[:,cols]
            means=np.average(tr,axis=0,weights=w)
            sd=np.sqrt(np.average((tr-means)**2,axis=0,weights=w))
            active=sd>=1e-10
            tr=(tr[:,active]-means[active])/sd[active]
            te=(te[:,active]-means[active])/sd[active]
            aug=np.column_stack([np.ones(len(tr)),tr])
            reg=np.diag([0.]+[math.sqrt(.05)]*tr.shape[1])
            matrix=np.vstack([aug*np.sqrt(w[:,None]),reg])
            rhs=np.r_[y*np.sqrt(w),np.zeros(reg.shape[0])]
            beta=np.linalg.lstsq(matrix,rhs,rcond=None)[0]
            pred=np.clip(te@beta[1:]+beta[0],0,None)
            losses.append((target_y-pred)**2)
        point=np.array(losses)
        assert np.allclose(point.mean(axis=1),stats["loss"],rtol=1e-10,atol=1e-8)
        average.append(point.mean(axis=1))
        joint,signal=(4,5) if len(designs)==7 else (1,2)
        for tag,item in stats["directions"].items():
            mask=np.array([r[1]==tag for r in test])
            assert int(mask.sum())==item["n"]
            assert np.allclose(point[[joint,signal]][:,mask].mean(axis=1),
                   [item['joint'],item['signal']],rtol=1e-10,atol=1e-8)
    assert np.allclose(np.mean(average,axis=0),scores["mean"],rtol=1e-10,atol=1e-8)
    print("Verified",len(average),"folds and",len(designs),"models using the original vectors")


def main():
    if not __debug__: raise RuntimeError("Enable assertions")
    events=json.loads((HERE/"events.json").read_text())
    durations=json.loads((HERE/"summary.json").read_text())
    ev,dur,counts=reconstruct()
    assert counts==events["codas"]
    for k in PAIRS:
        entries=[r[3] for r in ev if r[0]==k]
        assert [len(entries),sum(x[26] for x in entries),sum(x[25] for x in entries)]==events["primary"]["support"][k]
    cols=lambda n:list(range(n))
    ec=[cols(21),cols(21)+[26],cols(25),cols(25)+[26],cols(26),cols(27),cols(26)+[27]]
    dc=[cols(11),cols(28),cols(29),cols(28)+[29]]
    check(ev,events["primary"],ec,4)
    check(ev,events["chronological"],ec,4,True)
    check(dur,durations["primary"]["B"],dc,4)
    check(dur,durations["primary"]["A"],dc,5)
    check(dur,durations["primary"]["chronological"],dc,4,True)
    print("Independent reader and augmented least squares agree on both primary analyses.")


if __name__=="__main__":
    main()
