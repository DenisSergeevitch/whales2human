"""Check whether the first cross-role onset fills the next extrapolated step."""
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from hashlib import sha256
from itertools import accumulate
from pathlib import Path
from statistics import mean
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


def hits(delay, step2, k):
    # step2 is twice the step. k is twice the centre in units of that step.
    return int(abs(20*delay-5*k*step2)<=2*step2)


def score(rows,bad,coarse):
    records = defaultdict(list)
    for r in rows:
        t = tuple((m+MS//2)//MS*MS for m in r.marks) if coarse else r.marks
        records[r.record].append((Row(r.record,r.number,r.role,t),r in bad))
    counts = Counter()
    groups = defaultdict(list)
    for name in sorted(records):
        stream = sorted(records[name],key=lambda pair:pair[0].marks[0])
        for i,(x,flag) in enumerate(stream):
            if flag or not x.role:
                counts["copy" if flag else "blank"]+=1
                continue
            if i+1==len(stream):
                counts["end"]+=1
                continue
            y,skip = stream[i+1]
            if skip or not y.role:
                counts["break"]+=1
                continue
            if y.role==x.role:
                counts["same"]+=1
                continue
            if len(x.marks)<3 or len(y.marks)<2 or min(x.gaps()+y.gaps())<=0:
                counts["invalid"]+=1
                continue
            a,b = x.gaps()[-2:]
            if 20*abs(a-b)>a+b:
                counts["uneven"]+=1
                continue
            delay = y.marks[0]-x.marks[-1]
            if delay<=0:
                counts["begun"]+=1
                continue
            counts["scored"]+=1
            cell = (name[:5],len(x.marks),(x.marks[-1]-x.marks[0])//(100*MS))
            groups[cell].append((name,x.number,y.number,delay,a+b))
    print("filters",dict(counts))
    assert sum(counts.values())==len(rows)
    for (day,_,_),group in sorted(groups.items()):
        for row,nxt in zip(group,group[1:]+group[:1]):
            rec,i,j,delay,p = row
            q = nxt[-1]
            outcomes = [hits(delay,p,k) for k in (2,1,3)]+[hits(delay,q,2)]
            yield day,rec,i,j,delay,p,q,int(p!=q),*outcomes


def report(rows,source,precision):
    for row in rows:
        print("case",source,precision,*row)
    for subset in ("all","movable"):
        dates = defaultdict(list)
        for row in rows:
            if subset=="all" or row[7]:
                dates[row[0]].append(row[-4:])
        scores = []
        for d,vals in sorted(dates.items()):
            print("day",source,precision,subset,d,len(vals),*map(sum,zip(*vals)))
            scores.append(list(map(mean,zip(*vals))))
        print("mean",source,precision,subset,len(dates),sum(map(len,dates.values())),
              *[f"{mean(x):.8f}" for x in zip(*scores)])
        if len(scores)>1:
            for j in range(1,4):
                gains = [v[0]-v[j] for v in scores]
                leave = [(sum(gains)-y)/(len(gains)-1) for y in gains]
                print("delete",source,precision,subset,j,min(leave),max(leave))


if __name__=="__main__":
    dialogue, may = map(Path,sys.argv[1:])
    for src,path in [("S01",dialogue),("S04",may)]:
        data = load(src,path)
        bad = breaks(data)
        print("source",src,len(data),len({x.record for x in data}),len(bad))
        for precision in (0,1):
            report(list(score(data,bad,precision)),src,precision)
