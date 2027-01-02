"""Expand the public phase table to seconds without opening any raw audio."""
from pathlib import Path
import math
import csv
import json
import hashlib
from decimal import Decimal as D

ROOT=Path(__file__).resolve().parent
DATA=ROOT.parent/"inputs"
TAGS=["sw15_090"+ch for ch in "abc"]


def read(name):
    with (DATA/name).open(encoding="utf-8-sig",newline="") as src:
        return list(csv.DictReader(src))


def timing():
    marks=read("S19A.csv")
    match=[r for r in read("coda-pairs.csv") if r["table"]=="S19A" and
           {int(r["line"]),int(r["other_line"])} & {2150,2438}]
    link,=match
    assert (link["line"],link["other_line"],link["together"])==("2150","2438","9")
    times=[]
    for i,tag in [(2150,'sw090a'),(2438,'sw090b')]:
        r=marks[i-2]
        assert r["Tag"].strip()==tag and int(r["nClicks"])==9
        times.append(D(r["TsTo"]))
    a,b=times
    windows={"A":(a-2,a+2),"B":(b-2,b+2)}
    for label,l,r,m,n in [("C",4786,4794,3336,3345),("C_wide",4782,4798,3332,3350)]:
        projected=[time-offset+shift for time,lo,hi in ((a,l,r),(b,m,n))
                   for offset in range(lo,hi+1) for shift in range(-2,3)]
        windows[label]=min(projected),max(projected)
    return windows


def build():
    span={r["tag"]:(int(r["on_whale_s"]),int(r["off_whale_s"])) for r in read("deployments.csv")}
    out={}
    rows=read("bouts.csv")
    assert len(rows)==4099
    for letter,tag in zip("ABC",TAGS,strict=True):
        first,last=span[tag]
        seconds={}
        for r in rows:
            if r["tag"]!=tag: continue
            for t in range(int(r["start_s"]),int(r["end_s"])):
                assert first<=t<last and t not in seconds
                seconds[t]=(r["phase"],r["phase_b"],r["tag_position"])
        assert len(seconds)==last-first
        out[letter]=seconds
    return out


def starts(sec,i):
    return [t for t,x in sorted(sec.items()) if x[i]=="descent" and t-1 in sec
            and sec[t-1][i]!="descent"]


def classify(sec,i,lo,hi):
    times=range(math.floor(lo),math.floor(hi)+1)
    assert all(t in sec for t in range(times.start-120,times.stop+120))
    onset=starts(sec,i)
    labels=sorted({sec[t][i] for t in times})
    flags=sorted({sec[t][2] for t in times})
    prev=max((j for j in onset if j<lo),default=None)
    after=min((j for j in onset if j>hi),default=None)
    status="other"
    selected=None
    if prev is not None and hi-prev<=120 and all(sec[t][i]=="descent" for t in range(prev,times.stop)):
        status,selected="prior",prev
    elif "descent" not in labels and after is not None and after-lo<=120:
        status,selected="later",after
    elif any(sec[t][i]=="descent" and any(t-120<=j<=t for j in onset) for t in times) or any(
            t<j<=t+120 for j in onset for t in times):
        status="ambiguous"
    return dict(range=[float(lo),float(hi)],phase=labels,position=flags,
                previous=prev,next=after,status=status,
                start_minus_mark=[float(selected-hi),float(selected-lo)] if selected is not None else None)


def within(t,candidates,lo,hi):
    return sorted(b for b in candidates if all(abs(t-k-b)<=120 for k in range(lo,hi+1)))


def controls(table,i,indexA):
    starts_by_tag={k:starts(sec,i) for k,sec in table.items()}
    active=lambda k,left,right: left in table[k] and right in table[k]
    results=[]
    for a in starts_by_tag["A"]:
        if a==indexA: continue
        if not (active("A",a-120,a+120) and active("B",a-1460-120,a-1438+120)
                and active("C",a-4802-120,a-4778+120)):
            results.append([a,"outside wear"])
            continue
        b=within(a,starts_by_tag["B"],1438,1460)
        c=within(a,starts_by_tag["C"],4778,4802)
        results.append([a,"eligible" if len(b)==1 else "multiple" if b else "unpaired",b,c])
    return results


def main():
    if not __debug__: raise RuntimeError("Enable assertions")
    for line in (ROOT/"inputs.sha256").read_text().splitlines():
        sha,name=line.split()
        assert hashlib.sha256((DATA/name).read_bytes()).hexdigest()==sha
    assert within(1000,[879,880,1120,1121],0,0)==[880,1120]
    assert within(1000,[880,1120],-1,1)==[]
    out={}
    windows=timing()
    table=build()
    for i,method in enumerate(["phase","phase_b"]):
        cases={k:classify(table[k[0]],i,*times) for k,times in windows.items()}
        prior=cases["A"]["previous"]
        assert cases["A"]["status"]=="prior"
        checks=controls(table,i,prior)
        out[method]=dict(event=cases,controls=checks)
        for label,x in cases.items():
            print(method,label,x["range"],x["phase"],x["position"],x["status"],x["previous"],x["next"],x["start_minus_mark"])
        print("Control table",checks)
    (ROOT/"results.json").write_text(json.dumps(out,indent=2)+"\n")


if __name__=="__main__":
    main()
