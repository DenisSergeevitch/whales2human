"""T02, #242. Reconstruct first eligible prefixes and predict another annotated click."""
import argparse
import csv
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
from itertools import accumulate
from math import exp, log, log1p, sqrt
from pathlib import Path
from statistics import mean

import xlrd

MS = 1_000_000
DEV = dict(zip("sw106a sw114b sw119a sw061b sw078a sw085a sw090a".split(),
               "20140416 20140424 20140429 20150302 20150319 20150326 20150331".split()))
DAYS = {**DEV, "sw103a": "20160412", "sw140a": "20180520", "sw140b": "20180520", "sw143a": "20180523"}
S01 = "S01/sperm-whale-dialogues.csv"
S19 = "S19A/retag.csv"
PINS = {f: h for h, f in (r.split() for r in Path(__file__).with_name("inputs.sha256").read_text().splitlines())}
PINS[S19] = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"


def emit(*args):
    print(*args, file=sys.stderr)


def ns(x):
    return round(Decimal(str(x))*10**9)


def group(items, key):
    bins = defaultdict(list)
    for it in items:
        bins[key(it)].append(it)
    return bins


@dataclass(frozen=True)
class Train:
    rec: str
    line: int
    role: int
    t: tuple

    @property
    def clock(self):
        return self.rec if "_Coda_" in self.rec else self.rec[:6]


def inputs(root):
    for f, h in sorted(PINS.items()):
        if f not in (S01, S19) and not f.startswith("S04/"):
            continue
        p = root/f
        if sha256(p.read_bytes()).hexdigest() != h:
            raise ValueError("Checksum mismatch for "+f)
        if f.startswith("S04/"):
            sh = xlrd.open_workbook(str(p)).sheet_by_index(0)
            if p.stem in {"sw140b_Coda_27","sw143a_Coda_8"} or not set(sh.col_values(1)[1:]) <= {0,1}:
                emit("skip sheet", p.stem, sh.nrows-1)
                continue
            for j in range(1,sh.nrows):
                r = sh.row_values(j)
                yield Train(p.stem,j+1,int(r[1]),tuple(ns(t) for t in r[4:] if t != ""))
        else:
            with p.open(encoding="utf-8-sig", newline="") as stream:
                for line,r in enumerate(csv.DictReader(stream),2):
                    if f==S01 and r["REC"][:6] not in DEV or f==S19 and r["Tag"]!="sw103a":
                        continue
                    gaps = (ns(r[f"ICI{i}"]) for i in range(1,int(r["nClicks"])))
                    yield Train(r["REC"],line,int(r["Whale"]),tuple(accumulate(gaps,initial=ns(r["TsTo"]))))


class Clock:
    def __init__(self, rows):
        self.events = sorted(((t,r,i) for r in rows for i,t in enumerate(r.t)),key=lambda e:e[0])
        self.t = [t for t,r,i in self.events]

    def others(self, r, start, end):
        lo,hi = bisect_left(self.t,start),bisect_right(self.t,end)
        return [(q,i) for _,q,i in self.events[lo:hi] if q!=r]


def sign(x):
    return int(x>0)-int(x<0)


@dataclass
class Case:
    b: Train
    k: int
    a: Train
    j: int
    phase: int
    pace: int
    earlier: int | None
    x: tuple
    clean: bool
    coverage: int
    rotated: tuple | None = None

    @property
    def date(self):
        return DAYS[self.b.rec[:6]]

    @property
    def y(self):
        return int(len(self.b.t)>self.k)


