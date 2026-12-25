"""T-789. Locate whole reciprocal codas before measuring pooled gaps."""
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from hashlib import sha256
from itertools import accumulate, combinations, pairwise, product
from pathlib import Path
from statistics import fmean, median
import sys

import xlrd

HERE = Path(__file__).resolve().parent
SEC = 30_000_000  # multiple of both 60 kHz samples and the 0.1 microsecond grid
MS = SEC//1000
CSV = {
    "S19A": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "S01": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
}
DISPUTED = {"sw140b_Coda_27", "sw143a_Coda_8"}


@dataclass(frozen=True)
class Call:
    rec: str
    row: int
    own: bool | None
    ident: int
    times: tuple
    pulse: float | None

    @property
    def tag(self):
        return self.rec[:6]


def catalogue(path, source):
    if sha256(path.read_bytes()).hexdigest() != CSV[source]:
        raise ValueError(path)
    with path.open(encoding="utf-8-sig") as f:
        for i,r in enumerate(csv.DictReader(f),2):
            n = int(r["nClicks"])
            gaps = [round(float(r.get(f"ICI{k}") or "0")*SEC) for k in range(1,n)]
            # A declared count can exceed the available columns. Such rows
            # have a zero in gaps and cannot anchor or support a link.
            marks = tuple(accumulate(gaps, initial=round(float(r["TsTo"])*SEC)))
            pulse = None
            if source == "S19A":
                assert r["Tag"] == r["REC"][:6]
                own = {"0.0":False,"1.0":True,"":None}[r["Focal"]]
                v = [float(r[f"IPI{k}"] or "0") for k in range(1,min(40,n)+1)]
                v = [x for x in v if 1 <= x <= 10]
                pulse = median(v) if len(v)>=3 else None
            else:
                own = r["Whale"] == "1"
            yield Call(r["REC"],i,own,int(r.get("IDN",0)),marks,pulse)


