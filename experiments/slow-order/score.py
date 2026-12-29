"""Compare each actual slow tick with itself after swapping adjacent gaps."""
from bisect import bisect_left, bisect_right
from collections import Counter,defaultdict
import csv
from datetime import date
from decimal import Decimal
import gzip
from hashlib import sha256
from pathlib import Path
from typing import NamedTuple

import numpy as np

DIR = Path(__file__).resolve().parent.parent/"slow-click-beat"
HASHES = {
    2022:"b459c98370799867d469e9363ed50272d5def355b055f42f819ba137210bd2ce",
    2023:"e84af8395ad67c753463fc17863475c7da119f752bd1844973521724a5347f0c",
    2024:"9f0632a58603fa148914918e3f6c56a811c26bac0718bfbc718fa5afd4386128",
}
S = 10000


class Case(NamedTuple):
    year: int
    rec: str
    day: date
    number: str
    bearing: str
    slow: tuple
    hunt: tuple

    @property
    def bout(self):
        return self.rec,self.bearing,self.slow


class Tick(NamedTuple):
    row: int
    j: int
    week: tuple
    rec: str
    bout: tuple
    s: int
    swap: int
    z: float
    backing: bool
    single: bool

    def design(self):
        d = (self.swap-self.s)/S
        return abs(d),self.z,d


def times(s):
    stamps = [Decimal(z)*S for z in s.split()]
    assert all(x==int(x) for x in stamps) and all(x<y for x,y in zip(stamps,stamps[1:]))
    return tuple(map(int,stamps))


def read():
    rows = []
    for y,expected in HASHES.items():
        path = DIR/f"trains-{y}.csv.gz"
        if sha256(path.read_bytes()).hexdigest()!=expected:
            raise ValueError(path.name)
        with gzip.open(path,"rt") as stream:
            for r in csv.DictReader(stream):
                rec = r["recording"]
                d = date.fromisoformat(rec.split(".")[1][:8])
                rows.append(Case(y,rec,d,r["case"],r["caller"],
                                 times(r["slow_clicks"]),times(r["hunting_clicks"])))
    assert len({(c.rec,c.number) for c in rows})==len(rows)
    return rows


def backed(s,j):
    return j in (0,len(s)-1) or abs(2*s[j]-s[j-1]-s[j+1])>2


def select(rows):
    count = Counter(c.bout for c in rows)
    competitors = defaultdict(set)
    for c in rows:
        competitors[c.rec].add(c.bout)
    loss = defaultdict(Counter)
    selected = []
    for i,c in enumerate(rows):
        discarded = loss[c.year]
        others = {t for bout in competitors[c.rec]-{c.bout} for t in bout[-1]}
        for j in range(1,len(c.slow)-1):
            p,s,n = c.slow[j-1:j+2]
            left,right = s-p,n-s
            swap = p+n-s
            if not S//4<=abs(s-swap)<=S:
                discarded["offset"]+=1
            elif min(left,right)<5*S:
                discarded["short"]+=1
            elif any(min(abs(s-t),abs(swap-t))<=5*S for t in others):
                discarded["other"]+=1
            else:
                assert backed(c.slow,j)
                z = (max(0,2*S-abs(right-6*S))-max(0,2*S-abs(left-6*S)))/S
                endpoints = backed(c.slow,j-1) and backed(c.slow,j+1)
                selected.append(Tick(i,j,c.day.isocalendar()[:2],c.rec,c.bout,s,swap,
                                     z,endpoints,count[c.bout]==1))
                discarded["eligible"]+=1
    for y in sorted(loss):
        print(y,dict(loss[y]))
    return selected


def weights(sample):
    recs,events = defaultdict(set),defaultdict(set)
    multiplicity = Counter()
    for t in sample:
        recs[t.week].add(t.rec)
        events[t.rec].add((t.bout,t.j))
        multiplicity[t.bout,t.j]+=1
    w = np.array([1/(len(recs)*len(recs[t.week])*len(events[t.rec])*multiplicity[t.bout,t.j])
                  for t in sample])
    assert np.isclose(w.sum(),1)
    return w


