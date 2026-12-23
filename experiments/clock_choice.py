"""Which of two clocks predicts the sixth mark?"""
import argparse
from collections import Counter
import csv
from datetime import datetime
from fractions import Fraction
from bisect import bisect_left, bisect_right
from hashlib import sha256
from math import isfinite, log
from pathlib import Path

import numpy as np


FILES = {
    "S01": ("%d/%m/%Y", "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"),
    "S02": ("%Y-%m-%d", "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"),
    "S782M": ("%m/%d/%Y", "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"),
    "S03": ("%Y%m%d", "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d"),
}


# Eligibility follows T-915 adapted to six marks, with exact fractions for ties.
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
            if key != "S03" and int(r["nClicks" if key=="S01" else "nclicks"]) < 6:
                counts["short"] += 1
                continue
            strings = [r[f"ICI{j}"] for j in range(1,6)]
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

            a,b,c,d,e = map(Fraction,strings)
            if a==b:
                counts["abstain"] += 1
                continue
            first,second = abs(d-a)+abs(d+e-a-b),abs(d-a)+abs(d+e-2*a)
            assert (first<second)==((b-a)*(2*(d+e)-3*a-b)>0)
            cut = (3*a+b)/(2*(b+c))
            direction = 1 if b>a else -1
            history = [log(a),log(b),log(c),log(a+b+c),0.,float(abs(a-b)/(a+b+c))]
            extra = [direction,log(cut),direction*log(cut)]
            cue = abs(log(a)-(log(b)+log(c))/2)
            rows.append((day,i,history+extra,cue,float(first<second),cut,
                         (d+e)/(b+c),first==second))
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



def compare(src,dst,bank,test,writer,details):
    _,_,x,u,t,_,ratios,_ = bank
    days,lines,z,v,y,cuts,_,ties = test
    dist = sorted(ratios)
    empirical = np.asarray([(bisect_left(dist,q) if sign<0 else len(dist)-bisect_right(dist,q))
                            /len(dist) for sign,q in zip(z[:,6],cuts)])
    dates = sorted(set(days))
    bydate = [np.flatnonzero(days==d) for d in dates]
    rotate = np.arange(len(days))
    for ix in bydate:
        rotate[ix] = np.roll(ix,-(len(ix)//2))
    initial,_ = fit(x[:,:6],t,z[:,:6],True)
    simple,_ = fit(np.c_[x[:,:6],u],t,np.c_[z[:,:6],v],True)
    base,_ = fit(x,t,z,True)
    cue,slope = fit(np.c_[x,u],t,np.c_[z,v],True)
    displaced,_ = fit(np.c_[x,u],t,np.c_[z,v[rotate]],True)
    predictions = np.c_[initial,simple,base,cue,displaced,empirical]
    for row,b,p in zip(lines,y,predictions):
        writer.writerow([src,dst,row,b,*p])
    losses = (predictions-y[:,None])**2
    daily = np.array([losses[ix].mean(0) for ix in bydate])
    if details:
        for day,ix,score in zip(dates,bydate,daily):
            print("date",src,dst,day,len(ix),*score)
    enough = len(y)>=30 and len(dates)>=5 and min(sum(y),len(y)-sum(y))>=8
    print("panel",src,dst,len(y),len(dates),int(sum(y)),int(sum(ties)),
          "supported" if enough else "sparse",round(float(slope),8),
          *(f"{m:.9f}" for m in daily.mean(0)))
    gain = daily[:,[2,4,5]]-daily[:,3,None]
    omit = (gain.sum(0)-gain)/(len(dates)-1)
    sample = np.random.default_rng(41924).integers(len(dates),size=(9999,len(dates)))
    lo,hi = np.quantile(gain[sample].mean(1),[.025,.975],axis=0)
    for h,label in enumerate(("base","rotation","empirical")):
        print("gain",label,*(f"{m:+.9f}" for m in (gain[:,h].mean(),lo[h],hi[h],
              min(omit[:,h]),max(omit[:,h]))),sum(gain[:,h]>0))
    for j in (2,4,5):
        i = np.argmax(losses[:,3]-losses[:,j])
        print("miss",j,lines[i],days[i],y[i],losses[i,3],losses[i,j])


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