def decision(b, rows, rec_clock, tag_clock, counts):
    for i in range(2,len(b.t)):
        start,left,right = b.t[i-2:i+1]
        p,g = left-start,right-left
        if min(p,g)<30*MS or max(p,g)>300*MS or 5*max(p,g)>6*min(p,g):
            counts["irregular"] += 1
            continue
        other = rec_clock.others(b,left,right)
        if len(other)!=1:
            counts["crowded" if other else "empty"] += 1
            continue
        (a,j), = other
        tick = a.t[j]
        if min(tick-left,right-tick)<=2*MS or a.role==b.role:
            counts["edge or same role"] += 1
            continue
        if not j or a.t[j-1]>=left or not 30*MS<=tick-a.t[j-1]<=300*MS:
            counts["no qualifying prior A"] += 1
            continue
        h = tick-a.t[j-1]
        phase = sign(left+right-2*tick)
        pace = int(10*max(g,h)<=11*min(g,h))-int(4*max(g,h)>=5*min(g,h))
        earlier = sign(start+left-2*a.t[j-1]) if start<a.t[j-1]<left else None
        past = [q for q in rows if b.t[0]-10000*MS<=q.t[0]<b.t[0]]
        same = sum(q.role==b.role for q in past)
        # Leave the binary indicators unscaled. Use only times up to right.
        x = (1, *(int(min(i+1,8)==k) for k in range(3,9)), int(b.role==1),
             log(g/MS),log(g/p),log((b.t[1]-b.t[0])/MS),log((right-b.t[0])/MS),same,len(past)-same)
        disputed = b.rec[:6] in DEV and bool({b.line,a.line} & {2100,2152})
        clean = not disputed and all(not tag_clock.others(r,t-2*MS,min(right,t+2*MS))
                                     for r,times in ((a,a.t[j-1:j+1]),(b,b.t[i-2:i+1])) for t in times)
        # Coverage is only a retrospective screen, never a predictor.
        tail = max(r.t[-1] for r in rows if r!=b)-right
        return Case(b,i+1,a,j+1,phase,pace,earlier,x,clean,tail)
    return None


def collect(rows):
    clocks = {c:Clock(items) for c,items in group(rows,lambda r:r.clock).items()}
    rejected, status = defaultdict(Counter),defaultdict(Counter)
    for rec, seq in sorted(group(rows,lambda r:r.rec).items()):
        local = Clock(seq)
        accepted = []
        for b in seq:
            panel = DAYS[rec[:6]][:4]
            f = decision(b,seq,local,clocks[b.clock],rejected[panel])
            status[panel]["accepted" if f else "short" if len(b.t)<3 else "no match"] += 1
            if f:
                accepted.append(f)
        for subset in group(accepted,lambda c:min(c.k,8)).values():
            subset.sort(key=lambda c:(c.b.t[c.k-1],c.b.line))
            if len(subset)>1:
                for index,f in enumerate(subset):
                    prev = subset[index-1]
                    f.rotated = (prev.phase,prev.pace)
        yield from accepted
    for panel in sorted(status):
        emit(panel,dict(status[panel]),"position failures",dict(rejected[panel]))


def sigmoid(x):
    if x<0:
        return exp(x)/(1+exp(x))
    return 1/(1+exp(-x))


def solve(a,b):
    # The ridge-regularized Newton matrix is positive definite.
    n = len(b)
    for j in range(n):
        for i in range(j+1,n):
            ratio = a[i][j]/a[j][j]
            for k in range(j,n):
                a[i][k] -= ratio*a[j][k]
            b[i] -= ratio*b[j]
    for j in reversed(range(n)):
        b[j] = (b[j]-sum(a[j][k]*b[k] for k in range(j+1,n)))/a[j][j]
    return b


def dot(u,v):
    return sum(x*y for x,y in zip(u,v,strict=True))


def fit(train, test, position=False):
    loc = [mean(c.x[j] for c in train) for j in range(8,14)]
    scale = [sqrt(mean((c.x[j+8]-m)**2 for c in train)) or 1.0 for j,m in enumerate(loc)]
    def features(c):
        if position:
            return c.x[:7]
        return c.x[:8]+tuple((c.x[j+8]-m)/scale[j] for j,m in enumerate(loc))
    rows = [(features(c),c.y) for c in train]
    dim = len(rows[0][0])
    beta = [0.0]*dim

    def cost(w):
        loss = dot(w[1:],w[1:])/2
        for x,y in rows:
            z = dot(w,x)
            loss += max(z,0)-y*z+log1p(exp(-abs(z)))
        return loss

    for _ in range(60):
        grad = [0.0]+beta[1:]
        matrix = [[float(j==k and j>0) for k in range(dim)] for j in range(dim)]
        for x,y in rows:
            u = sigmoid(dot(beta,x))
            for j,v in enumerate(x):
                if v:
                    grad[j] += (u-y)*v
                    factor = v*u*(1-u)
                    for k,w in enumerate(x):
                        matrix[j][k] += factor*w
        if max(map(abs,grad))<1e-9:
            return [sigmoid(dot(beta,features(c))) for c in test]
        step = solve(matrix,grad)
        rate, initial = 1.0, cost(beta)
        while True:
            trial = [v-rate*d for v,d in zip(beta,step)]
            if cost(trial)<=initial+1e-10:
                beta = trial
                break
            rate /= 2
            if rate < 1e-10:
                raise ValueError("No descent")
    raise ValueError("Failed to converge")


