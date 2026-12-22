"""T-1549. Opposing trends before B returns. Reuse T-1518 input checks and copy screen."""
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from hashlib import sha256
from itertools import accumulate
from pathlib import Path
from statistics import mean, median
import sys

import xlrd

MS = 1_000_000


@dataclass(frozen=True)
class Row:
    record: str
    number: int
    role: str
    marks: tuple

    def gaps(self):
        return tuple(b-a for a,b in zip(self.marks,self.marks[1:]))


def ns(x):
    return round(float(x)*1_000_000_000)


def load(source, path):
    rows = []
    for line in Path("experiments/inputs.sha256").read_text().splitlines():
        pin, name = line.split()
        if source=="S01" and name=="S01/sperm-whale-dialogues.csv":
            p = path
        elif source=="S04" and name.startswith("S04/") and name.endswith(".xls"):
            p = path/Path(name).name
        else:
            continue
        if sha256(p.read_bytes()).hexdigest()!=pin:
            raise ValueError(name)
        if source=="S01":
            with p.open(encoding="utf-8-sig") as f:
                for i,r in enumerate(csv.DictReader(f),2):
                    g = [ns(r["ICI"+str(j)]) for j in range(1,int(r["nClicks"]))]
                    t = tuple(accumulate(g,initial=ns(r["TsTo"])))
                    rows.append(Row(r["REC"],i,r["Whale"],t))
        else:
            s = xlrd.open_workbook(str(p)).sheet_by_index(0)
            for i in range(1,s.nrows):
                t = tuple(ns(x) for x in s.row_values(i)[4:] if x!="")
                if len(t)>1:
                    rows.append(Row(p.stem,i+1,str(s.cell_value(i,1)),t))
    return rows


def breaks(rows):
    groups = defaultdict(list)
    bad = set()
    for x in rows:
        pool = groups[x.record[:5],len(x.marks)]
        for y in pool:
            if x.record[:6]==y.record[:6]:
                continue
            if all(abs(i-j)<=2*MS for i,j in zip(x.gaps(),y.gaps())):
                bad.update([x,y])
        pool.append(x)
    return bad


def select(rows, bad, trimmed):
    by_file = defaultdict(list)
    for r in rows:
        if not r.role or not r.gaps() or min(r.gaps())<=0:
            bad.add(r)
        by_file[r.record].append(r)
    eligible = defaultdict(list)
    flow = Counter()
    follow = Counter()
    for rec, group in sorted(by_file.items()):
        seq = sorted(group,key=lambda r:r.marks[0])
        for j,a in enumerate(seq):
            if a in bad:
                flow["break"] += 1
                continue
            if not j or seq[j-1] in bad or a.role==seq[j-1].role:
                flow["no_B"] += 1
                continue
            b = seq[j-1]
            if b.marks[-1]>=a.marks[0]:
                flow["overlap"] += 1
                continue
            past = {}
            for p in reversed(seq[:j-1]):
                if p in bad or a.marks[0]-p.marks[0]>30_000*MS:
                    break
                past.setdefault(p.role,p)
                if a.role in past and b.role in past:
                    break
            if a.role not in past or b.role not in past:
                flow["history"] += 1
                continue
            prior_a,prior_b = past[a.role],past[b.role]
            if prior_a.marks[-1]>=a.marks[0] or prior_b.marks[-1]>=b.marks[0]:
                flow["unfinished"] += 1
                continue
            ma,mb = median(a.gaps()),median(b.gaps())
            da,db = ma-median(prior_a.gaps()),mb-median(prior_b.gaps())
            if da==0 or db==0:
                flow["flat"] += 1
                continue
            first = b.gaps()[0]
            if trimmed and not 100*MS<=first<=500*MS:
                flow["outside"] += 1
                continue
            cell = (int(db>0),first>200*MS,ma+mb>400*MS,
                    a.marks[0]-prior_b.marks[0]>5000*MS)
            flag = int(da>0)
            if j+1==len(seq):
                reason = "tail"
            else:
                c = seq[j+1]
                reason = ("break_next" if c in bad else "other" if c.role!=b.role else
                          "begun" if c.marks[0]<=a.marks[-1] else
                          "late" if c.marks[0]-a.marks[-1]>4000*MS else "scored")
            follow[flag,reason] += 1
            flow[reason] += 1
            if reason=="scored":
                gap = c.gaps()[0]
                loc = (rec,prior_a.number,prior_b.number,b.number,a.number,c.number)
                eligible[rec].append((loc,cell,flag,int(gap>first),int(gap==first)))
    assert sum(flow.values())==len(rows)
    print("flow",dict(flow))
    print("follow",dict(follow))
    return [(rec[:5],*case,alt[2]) for rec,g in eligible.items()
            for case,alt in zip(g,g[1:]+g[:1])]


def report(panel, trim, cases):
    by_date = []
    disagreements = Counter()
    counts = Counter()
    for day in sorted({x[0] for x in cases}):
        train = defaultdict(Counter)
        for d,loc,cell,flag,y,tie,z in cases:
            if d!=day:
                for j,sign in enumerate((-1,flag,z)):
                    train[cell,j,sign][y] += 1
        losses = []
        for d,loc,cell,flag,y,tie,z in cases:
            if d!=day:
                continue
            base = train[cell,0,-1]
            p = (1+base[1])/(2+sum(base.values()))
            probs = [p]
            for j,sign in ((1,flag),(2,z)):
                t = train[cell,j,sign]
                probs.append((4*p+t[1])/(4+sum(t.values())))
            probs.append(1-cell[0])
            if flag!=cell[0]:
                disagreements[d] += 1
                counts["A_up"] += flag
                counts["tie"] += tie
                counts["A_correct"] += int(not tie and flag==y)
            counts["flipped"] += int(flag!=z)
            counts["unsupported"] += int(not base)
            counts["longer"] += y
            losses.append([(y-q)**2 for q in probs])
            print("case",panel,trim,day,*loc,cell[0],flag,z,y,tie,
                  *(f"{p:.8f}" for p in probs))
        by_date.append(list(map(mean,zip(*losses))))
        print("day",panel,trim,day,len(losses),*(f"{u:.8f}" for u in by_date[-1]))
    print("counts",panel,trim,len(cases),dict(disagreements),dict(counts))
    print("means",panel,trim,*(f"{mean(a):.8f}" for a in zip(*by_date)))
    for k in (0,2):
        delta = [v[k]-v[1] for v in by_date]
        if len(delta)>1:
            drop = [(sum(delta)-x)/(len(delta)-1) for x in delta]
            print("omit",panel,trim,k,min(drop),max(drop))


if __name__=="__main__":
    for panel,fn in zip(("S01","S04"),sys.argv[1:],strict=True):
        data = load(panel,Path(fn))
        disputed = breaks(data)
        print("source",panel,len(data),len(disputed))
        for trim in (0,1):
            report(panel,trim,select(data,disputed.copy(),trim))
