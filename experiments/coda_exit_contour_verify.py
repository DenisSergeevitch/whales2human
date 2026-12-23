"""Independent pressure-index join with Decimal clocks and vectorized link audit."""
import argparse
import csv
import hashlib
from collections import defaultdict, Counter
from decimal import Decimal as D
from itertools import combinations
from pathlib import Path
from statistics import median
import numpy as np

SELECTED={"106b":"2014-04-16","114b":"2014-04-24","119b":"2014-04-29",
          "061b":"2015-03-02","078c":"2015-03-19","085a":"2015-03-26","090b":"2015-03-31"}
ALTERNATE={"106a":"106b","114a":"114b","119a":"119b","078a":"078c","078b":"078c","090a":"090b"}
ALL={**SELECTED,**{a:SELECTED[b] for a,b in ALTERNATE.items()}}

def parse(dialogues):
    assert hashlib.sha256(dialogues.read_bytes()).hexdigest()=="1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
    by_tag=defaultdict(list);by_rec=defaultdict(list)
    with dialogues.open(newline="",encoding="utf-8-sig") as f:
        for i,r in enumerate(csv.DictReader(f),2):
            rec=r["REC"];tag=rec[2:6]
            if tag not in ALL:continue
            n=int(r["nClicks"]);g=[D(r[f"ICI{k}"]) for k in range(1,n)]
            assert all(x>0 for x in g)
            t=D(r["TsTo"]); times=[t+sum(g[:j]) for j in range(n)]
            c=dict(i=i,rec=rec,tag=tag,role=int(r["Whale"]),times=times,g=g)
            by_tag[tag].append(c);by_rec[rec].append(c)
    conflicts=set()
    for rec,cs in by_rec.items():
        marks=sorted((t,c["i"]) for c in cs for t in c["times"])
        clock=np.array([float(t) for t,_ in marks])
        for c in cs:
            if len(c["times"])<5:continue
            for t in c["times"][:5]:
                x=float(t)
                lo,hi=np.searchsorted(clock,[x-.002000001,x+.002000001])
                if any(j!=c["i"] and abs(u-t)<=D(".002") for u,j in marks[lo:hi]):
                    conflicts.add(c["i"]);break
    return by_tag,conflicts

def cross_tag(tags):
    mapped=defaultdict(list);modes=[]
    for a,b in combinations(sorted(tags),2):
        if ALL[a]!=ALL[b]:continue
        X=[c for c in tags[a] if len(c["times"])>=5]
        Y=[c for c in tags[b] if len(c["times"])>=5]
        if not X or not Y:continue
        gx=np.array([[int(v*10_000_000) for v in x["g"][:4]] for x in X])
        gy=np.array([[int(v*10_000_000) for v in y["g"][:4]] for y in Y])
        delta=np.max(abs(gx[:,None]-gy[None,:]),axis=2)
        bins=defaultdict(list)
        for i,j in np.argwhere(delta<=20000):
            x,y=X[i],Y[j]
            offset=y["times"][0]-x["times"][0]
            key=int((offset+D(".5"))//1)
            # Decimal // truncates toward zero; exact floor for negative offsets.
            if D(key)>offset+D(".5"):key-=1
            bins[key].append((x,y))
        if not bins:continue
        mx=max(map(len,bins.values()))
        best=[k for k,v in bins.items() if len(v)==mx]
        if mx<5 or len(best)!=1:continue
        pairs=bins[best[0]]
        nx=Counter(x["i"] for x,y in pairs);ny=Counter(y["i"] for x,y in pairs)
        passed=[(x,y) for x,y in pairs if nx[x["i"]]==ny[y["i"]]==1]
        modes.append((a,b,best[0],len(pairs),len(passed)))
        for x,y in passed:
            mapped[x["i"]].append(y);mapped[y["i"]].append(x)
    return mapped,modes

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dialogues",required=True,type=Path)
    parser.add_argument("--windows",required=True,type=Path)
    parser.add_argument("--events",required=True,type=Path)
    args=parser.parse_args()
    tags,conflicts=parse(args.dialogues)
    mapped,modes=cross_tag(tags)
    print("Independently linked bins",modes)
    assert hashlib.sha256(args.windows.read_bytes()).hexdigest()=="71ebb24a1c571dc862165ef97cfc51cf1e87cfc851c9f083cb22efc680253c2a"
    counts=Counter();pairs={}
    with args.windows.open(newline="") as f:
        for w in csv.DictReader(f):
            tag=w["tag"];counts["index_total"]+=1
            if tag not in SELECTED:counts["not_development"]+=1;continue
            counts["development"]+=1
            if w["check_tail"]!="0" or abs(D(w["duration_seconds"])-210)>D(".001"):
                counts["merged_or_tail"]+=1;continue
            counts["eligible_windows"]+=1
            end=D(w["end_seconds_exclusive"])-120
            assert end==D(w["start_seconds"])+90
            # A different join: measure lead times directly in Decimal.
            candidates={"far":[],"near":[]}
            for c in tags[tag]:
                if c["role"]!=2 or len(c["times"])<5:continue
                first=end-c["times"][0]; fifth=end-c["times"][4]
                name="far" if first<=60 and fifth>35 else "near" if first<=30 and fifth>5 else ""
                if not name:continue
                counts[name+"_prefixes"]+=1
                if c["i"] in conflicts:counts[name+"_conflicts"]+=1;continue
                candidates[name].append(c)
            for name,cs in candidates.items():
                if cs:counts[name+"_windows"]+=1
            if not all(candidates.values()):continue
            counts["both"]+=1
            far,near=[sorted(candidates[k],key=lambda c:(c["times"][4],c["i"]))[-1] for k in ("far","near")]
            if far["rec"]!=near["rec"]:counts["REC_mismatch"]+=1;continue
            def focal(c):
                q=mapped[c["i"]]
                if len(q)==1 and q[0]["role"]==1 and q[0]["i"] not in conflicts:return q[0]["tag"]
                return ""
            x,y=focal(far),focal(near)
            if x and x==y:counts["two_tag"]+=1
            counts["pairs"]+=1
            pairs[w["window_id"]]=(far,near,end,x,y)
    with args.events.open(newline="") as f:
        ref={r["window"]:r for r in csv.DictReader(f)}
    assert set(pairs)==set(ref)
    for k,(far,near,end,x,y) in pairs.items():
        r=ref[k];assert (far["i"],near["i"])==(int(r["far_row"]),int(r["near_row"]))
        assert (r["far_link"],r["near_link"])==(x,y)
        assert r["two_tag"]==str(bool(x and x==y))
        for name,c in (("far",far),("near",near)):
            assert abs(float(end-c["times"][4])-float(r[name+"_lead"]))<1e-8
            ratio=c["g"][3]/median(c["g"][:3]);assert abs(float(ratio)-float(r[name+"_ratio"]))<1e-10
    print("Independent counts",dict(counts))
    print("Verified",len(ref),"paired pressure exits and all candidate source-link labels/contour ratios; no model fit permitted by frozen support rule.")

if __name__=="__main__":main()
