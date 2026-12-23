"""T-923. Test four fixed three-gap rules after controlling pairwise log-gap products."""
import argparse
from collections import Counter
import csv
from datetime import datetime
from decimal import Decimal
from hashlib import sha256
from itertools import combinations_with_replacement
from math import isfinite, log
from pathlib import Path

import numpy as np


FILES = {
    "S01": ("%d/%m/%Y", "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"),
    "S02": ("%Y-%m-%d", "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"),
    "S782M": ("%m/%d/%Y", "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"),
    "S03": ("%Y%m%d", "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d"),
}


def triple(a, x, y, z):
    u,v,w = map(log, (x,y,z))
    total = float(x+y+z)
    return (float((x-y)*(y-z)<0), -min(abs(u-v),abs(u-w),abs(v-w)),
            float(x<a<x+y), -max(abs(float(x)/total-1/3),abs(float(x+y)/total-2/3)))


# Eligibility follows T-915, retaining decimal gaps for the strict inequalities.
def read(key, path, forbidden, floor):
    fmt, digest = FILES[key]
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(path)
    counts = Counter()
    calendar, rows = set(), []
    with path.open(encoding="utf-8-sig") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            counts["rows"] += 1
            try:
                text = r["Date"].replace("-", "/") if key == "S01" else r["date"]
                day = datetime.strptime(text.strip(), fmt).date().isoformat()
            except ValueError:
                counts["invalid date"] += 1
                continue
            calendar.add(day)
            if day in forbidden:
                counts["overlap"] += 1
                continue
            if key != "S03" and int(r["nClicks" if key=="S01" else "nclicks"]) < 8:
                counts["short"] += 1
                continue
            strings = [r[f"ICI{j}"] for j in range(1,8)]
            try:
                gaps = list(map(float,strings))
                if not all(isfinite(x) and x>0 for x in gaps):
                    raise ValueError
            except ValueError:
                counts["bad gaps"] += 1
                continue
            if floor and min(gaps)<.010:
                counts["below 10 ms"] += 1
                continue
            a,b,c,d,e,f0,g = map(Decimal,strings)
            w = [*map(log,gaps[:4])]
            base = [*w,log(sum(gaps[:4])),abs(w[3]-w[2])]
            rows.append((day,i,base,triple(a,b,c,d),triple(a,e,f0,g)))
    count = Counter(v[0] for v in rows)
    keep = [r for r in rows if count[r[0]]>=2]
    print(key,dict(counts),"singleton",len(rows)-len(keep),"kept",len(keep),
          "dates",sum(v>=2 for v in count.values()))
    return tuple(map(np.asarray,zip(*keep))),calendar


def fit(x,y,z,clip):
    mean,std = x.mean(0),x.std(0)
    std[std<1e-12] = 1
    train = (x-mean)/std
    beta = np.linalg.solve(train.T@train + 10*np.eye(len(mean)), train.T@(y-y.mean()))
    pred = y.mean()+((z-mean)/std)@beta
    return (pred.clip(0,1) if clip else pred), beta[-1]


def poly(x,mean):
    v = x[:,:4]-mean
    return np.column_stack([x]+[v[:,i]*v[:,j] for i,j in combinations_with_replacement(range(4),2)])


def compare(src,dst,bank,test,writer,details):
    _,_,x,cues,targets = bank
    days,lines,z,hold,outcomes = test
    dates = sorted(set(days))
    bydate = [np.flatnonzero(days==d) for d in dates]
    rotate = np.arange(len(days))
    for ix in bydate:
        rotate[ix] = np.roll(ix,-(len(ix)//2))
    xx,zz = (poly(a,x[:,:4].mean(0)) for a in (x,z))
    for j,key in enumerate(("turn","compression","threshold","grid")):
        binary = j in (0,2)
        u,t,v,y = cues[:,j],targets[:,j],hold[:,j],outcomes[:,j]
        naive = np.full(len(y),t.mean() if binary else np.median(t))
        base,_ = fit(xx,t,zz,binary)
        cue,slope = fit(np.c_[xx,u],t,np.c_[zz,v],binary)
        displaced,_ = fit(np.c_[xx,u],t,np.c_[zz,v[rotate]],binary)
        original,_ = fit(x,t,z,binary)
        simple,_ = fit(np.c_[x,u],t,np.c_[z,v],binary)
        predictions = np.c_[base,cue,naive,displaced,original,simple]
        for row,b,p in zip(lines,y,predictions):
            writer.writerow([src,dst,key,row,b,*p[:4]])
        err = predictions-y[:,None]
        losses = err**2 if binary else abs(err)
        daily = np.array([losses[ix].mean(0) for ix in bydate])
        if details:
            for day,ix,score in zip(dates,bydate,daily):
                print("date",src,dst,key,day,len(ix),*score)
        enough = len(y)>=30 and len(dates)>=5 and (not binary or min(sum(y),len(y)-sum(y))>=8)
        print("panel",src,dst,key,len(y),len(dates),int(y.sum()) if binary else "-",
              "supported" if enough else "sparse",round(float(slope),8),
              *(f"{m:.9f}" for m in daily.mean(0)))
        gain = daily[:,[0,2,3]]-daily[:,1,None]
        omit = (gain.sum(0)-gain)/(len(dates)-1)
        sample = np.random.default_rng(41915).integers(len(dates),size=(9999,len(dates)))
        lo,hi = np.quantile(gain[sample].mean(1),[.025,.975],axis=0)
        for h,label in enumerate(("base","constant","rotation")):
            print("gain",label,*(f"{m:+.9f}" for m in (gain[:,h].mean(),lo[h],hi[h],
                  min(omit[:,h]),max(omit[:,h]))),sum(gain[:,h]>0))
        i = np.argmax(losses[:,1]-losses[:,2])
        print("miss",lines[i],days[i],y[i],losses[i,1],losses[i,2])


if __name__=="__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("inputs",nargs=4,type=Path)
    p.add_argument("output",type=Path)
    p.add_argument("--floor",action="store_true")
    p.add_argument("--dates",action="store_true")
    args = p.parse_args()
    archive,calendar = {},{}
    for key,path in zip(FILES,args.inputs):
        forbidden = calendar["S02"] if key=="S03" else set()
        archive[key],calendar[key] = read(key,path,forbidden,args.floor)
    with args.output.open("x",newline="") as f:
        writer = csv.writer(f,delimiter="\t")
        for src in ("S01","S02"):
            for dst in archive:
                if src!=dst:
                    compare(src,dst,archive[src],archive[dst],writer,args.dates)