def may(folder):
    files = {}
    for manifest in ("inputs.sha256","sensor-shape.sha256"):
        for line in (HERE/manifest).read_text().splitlines():
            h,name = line.split()
            if name.endswith(".xls"):
                files[Path(name).name] = h
    assert len(files)==30
    for name,h in sorted(files.items()):
        path = folder/name
        if sha256(path.read_bytes()).hexdigest() != h:
            raise ValueError(name)
        sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
        for i in range(1,sheet.nrows):
            r = sheet.row_values(i)
            times = tuple(round(x*60000)*(SEC//60000) for x in r[4:] if x!="")
            assert len(times) == r[0]
            yield Call(path.stem,i+1,{1:True,0:False,"":None}[r[1]],0,times,None)


def pair_sets(rows,source):
    groups = defaultdict(list)
    bad = set()
    for r in rows:
        groups[r.rec if source=="S04" else r.tag].append(r)
    gaps = {r:tuple(b-a for a,b in pairwise(r.times)) for r in rows}
    pairs = {}
    for a,b in combinations(sorted(groups),2):
        if a[:5]!=b[:5] or a[5]==b[5]:
            continue
        pairs[a,b] = []
        for x,y in product(groups[a],groups[b]):
            p,q = gaps[x],gaps[y]
            if len(p)!=len(q) or len(p)<2 or min(p+q)<=0:
                continue
            err = max(abs(t-u) for t,u in zip(p,q))
            if err<2*MS:
                pairs[a,b].append((x,y,err))
                if x.own and y.own:
                    bad.update((x,y))
    return pairs,bad


def controls(x,y):
    def rotations(ts):
        g = tuple(v-u for u,v in pairwise(ts))
        return [tuple(accumulate(g[i:]+g[:i],initial=ts[0])) for i in range(len(g))]
    return [max(v-u for u,v in pairwise(sorted(a+b))) for a,b in product(rotations(x),rotations(y))]


def run(source, rows, tight=False):
    pairs,bad = pair_sets(rows,source)
    group = defaultdict(list)
    for c in rows:
        group[c.rec if source=="S04" else c.tag].append(c)
    def competing(c):
        return any(abs(p-q)<=2*MS for r in group[c.rec if source=="S04" else c.tag] if r!=c for p,q in product(c.times,r.times))
    def outside(x,y):
        lo,hi = min(x.times[0],y.times[0]),max(x.times[-1],y.times[-1])
        return any(r.times[0]<=hi and r.times[-1]>=lo for r in group[x.rec if source=="S04" else x.tag] if r not in (x,y))

    valid = sum(len(c.times)>=3 and all(v>u for u,v in pairwise(c.times)) for c in rows)
    print(source, "tight" if tight else "primary", "rows, positive, declared marks, unit pairs",
          len(rows),valid,sum(len(r.times) for r in rows),len(pairs))
    used = set()
    totals = Counter()
    for (a,b),pool in pairs.items():
        def delta(x,y):
            return y.times[0]-x.times[0]
        near = [(x,y) for x,y,e in pool if not tight or (len(x.times)>=4 and e<MS)]
        offsets = Counter(round(delta(x,y)/SEC) for x,y in near).most_common()
        totals["candidate"] += len(near)
        if not offsets or offsets[0][1]<5 or (len(offsets)>1 and offsets[0][1]==offsets[1][1]):
            continue
        anchor = offsets[0][0]*SEC
        cohort = [(x,y) for x,y in near if 2*abs(delta(x,y)-anchor)<=3*SEC]
        mult = Counter(r for pair in cohort for r in pair)
        links = [(x,y) for x,y in cohort if mult[x]==mult[y]==1]
        counts = Counter(anchor=1,in_band=len(cohort),unique=len(links))
        counts["decoy"] = sum(2*abs(delta(x,y)-anchor-shift*SEC)<=3*SEC
                              for shift in (-30,30) for x,y in near)
        directed = {}
        for x,y in links:
            reject = []
            if None in (x.own,y.own) or x.own==y.own:
                counts["credit"] += 1
                continue
            if source=="S19A" and ((x if x.own else y).ident in (0,9999)
                                   or "_" not in x.rec or "_" not in y.rec):
                reject.append("identity")
            if {x.rec,y.rec} & DISPUTED:
                reject.append("disputed")
            if x in bad or y in bad:
                reject.append("conflict")
            if competing(x) or competing(y):
                reject.append("crowded")
            counts[reject[0] if reject else ("A" if x.own else "B")] += 1
            directed[x,y] = reject
        candidates = []
        for (x,y),(u,v) in combinations(links,2):
            if x.rec!=u.rec or y.rec!=v.rec:
                continue
            if min(abs(delta(x,u)),abs(delta(y,v)))>2*SEC:
                continue
            counts["close"] += 1
            both = [(x,u),(y,v)]
            meet = all(max(j.times[0],k.times[0])<min(j.times[-1],k.times[-1]) for j,k in both)
            counts["overlap"] += int(meet)
            if (x,y) not in directed or (u,v) not in directed or x.own==u.own:
                continue
            counts["opposite"] += 1
            if not meet:
                continue
            counts["opposite_overlap"] += 1
            reason = directed[x,y] + directed[u,v]
            if source=="S19A" and (x if x.own else u).ident==(v if v.own else y).ident:
                reason.append("same ID")
            if any(max(j.times[-1],k.times[-1])-min(j.times[0],k.times[0])>2*SEC for j,k in both):
                reason.append("long")
            if any(outside(j,k) for j,k in both):
                reason.append("third")
            if reason:
                print("lost",a,b,x.row,u.row,y.row,v.row,*reason)
            else:
                candidates.append((x,u,y,v))
        for p in sorted(candidates,key=lambda z:(min(r.times[0] for r in z[:2]),[r.row for r in z])):
            if used.intersection(p):
                continue
            used.update(p)
            counts["retained"] += 1
            if source!="S19A":
                print("coverage",a,b,*[r.row for r in p])
                continue
            x,u,y,v = p
            signs = [j.pulse-k.pulse for j,k in [(x,u),(y,v)] if None not in (j.pulse,k.pulse)]
            passes = len(signs)==2 and min(map(abs,signs))>=.1-1e-12 and signs[0]*signs[1]>0
            label = "known" if a[:5]=="sw091" else "other"
            print(label,a,b,*[r.row for r in p],"wearer IDs",*[r.ident for r in p if r.own])
            print("pulse medians ms",*[r.pulse for r in p],"contrasts",signs,passes)
            # Post hoc source check following T-81. Use no clock alignment.
            lags = [delta(j,k)/MS for j,k in [(x,u),(y,v)]]
            print("post hoc T-81 lags, difference, allowance (ms)",*lags,
                  abs(lags[1]-lags[0]),2+.006*max(map(abs,lags)))
            for j,k in [(x,u),(y,v)]:
                z = controls(j.times,k.times)
                print(j.tag,"obs, mean, combinations, shorter, equal",z[0]/MS,fmean(z)/MS,len(z),
                      sum(w<z[0] for w in z),z.count(z[0]))
        print(a,b,dict(counts))
        totals.update(counts)
    print("totals",dict(totals))


if __name__ == "__main__":
    s19,s01,folder = map(Path,sys.argv[1:])
    for name,data in [("S19A",catalogue(s19,"S19A")),("S01",catalogue(s01,"S01")),("S04",may(folder))]:
        seq = list(data)
        for tighten in (False,True):
            run(name,seq,tighten)