def windows(t):
    return [(x+i*S,x+j*S) for i,j in ((2,4),(-4,-2)) for x in (t.s,t.swap)] + [
            (x,x+S//4) for x in (t.s,t.swap)]


def counts(sample,lists):
    def marks(i,a,b):
        h = lists[i]
        return bisect_left(h,b)-bisect_left(h,a)
    return np.array([[marks(t.row,a,b) for a,b in windows(t)] for t in sample])


def effects(n):
    a,b,c,d,e,f = n.T
    return b-a,d-c,b-a-d+c,f-e


def solve(x,y,w):
    coef,_,rank,_ = np.linalg.lstsq(x*np.sqrt(w[:,None]),y*np.sqrt(w),rcond=1.e-10)
    if rank<x.shape[1]:
        raise ValueError("rank")
    return coef


def profile(sample,lists,label,rows=None):
    X = np.array([t.design() for t in sample])
    w = weights(sample)
    n = counts(sample,lists)
    A,C,Y,immediate = effects(n)
    beta,gamma,eta = solve(X,Y,w)
    raw = solve(X[:,[0,2]],A,w)[0]
    weeks = sorted({t.week for t in sample})
    print(label,len(sample),"cases",len({t.row for t in sample}),"weeks",len(weeks),
          f"beta={beta:+.6f} prior={gamma:+.6f} signed={eta:+.6f} raw={raw:+.6f}")
    print("totals actual,swap P B immediate",*n.sum(axis=0),
          f"unique seconds={X[:,0].sum():.4f} shared={(2-X[:,0]).sum():.4f}")
    if rows is None:
        return beta
    residual = X[:,0]-X[:,1:]@solve(X[:,1:],X[:,0],w)
    remaining = w@(residual**2)/(w@(X[:,0]**2))
    print("ticks",len({(t.bout,t.j) for t in sample}),"bouts",len({t.bout for t in sample}),
          "recordings",len({t.rec for t in sample}),
          "days",len({t.rec.split(".")[1][:8] for t in sample}))
    print(f"residual x2={remaining:.6f} first quarter loss={w@immediate:+.6f}")
    numbers = []
    for sign in [-1,1]:
        ix = sign*X[:,2]>0
        ws = weights([t for t,ok in zip(sample,ix) if ok])
        numbers.append(sum(ix))
        print("swap sign",sign,sum(ix),"A,C,Y per unique second",
              *(f"{ws@y[ix]/(ws@X[ix,0]):+.6f}" for y in (A,C,Y)))
    omit = []
    for week in weeks:
        ix = np.array([t.week!=week for t in sample])
        ww = weights([t for t in sample if t.week!=week])
        omit.append(solve(X[ix],Y[ix],ww)[0])
    se = np.std(omit)*np.sqrt(len(omit)-1)
    print(f"SE={se:.6f} range={beta-1.96*se:+.6f},{beta+1.96*se:+.6f}",
          f"deletions={min(omit):+.6f},{max(omit):+.6f}")
    for j,t in enumerate(sample):
        if A[j]<0 and Y[j]<0:
            print("counterexample",t.rec,"case",rows[t.row].number,
                  "tick from 1",t.j+1,"counts",*n[j])
            break
    supported = len(weeks)>=25 and len(sample)>=400 and min(numbers)>=100 and remaining>=.25
    succeeds = beta>=.1 and beta>1.96*se and min(omit)>0 and raw>0
    return beta,supported,succeeds


def transfer(sample,rows):
    X = np.array([t.design() for t in sample])
    w = weights(sample)
    for lag in range(11):
        def decrement(t,a,b):
            return -sum(max(0,min(b,k+(lag+2)*S)-max(a,k+lag*S))
                        for k in rows[t.row].slow)/S
        n = np.array([[decrement(t,a,b) for a,b in windows(t)] for t in sample])
        _,_,Y,_ = effects(n)
        coeff = solve(X,Y,w)
        if lag==2:
            extra = Y-X[:,0]-X[:,1]
            print("older ticks: affected rows",sum(abs(extra)>1.e-10),
                  f"largest difference {max(abs(extra)):.6f}")
        print("lag",lag,*(f"{v:+.6f}" for v in coeff))


def plant(sample,rows,base):
    rng = np.random.default_rng(3799)
    candidates = {}
    for i,c in enumerate(rows):
        if c.year==2023:
            continue
        candidates[i] = np.array([j for j,h in enumerate(c.hunt)
                                  if any(s+2*S<=h<s+4*S for s in c.slow)],dtype=int)
    retained,fixed,lost = [],[],[]
    caseids = {t.row for t in sample}
    fixed_x = np.array([t.design() for t in sample])
    w = weights(sample)
    for _ in range(200):
        new,drop = {},set()
        for i,marks in candidates.items():
            removal = marks[rng.random(len(marks))<.25]
            if i not in caseids:
                continue
            c = rows[i]
            h = np.delete(c.hunt,removal).tolist()
            new[i] = h
            if bisect_right(h,c.slow[-1])-bisect_left(h,c.slow[0])<15:
                drop.add(i)
        lost.append(len(drop))
        Y = effects(counts(sample,new))[2]
        fixed.append(solve(fixed_x,Y,w)[0])
        ix = np.array([t.row not in drop for t in sample])
        keep = [t for t in sample if t.row not in drop]
        try:
            retained.append(solve(fixed_x[ix],Y[ix],weights(keep))[0])
        except ValueError:
            pass
    print(f"mean cases lost={np.mean(lost):.3f}")
    for label,x in (("fixed",fixed),("requalify",retained)):
        print("plant",label,"runs",len(x),f"mean gain={np.mean(x)-base:+.6f}",
              f"fraction >=.10={np.mean(np.array(x)>=.10):.4f}")


if __name__=="__main__":
    rows = read()
    full = select(rows)
    hunts = [c.hunt for c in rows]
    sample = [t for t in full if rows[t.row].year!=2023]
    base,ok,gate = profile(sample,hunts,"primary",rows)
    by = {y:profile([t for t in full if rows[t.row].year==y],hunts,y) for y in HASHES}
    gate = gate and by[2022]>0 and by[2024]>0
    print("undecided" if not ok else ("passes" if gate else "misses"))
    profile([t for t in sample if t.backing],hunts,"both neighbors backed")
    profile([t for t in sample if t.single],hunts,"single")
    transfer(sample,rows)
    plant(sample,rows,base)
