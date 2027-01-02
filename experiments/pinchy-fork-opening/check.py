"""Independent recount from positional CSV rows and raw MATLAB v5 bytes.
No imports from the SciPy readers. Do not execute data or downloaded code.
"""
from pathlib import Path
import struct
from fractions import Fraction as Q
import csv
import hashlib
import json
from math import floor, ceil, isfinite

here=Path(__file__).resolve().parent
src=here.parent/"inputs"


def body(name):
    with (src/name).open(encoding="utf-8-sig",newline="") as file:
        reader=csv.reader(file)
        next(reader)
        yield from reader


def elements(buf, start=0):
    i=start
    while i<len(buf):
        head,len32=struct.unpack_from("<II",buf,i)
        short=head>>16
        if short:
            assert short<=4
            yield head&65535,buf[i+4:i+4+short]
            i+=8
        else:
            assert i+8+len32<=len(buf)
            yield head,buf[i+8:i+8+len32]
            i+=8+8*((len32+7)//8)
    assert i==len(buf)


def pressure(name,off):
    raw=memoryview((src/name).read_bytes())
    assert raw[126:128]==b"IM"
    signals={}
    for kind,block in elements(raw,128):
        assert kind==14
        cells=elements(block)
        next(cells)
        _,shape=next(cells)
        _,label=next(cells)
        if bytes(label) in (b"p",b"fs"):
            n,m=struct.unpack("<ii",shape)
            assert m==1
            signals[bytes(label)]=(*next(cells),n)
    typ,fs,num=signals[b"fs"]
    assert num==1 and struct.unpack("<"+{1:"b",2:"B",3:"h",4:"H",5:"i",6:"I",9:"d"}[typ],fs)==(10,)
    typ,p,num=signals[b"p"]
    assert typ==9 and len(p)==8*num and num>10*off
    z=[struct.unpack_from("<d",p,80*i)[0] for i in range(off)]
    assert all(map(isfinite,z[3:]))
    return z


def sign(x):
    return 0 if abs(x)<13.5 else (1 if x>0 else -1)


def label(c):
    if c[-1]==0 or c[-2]!=c[-1]:
        return "mixed/level"
    term="down" if c[-1]>0 else "up"
    return ("continued " if c[0]==c[1]==c[2] else
            "intermittent " if c[2] in c[:2] else "new ")+term


def same(x,y):
    if isinstance(y,(int,float)):
        assert abs(float(x)-y)<1e-8, (x,y)
    else:
        assert x==y,(x,y)


def audit(name,idx,data,extra,raw):
    role=raw[idx]
    t,d=Q(role[1]),Q(role[2])
    assert (role[0].strip(),role[4],int(role[15]),role[63].strip())==(
        name,"0.0" if idx==2150 else "1.0",9,data["name"])
    others=[(Q(r[1]),Q(r[1])+Q(r[2])) for j,r in raw.items()
            if r[0].strip()==name and j!=idx]
    assert all(stop<t or start>t+d for start,stop in others)
    gap=min(t-stop for start,stop in others if stop<t)
    same(gap,data["gap_s"])
    assert gap>=1800
    times=[t+sum(Q(x) for x in role[16:16+i]) for i in range(9)]
    assert abs(times[-1]-t-d)<Q(1,1000000)
    assert min(y-x for x,y in zip(times,times[1:]))>=Q(15,1000)
    on,off=next((int(r[1]),int(r[2])) for r in body("deployments.csv") if r[0][5:]==name[2:])
    assert on==0
    z=pressure("sw15_"+name[2:]+"prh10.mat",off)
    h=int(t)
    later=1+int(t+d)
    same(z[h],data["pre_depth"])
    same(z[later],data["post_depth"])
    assert max(z[3:h+1])>=200 or idx!=2150
    for i,x in enumerate(data["ten_s"]):
        j=h-120+i*10 if i<12 else later+10*(i-12)
        same(z[j+10]-z[j],x)
    same([sum(0<a-later<=span for a,b in others) for span in (120,1080)],data["other_starts"])
    delta=[]
    assert len(data["shifts"])==len(extra)==41
    for step in range(-20,21):
        u=Q(step,10)
        before=int(t+u)
        after=ceil(t+d+u)
        assert before<t+u and after>t+d+u and before-600>=3 and after+1080<off
        prior=[z[before-i*60]-z[before-(i+1)*60] for i in range(10)]
        following=[z[after+i*60]-z[after+(i-1)*60] for i in range(1,19)]
        item=data["shifts"][str(step)]
        assert (item["pre"],item["post"])==(before,after)
        p=prior[1::-1]
        q=following[:2]
        same(p,item["prior_minutes"])
        same(q,item["next_minutes"])
        seq=[sign(x) for x in p+q]
        same(seq,item["pattern"])
        same(label(seq),item["status"])
        same(label([sign(x) for x in reversed(prior[:4])]),item["placebo"])
        count=0
        while count<10 and sign(prior[0]) and sign(prior[count])==sign(prior[0]):
            count+=1
        same(count,item["run"])
        inc=(z[after+120]-z[after])/2-z[before]+z[before-60]
        same(inc,item["change"])
        same(abs(inc),item["abs_error"])
        delta.append(inc)
        late=[sign(x) for x in following[6:]]
        same([late.count(v) for v in (1,-1,0)],item["late"])
        same(sum(late)/len(late),item["net"])
        small=extra[str(step)]
        j=before
        while j>=before-120 and z[j]>22.5:
            j-=1
        assert j>=before-120
        same(Q(j+1)-t-u,small["cross_s"])
        def speed(k):
            return sum(z[i+1]-z[i] for i in range(k,k+30))/30
        same(speed(before-30),small["before"])
        same(speed(after),small["after"])
        same(speed(after)-speed(before-30),small["change"])
        same(sum(0<a+u-after<=30 for a,b in others),small["more_marks"])
    # Convert excluded closed intervals into forbidden integer centres.
    excluded=set()
    for a,b in others:
        excluded.update(range(ceil(a)-120-h,floor(b)+121-h))
    return times,h,z,excluded,delta


def reference(z,t):
    return (sign(z[t]-z[t-60]),sign(z[t-60]-z[t-120]))


def controls(blocks,result):
    available=set.intersection(*(set(range(123-h,-722))-blocked
                                 for _,h,z,blocked,delta in blocks))
    same(len(available),result["list_clear"])
    same(min(w[1] for w in blocks)-845,result["all_centres"])
    candidates=available
    for role,(_,h,z,_,_) in zip(("R","RS"),blocks):
        candidates={u for u in candidates if abs(z[h]-z[h+u])<=20 and
                    reference(z,h)==reference(z,h+u)}
        # Latest first for an independent optimum, then check earliest witnesses.
        latest=[]
        for x in sorted(candidates,reverse=True):
            if not latest or x+240<latest[-1]:
                latest.append(x)
        saved=result[role]
        same(len(candidates),saved["count"])
        same(len(latest),saved["disjoint"])
        assert len(latest)==len(saved["offsets"])
        remaining=candidates.copy()
        for x in saved["offsets"]:
            assert x==min(remaining)
            remaining={v for v in remaining if v>x+240}
        assert not remaining
    assert len(latest)<5 and "comparison" not in result


def main():
    if not __debug__: raise RuntimeError("Enable assertions")
    for line in (here/"inputs.sha256").read_text().splitlines():
        digest,name=line.split()
        assert hashlib.file_digest((src/name).open("rb"),"sha256").hexdigest()==digest
    data=json.loads((here/"case.json").read_text())
    extra=json.loads((here/"local.json").read_text())
    links=[r for r in body("coda-pairs.csv") if r[0]=="S19A" and
           {int(r[2]),int(r[4])}&{2150,2438}]
    assert len(links)==1 and links[0][2:5]==["2150","sw090b","2438"]
    assert not {2150,2438}.intersection(int(r[0]) for r in body("repairs.csv"))
    raw=dict(enumerate(body("S19A.csv"),2))
    blocks=[audit("sw090a",2150,data["R"],extra["R"],raw),
            audit("sw090b",2438,data["S"],extra["S"],raw)]
    differences=[abs(a-b) for a,b in zip(blocks[0][0],blocks[1][0])]
    same(1000*(max(differences)-min(differences)),data["click_spread_ms"])
    assert max(differences)-min(differences)<=Q(5,1000)
    a,b=blocks[0][-1],blocks[1][-1]
    for x,y in zip([min(a)-max(b),max(a)-min(b)],data["difference_range"]):
        same(x,y)
    controls(blocks,data["controls"])
    print("Verified 9 click times, 2 raw pressure vectors, 82 local alignments, 1681 combinations.")
    print("All 19049 candidate centres and disjoint comparison counts agree.")
    print("Single reused encounter. No independent attribution or inference of causation.")


if __name__=="__main__":
    main()
