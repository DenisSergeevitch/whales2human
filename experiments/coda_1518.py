"""Predict an earlier minimum within the next annotated return of B."""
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


def panel(rows, bad, rounded):
    records = defaultdict(list)
    for r in rows:
        t = tuple((m+MS//2)//MS*MS for m in r.marks) if rounded else r.marks
        records[r.record].append((Row(r.record,r.number,r.role,t),r in bad or not r.role))
    filters = Counter()
    blocks = defaultdict(list)
    for name, values in sorted(records.items()):
        stream = sorted(values,key=lambda v:v[0].marks[0])
        for j,(a,skip) in enumerate(stream):
            if skip or not j or stream[j-1][1]:
                filters["break" if skip else "no_prior"] += 1
                continue
            b = stream[j-1][0]
            if a.role == b.role:
                filters["same"] += 1
                continue
            g, h = b.gaps(), a.gaps()
            if min(len(g),len(h)) < 2 or min(g+h) <= 0:
                filters["invalid"] += 1
                continue
            delay = a.marks[0]-b.marks[-1]
            if delay <= 0 or g.count(min(g)) != 1:
                filters["prior_overlap" if delay<=0 else "prior_tie"] += 1
                continue
            flag = int(h[0]*len(h) > sum(h))
            cell = (len(g),g.index(min(g)),sum(g)>1000*MS,delay>1000*MS)
            if j+1 == len(stream) or stream[j+1][1]:
                filters["tail" if j+1==len(stream) else "next_break"] += 1
                continue
            c = stream[j+1][0]
            z = c.gaps()
            gap = c.marks[0]-a.marks[-1]
            if c.role != b.role:
                filters["other"] += 1
                continue
            if not z or min(z) <= 0:
                filters["next_invalid"] += 1
                continue
            if not 0 < gap <= 4000*MS:
                filters["late" if gap>0 else "begun"] += 1
                continue
            if len(z) != len(g):
                event = "size"
            elif z.count(min(z)) > 1:
                event = "tie"
            else:
                shift = z.index(min(z))-cell[1]
                event = "same" if not shift else ("earlier" if shift<0 else "later")
            filters["scored"] += 1
            blocks[name[:5],len(h)].append(((name,b.number,a.number,c.number),cell,event,flag))
    assert sum(filters.values()) == len(rows)
    print("filters",dict(filters))
    cases = []
    for (date,_), block in sorted(blocks.items()):
        for i,(loc,cell,event,flag) in enumerate(block):
            # Keep the original next-row control, then check the reverse shift.
            cases.append((date,loc,cell,event,flag,block[(i+1)%len(block)][-1],block[i-1][-1]))
    return cases


def score(cases, panel_id, precision):
    totals = Counter()
    errors = []
    diagnostic = []
    for d in sorted({r[0] for r in cases}):
        train = defaultdict(Counter)
        for day,_,cell,event,x,z,prev in cases:
            if day != d:
                for j,flag in enumerate((-1,x,z,prev)):
                    train[cell,j,flag][int(event=="earlier")] += 1
        loss = []
        possible = []
        for day,loc,cell,event,x,z,prev in cases:
            if day != d:
                continue
            y = int(event=="earlier")
            p = 0.5
            predictions = []
            for j,flag in enumerate((-1,x,z,prev)):
                t = train[cell,j,flag]
                if j==0:
                    p = (t[1]+1)/(sum(t.values())+2)
                    totals["unsupported"] += int(not t)
                predictions.append(p if not j else (t[1]+4*p)/(sum(t.values())+4))
            loss.append([(q-y)**2 for q in predictions])
            # Post hoc diagnostic. The first gap cannot move any earlier.
            possible.append(loss[-1] if cell[1] else [0.0]*len(predictions))
            totals["first"] += int(cell[1]==0)
            totals.update([event,"long" if x else "short"])
            totals["long_hits" if x else "short_hits"] += y
            totals["flips"] += int(x!=z)
            totals["prev_flips"] += int(x!=prev)
            totals["next_forecasts_changed"] += int(predictions[1]!=predictions[2])
            totals["prev_forecasts_changed"] += int(predictions[1]!=predictions[3])
            print("case",panel_id,precision,d,*loc,event,x,z,prev,*(f"{q:.8f}" for q in predictions))
        diagnostic.append(list(map(mean,zip(*possible))))
        errors.append(list(map(mean,zip(*loss))))
        print("day",panel_id,precision,d,len(loss),*(f"{q:.8f}" for q in errors[-1]))
    print("summary",panel_id,precision,dict(totals))
    print("means",panel_id,precision,*(f"{mean(v):.8f}" for v in zip(*errors)))
    print("structural",panel_id,precision,*(f"{mean(v):.8f}" for v in zip(*diagnostic)))
    for rival in (0,2,3):
        gain = [v[rival]-v[1] for v in errors]
        if len(gain)>1:
            values = [(sum(gain)-x)/(len(gain)-1) for x in gain]
            print("delete",panel_id,precision,rival,min(values),max(values),
                  "A wins",sum(v>0 for v in values),"of",len(values))


if __name__ == "__main__":
    for src, path in zip(("S01","S04"),sys.argv[1:],strict=True):
        original = load(src,Path(path))
        bad = breaks(original)
        print("source",src,len(original),len(bad))
        for rounded in (0,1):
            score(panel(original,bad,rounded),src,rounded)