def update(p,s):
    mult = 1.5**s
    return p*mult/(1-p+p*mult) if s else p


@dataclass
class Prediction:
    f: Case
    position: float
    base: float

    def probability(self,key):
        if key in ("position","base"):
            return getattr(self,key)
        changes = {"phase":self.f.phase, "pace":self.f.pace, "prior":self.f.earlier,
                   "revphase":-self.f.phase, "revpace":-self.f.pace}
        if self.f.rotated:
            changes["rotphase"],changes["rotpace"] = self.f.rotated
        return update(self.base,changes[key])

    def error(self,key):
        return (self.probability(key)-self.f.y)**2

    def as_row(self):
        f = self.f
        return (f.b.rec,f.b.line,f.k,f.a.line,f.j,f.y,f.phase,f.pace,
                *(f"{self.probability(k):.12f}" for k in ("position","base","phase","pace")),int(f.clean))


def predict(train,test):
    return [Prediction(f,p,b) for f,p,b in zip(test,fit(train,test,True),fit(train,test),strict=True)]


def folds(data):
    for day,test in sorted(group(data,lambda f:f.date).items()):
        yield from predict([f for f in data if f.date!=day],test)


def report(label,preds,more=()):
    if not preds:
        emit(label,"no scores")
        return
    grouped = group(preds,lambda r:r.f.date)
    def loss(key):
        return mean(mean(r.error(key) for r in rows) for rows in grouped.values())
    keys = ("position","base","phase","pace","revphase","revpace")+more
    emit(label,"n",len(preds),"days",len(grouped),"next",sum(r.f.y for r in preds),
         "changes",sum(bool(r.f.phase) for r in preds),sum(bool(r.f.pace) for r in preds),
         *(f"{key}={loss(key):.7f}" for key in keys),
         *(f"gain={loss('base')-loss(key):+.7f}" for key in ("phase","pace")))


def panel(name,preds):
    report(name,preds)
    for day,bucket in sorted(group(preds,lambda r:r.f.date).items()):
        report(day,bucket)
    for key in ("phase","pace"):
        gains = [(r.error("base")-r.error(key),r) for r in preds]
        emit(key,"wins holds losses",*(sum(sign(v)==s for v,r in gains) for s in (1,0,-1)))
        for pick in (min,max):
            g,r = pick(gains,key=lambda pair:pair[0])
            emit(key,"example",*r.as_row(),"gain",round(g,7))
    report("clean",[r for r in preds if r.f.clean])
    for ms in (600,1000):
        report(f"coverage{ms}",[r for r in preds if r.f.coverage>=ms*MS])
    report("role1",[r for r in preds if r.f.b.role==1])
    report("rotation",[r for r in preds if r.f.rotated],("rotphase","rotpace"))
    report("previous",[r for r in preds if r.f.earlier is not None],("prior",))
    for phase in (1,-1):
        opp = [r for r in preds if r.f.phase==phase and r.f.earlier==-phase]
        emit("switched to",phase,"next/total",sum(r.f.y for r in opp),len(opp))


def main(args):
    rows = list(inputs(args.root))
    cases = list(collect(rows))
    for year,items in sorted(group(rows,lambda r:DAYS[r.rec[:6]][:4]).items()):
        emit(year,"series",len(items),"clicks",sum(len(r.t) for r in items),
             "excerpts",len({r.rec for r in items}))
    dev = [f for f in cases if f.b.rec[:6] in DEV]
    transfer = [f for f in cases if f.b.rec[:6] not in DEV]
    a = list(folds(dev))
    b = predict(dev,transfer)
    if args.cases:
        for pred in a+b:
            print(*pred.as_row(),sep="\t")
    panel("S01",a)
    for d in sorted(DEV.values()):
        report("refit omit "+d,list(folds([f for f in dev if f.date!=d])))
    panel("S19A",[r for r in b if r.f.date=="20160412"])
    panel("S04",[r for r in b if r.f.date.startswith("2018")])
    if args.pairs:
        sys.path.insert(0,str(Path(__file__).resolve().parent))
        from mark_prefix import audit
        audit(args.root/S01,[(r.f.b.rec,r.f.b.line,r.f.k,r.base,r.probability("phase"),
                              r.probability("pace")) for r in a])


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root",type=Path)
    output = parser.add_mutually_exclusive_group()
    output.add_argument("--cases",action="store_true")
    output.add_argument("--pairs",action="store_true")
    main(parser.parse_args())
