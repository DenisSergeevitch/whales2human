"""Exact phase sweep for stable acoustic cases on the 241 pair."""
import csv
import gzip
import hashlib
from bisect import bisect_left
from datetime import datetime, timezone
from itertools import product
from math import isfinite
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
TAGS = ["sw19_241a","sw19_241b"]
MINUTE = 60000


def require(ok, field):
    if not ok:
        raise ValueError(field)


def read(path, expected):
    p = ROOT/path
    require(hashlib.sha256(p.read_bytes()).hexdigest()==expected,path)
    with gzip.open(p,"rt",newline="") as f:
        yield from csv.DictReader(f)


def load():
    rows = {tag:[] for tag in TAGS}
    offsets = {tag:[] for tag in TAGS}
    for x in read("dc-blackfish-audit/extract/s2648r_audit_rc_buzz.csv.gz",
                  "68d88fb970c1ad06bb1cf91c164db3cca8798b9c39ae91916c93977f2cc6a52d"):
        tag = x["ind"]
        if x["label"]=="RC" and tag in TAGS:
            t,d,u = (float(x[k]) for k in ("GMTtime","duration","sfromtot"))
            require(all(map(isfinite,(t,d,u))) and d>=0,x)
            offsets[tag].append(round(t*1000)-round(u*1000))
            rows[tag].append((round(t*1000),round((t+d)*1000)))
    spans = {}
    for tag in TAGS:
        delta = max(offsets[tag])-min(offsets[tag])
        require(delta<=1,(tag,delta))
        merged = spans[tag] = []
        for start,end in sorted(rows[tag]):
            if merged and start<=merged[-1][1]:
                merged[-1][1] = max(merged[-1][1],end)
            else:
                merged.append([start,end])
        print(tag,"RC rows",len(rows[tag]),"spans",len(merged),"origin range ms",delta)
    cuts = []
    for row in read("tagged-course/norway/headings.csv.gz",
                    "40861bc52ad8806c68e23821bbb3bee837b227b464123b85f6d0d28b3433759b"):
        require(row["tag"]!=TAGS[1],"241b present")
        if row["tag"]==TAGS[0] and (row["sonar"]=="yes" or row["session"]!="Baseline"):
            stamp = datetime.fromisoformat(row["start_utc"]).replace(tzinfo=timezone.utc)
            cuts.append(round(1000*stamp.timestamp()))
    cut = min(cuts) if cuts else None
    print("241a first restricted minute",datetime.fromtimestamp(cut/1000,timezone.utc) if cut else "none")
    return [spans[k] for k in TAGS],cut


def add(field,lo,hi):
    """Add every integer in a closed interval to its residue class."""
    turns,left = divmod(hi-lo+1,MINUTE)
    field[0] += turns
    start = lo % MINUTE
    stop = start+left
    field[start] += 1
    if stop>=MINUTE:
        field[0] += 1
        stop -= MINUTE
    field[stop] -= 1


def grid(spans,r,cut,on_a):
    counts = np.zeros((2,MINUTE),dtype=np.int64)
    eligible = [0,0]
    for i,(begin,end) in enumerate(spans):
        lo,hi = max(begin+1,end)+r,end+MINUTE-r
        if cut is not None:
            hi = min(hi,cut-100000-(r if on_a else 0))
        next_start = spans[i+1][0] if i+1<len(spans) else None
        if next_start is not None:
            if 20000 <= next_start-end <= 120000:
                # The next start must be in [q+r, q-r+60000).
                a,b = max(lo,next_start-MINUTE+1+r),min(hi,next_start-r)
                if a<=b:
                    eligible[0] += 1
                    add(counts[0],a,b)
            hi = min(hi,next_start-MINUTE-r)
        if lo<=hi:
            eligible[1] += 1
            add(counts[1],lo,hi)
    total = counts.cumsum(axis=1)
    # For each fixed number of restarts keep a phase with most continuations.
    options = []
    for n in np.unique(total[0]):
        subset = np.flatnonzero(total[0]==n)
        p = int(subset[total[1,subset].argmax()])
        options.append((int(n),int(total[1,p]),p))
    return options, eligible, tuple(map(int,total.max(axis=1)))


