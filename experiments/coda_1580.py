"""Forecast width for total duration. Adapted T-1549 main source reader and copy test."""
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from hashlib import sha256
from itertools import accumulate
from pathlib import Path
from statistics import mean
from fractions import Fraction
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


def duration(row):
    return row.marks[-1]-row.marks[0]


def shape(row):
    m = row.marks
    return Fraction(m[len(m)//2]+m[(len(m)-1)//2]-2*m[0], 2*duration(row))


def cases(rows, bad):
    files = defaultdict(list)
    for row in rows:
        if not row.role or not row.gaps() or min(row.gaps())<=0:
            bad.add(row)
        files[row.record].append(row)
    flow, follow = Counter(), Counter()
    dates = defaultdict(list)
    for rec,group in sorted(files.items()):
        seq = sorted(group,key=lambda r:r.marks[0])
        for j,a in enumerate(seq):
            if a in bad or len(a.marks)<3:
                flow["invalid"] += 1
                continue
            if not j or seq[j-1] in bad or a.role==seq[j-1].role:
                flow["no_B"] += 1
                continue
            b = seq[j-1]
            if b.marks[-1]>=a.marks[0]:
                flow["overlap"] += 1
                continue
            older = None
            for p in reversed(seq[:j-1]):
                if p in bad or a.marks[0]-p.marks[0]>30_000*MS:
                    break
                if p.role==a.role:
                    older = p
                    break
            if older is None or len(older.marks)<3 or older.marks[-1]>=a.marks[0]:
                flow["history"] += 1
                continue
            flag = int(abs(shape(a)-shape(older))>Fraction(1,10))
            cell = (int(len(b.marks)>5), int(duration(b)>1000*MS),
                    int(a.marks[-1]-b.marks[0]>2000*MS))
            if j+1==len(seq):
                reason = "tail"
            else:
                c = seq[j+1]
                wait = c.marks[0]-a.marks[-1]
                reason = ("break" if c in bad else "other" if c.role!=b.role else
                          "begun" if wait<=0 else "late" if wait>4000*MS else "ok")
            flow[reason] += 1
            follow[flag,reason] += 1
            if reason=="ok":
                loc = rec,older.number,b.number,a.number,c.number
                dates[rec[:5]].append((cell,flag,duration(c)-duration(b),loc))
    print("flow",dict(flow))
    print("follow",dict(follow))
    return dates


def measure(panel,dates,paired):
    rates = []
    total = Counter()
    for day,rows in sorted(dates.items()):
        training = [r for d,v in dates.items() if day!=d for r in v]
        def width(key):
            pool = [abs(e) for cell,_,e,_ in training if cell[:len(key)]==key]
            if len(pool)<5:
                pool = [abs(e) for _,_,e,_ in training]
            return sorted(pool)[(4*len(pool)-1)//5]
        by = defaultdict(list)
        for r in rows:
            by[r[0]].append(r)
        scores = []
        for key,seq in sorted(by.items()):
            w = width(key)
            count = width(key[:1])
            if paired:
                per = min(Counter(r[1] for r in seq)[k] for k in (0,1))
                take = [per,per]
                keep = []
                for r in seq:
                    if take[r[1]]:
                        take[r[1]] -= 1
                        keep.append(r)
                seq = keep
            for i,(_,flag,err,loc) in enumerate(seq):
                next_flag = seq[(i+1)%len(seq)][1]
                previous = seq[i-1][1]
                signs = flag,next_flag,previous,1-flag
                # Express half-widths in quarter nanoseconds.
                limits = [4*w]+[(3+2*z)*w for z in signs]+[4*count]
                misses = [int(4*abs(err)>u) for u in limits]
                scores.append(misses)
                total.update(n=1, flagged=flag, displaced=flag!=next_flag)
                for k,v in enumerate(misses):
                    total[k,"low" if err<0 else "high"] += v
                    total[k,"width"] += limits[k]
                print("case",panel,paired,day,*loc,*key,flag,err,w,count,next_flag,
                      previous,*misses)
        if scores:
            m = list(map(mean,zip(*scores)))
            rates.append(m)
            print("day",panel,paired,day,len(scores),*(f"{x:.8f}" for x in m))
    for k in range(6):
        print("loss",panel,paired,k,total[k,"low"],total[k,"high"],total[k,"width"])
    if paired:
        assert all(total[k,"width"]==total[0,"width"] for k in range(1,5))
    print("summary",panel,paired,len(rates),total["n"],total["flagged"],
          total["displaced"],*(f"{mean(v):.8f}" for v in zip(*rates)))
    if len(rates)>1:
        gain = [r[0]-r[1] for r in rates]
        omit = [(sum(gain)-v)/(len(gain)-1) for v in gain]
        print("omit",panel,paired,min(omit),max(omit))


if __name__=="__main__":
    for panel,fn in zip(("S01","S04","trim"),sys.argv[1:]+[sys.argv[2]],strict=True):
        rows = load("S04" if panel=="trim" else panel,Path(fn))
        if panel=="trim":
            rows = [r for r in rows if r.record not in ("sw140b_Coda_27","sw143a_Coda_8")]
        bad = breaks(rows)
        print("source",panel,len(rows),len(bad))
        dates = cases(rows,bad)
        for paired in (0,1):
            measure(panel,dates,paired)