def direct(spans,r,cut,on_a,phase):
    """Classify the actual neighboring spans at each q, up to censor."""
    starts = [s for s,e in spans]

    def classify(x):
        k = bisect_left(starts,x)
        if k==0 or not x-MINUTE<=spans[k-1][1]<=x:
            return None
        if k==len(starts) or starts[k]>=x+MINUTE:
            return k-1,1
        if 20000<=starts[k]-spans[k-1][1]<=120000:
            return k-1,0
        return None

    totals = [0,0]
    first = (starts[0]//MINUTE-1)*MINUTE + phase
    for q in range(first,spans[-1][1]+MINUTE+1,MINUTE):
        offsets = (-r,0,r)
        if cut is not None and any(q+80000+(d if on_a else 0)>cut-20000 for d in offsets):
            continue
        votes = {classify(q+d) for d in offsets}
        if len(votes)==1 and None not in votes:
            totals[votes.pop()[1]] += 1
    return tuple(totals)


def phase_check(spans,r,cut,on_a):
    """Extra check of restart maxima at decisive radii, without a sweep.
    On each phase test its first q at or after this ending. No other
    minute on that phase can fit at a positive radius.
    """
    counts = np.zeros(MINUTE,int)
    phases = np.arange(MINUTE)
    for (opening,e),(s,_) in zip(spans,spans[1:]):
        if not 20000 <= s-e <= 120000:
            continue
        q = e + (phases-e) % MINUTE
        valid = np.ones(MINUTE,bool)
        for t in (q-r,q+r):
            valid &= (opening<t) & (t-MINUTE<=e) & (e<=t) & (t<=s) & (s<t+MINUTE)
            if cut is not None:
                valid &= (t if on_a else q) + 100000 <= cut
        counts += valid
    return int(counts.max())


def solve(spans,r,cut,show=False):
    variants = [grid(rows,r,cut,i==0) for i,rows in enumerate(spans)]
    def key(options):
        pos,neg = (sum(p[k] for p in options) for k in (0,1))
        return min(pos,neg), pos+neg, pos, neg
    winner = max(product(*(v[0] for v in variants)),key=key)
    cap,_,pos,neg = key(winner)
    if show:
        print("radius_ms",r,"best_min",cap,"joint",pos,neg)
        for i,(n,m,p) in enumerate(winner):
            _, eligible, maxima = variants[i]
            if r>0 and (r==20000 or r%5000):
                require(phase_check(spans[i],r,cut,i==0)==maxima[0],"phase maximum")
            check = direct(spans[i],r,cut,i==0,p)
            require(check==(n,m),("direct",i,p,check,n,m))
            print(" ",TAGS[i],"possible spans",*eligible,"separate maxima",*maxima,
                  "phase ms",p,"joint choice",n,m)
    return cap


def boundary(spans,cut):
    for r in range(0,30001,5000):
        solve(spans,r,cut,True)
    lo,hi = -1,30001
    while hi-lo>1:
        mid = (hi+lo)//2
        if solve(spans,mid,cut)>=10:
            lo = mid
        else:
            hi = mid
    print("largest working radius ms",lo if lo>=0 else "none")
    if lo>=0:
        solve(spans,lo,cut,True)
    if hi<=30000:
        solve(spans,hi,cut,True)


if __name__=="__main__":
    spans,cut = load()
    # Exactly 40 s gives one stable restart instant at ±20 s.
    for seconds,expected in [(39,0),(40,1),(79,1),(80,0)]:
        trial = [[-1,0],[1000*seconds,1000*seconds+1]]
        require(grid(trial,20000,None,False)[1][0]==expected,seconds)
    print("all sessions")
    boundary(spans,None)
    print("with 241a restriction")
    boundary(spans,cut)
