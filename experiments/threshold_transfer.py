"""T-947. Test a sharp threshold against continuous timing. S19A/S04 readers from T-887."""

import sys
from collections import Counter, defaultdict
import csv
from datetime import date
from hashlib import sha256
from itertools import combinations
from math import log
from pathlib import Path
from statistics import median
from typing import NamedTuple

import numpy as np
import xlrd


MAY = ("2018-05-20", "2018-05-23")
SKIP = {"sw140b_Coda_27", "sw143a_Coda_8"}


class Call(NamedTuple):
    row: int
    tag: str
    rec: str
    start: int
    gaps: tuple
    role: int
    identity: int

    @property
    def end(self):
        return self.start + sum(self.gaps)


def read(table, folder, pins):
    if sha256(table.read_bytes()).hexdigest() != "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856":
        raise ValueError("Check S19A version")
    days = defaultdict(list)
    with table.open(encoding="utf-8-sig") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            d, m, y = r["Date"].replace("מרץ", "03").replace("מאי", "05").split("-")
            day = date(int(y), int(m), int(d))
            tag = r["Tag"]
            assert day.timetuple().tm_yday == int(tag[2:5])
            n = int(r["nClicks"])
            gaps = tuple(round(float(r[f"ICI{j}"] or 0)*10**7) for j in range(1, min(n, 41)))
            if not 3 <= n <= 41 or min(gaps) <= 0:
                gaps = ()
            ident = int(r["IDN"])
            role = 1 if r["Focal"] == "1.0" and r["Whale"] == "1" and ident > 0 else (
                0 if r["Focal"] == "0.0" and r["Whale"] == "2" and ident == 0 else -1)
            days[day.isoformat()].append(Call(i, tag, r["REC"], round(float(r["TsTo"])*10**7),
                                              gaps, role, ident))
    for line in pins.read_text().splitlines():
        digest, name = line.split()
        if not name.startswith("S04/") or not name.endswith(".xls"):
            continue
        path = folder / name
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(name)
        rec = path.stem
        day = {"sw140": MAY[0], "sw143": MAY[1]}[rec[:5]]
        sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
        for i in range(1, sheet.nrows):
            r = sheet.row_values(i)
            times = [round(v*60000) for v in r[4:] if v != ""]
            assert len(times) == r[0] and times == sorted(set(times))
            gaps = tuple(b-a for a, b in zip(times, times[1:]))
            role = int(r[1]) if r[1] in (0, 1) else -1
            days[day].append(Call(i+1, rec[:6], rec, times[0], gaps, role, 1))
    assert len({c.rec for d in MAY for c in days[d]}) == 27
    return days


def fit(x, y, train):
    mean, scale = x[train].mean(axis=0), x[train].std(axis=0)
    scale[scale < 1e-12] = 1
    z = (x[train]-mean)/scale
    m = y[train].mean()
    b = np.linalg.solve(z.T@z + 10*np.eye(z.shape[1]), z.T@(y[train]-m))
    return lambda v: m + ((v-mean)/scale)@b, b[-1]


def select(days, gate, thin, verbose):
    kept = {}
    for d, calls in sorted(days.items()):
        may = d in MAY
        sec = 60000 if may else 10**7
        counts = Counter(c.tag for c in calls if c.gaps and c.role==1 and
                         c.identity!=9999 and "_" in c.rec)
        chosen = max(sorted({c.tag for c in calls}),key=lambda k:counts[k])
        veto = set()
        for x,y in combinations(calls,2):
            if x.tag==y.tag or not x.gaps or len(x.gaps)!=len(y.gaps):
                continue
            if not may and not x.role==y.role==1:
                continue
            if all(abs(u-v)<sec//500 for u,v in zip(x.gaps,y.gaps)):
                veto.update((x,y))
        recs = defaultdict(list)
        for c in calls:
            if may or (c.tag==chosen and "_" in c.rec):
                recs[c.rec].append(c)
        stats = Counter()
        eligible = []
        for rec,seq in sorted(recs.items()):
            seq.sort(key=lambda c:(c.start,c.row))
            starts = Counter(c.start for c in seq)
            for p,a,b in zip(seq,seq[1:],seq[2:]):
                old = b.start-a.end >= sec//20
                if rec in SKIP:
                    stats["disputed"]+=1
                elif any(c in veto or starts[c.start]>1 or len(c.gaps)<3
                         or min(c.gaps[:3])<sec//100 for c in (p,a,b)):
                    stats["quality"]+=1
                elif (p.role,a.role,b.role)!=(1,0,1) or p.identity!=b.identity or p.identity==9999:
                    stats["roles"]+=1
                elif p.end >= a.start or max(a.start-p.start,b.start-a.start)>30*sec:
                    stats["history"]+=1
                elif gate=="end" and not old:
                    stats["gate"]+=1
                elif b.start+sum(b.gaps[:2])-a.start-sum(a.gaps[:3])<sec//20:
                    assert not old
                    stats["gate"]+=1
                else:
                    order = (rec,b.start) if may else (b.start,rec)
                    eligible.append((order,p,a,b,old))
        seen = set()
        group = []
        for _,p,a,b,old in sorted(eligible):
            if thin and not seen.isdisjoint((p,a,b)):
                stats["reuse"]+=1
                continue
            seen.update((p,a,b))
            group.append((sec,p,a,b,old))
        if len(group)>=2:
            kept[d] = group
            stats['kept'] = len(group)
        else:
            stats['single'] = len(group)
        if verbose:
            print("selection",gate,thin,d,len(recs),sum(stats.values()),dict(stats))
    return kept


def design(case,rule):
    sec,p,a,b,old = case
    m = median(p.gaps[:3])
    ta,tb = ((m,m) if rule=="median" else (max(a.gaps[:2]),max(b.gaps[:2])))
    values = (*p.gaps[:3],sum(p.gaps),*a.gaps[:2],*b.gaps[:2],a.start-p.start,
              b.start-a.start,m)
    x = [log(v/sec) for v in values]+[log(1+len(p.gaps))]
    for v in b.gaps[:2]:
        x.extend((log(v/tb),int(v>tb)))
    loc = (b.rec,p.row,a.row,b.row)
    return loc,x,int(b.gaps[2]>tb),a.gaps[2]/sec,ta/sec,not old


def extras(a,threshold):
    return np.column_stack((np.log(a),np.log(a/threshold),a>threshold))


def predict(panel,rule):
    cases = [(d,*design(c,rule)) for d in panel for c in panel[d]]
    dates,loc,x,y,a,t,added = zip(*cases)
    dates,x,y,a,t = map(np.asarray,(dates,x,y,a,t))
    e = extras(a,t)
    for d in panel:
        train = (dates!=d) & ~np.isin(dates,MAY)
        idx = np.flatnonzero(dates==d)
        cols = []
        for z in (x,np.c_[x,e[:,2]],np.c_[x,e[:,:2]],np.c_[x,e]):
            fn,beta = fit(z,y,train)
            cols.append(np.clip(fn(z[idx]),0,1))
        cols.append(np.full(len(idx),y[train].mean()))
        loss = (np.column_stack(cols)-y[idx,None])**2
        switch = np.zeros(len(idx),dtype=bool)
        donors = []
        for k in range(1,len(idx)):
            repl = extras(np.roll(a[idx],k),t[idx])
            switch |= repl[:,2]!=e[idx,2]
            alt = fn(np.c_[x[idx],repl]).clip(0,1)
            donors.append((alt-y[idx])**2)
        scores = np.c_[loss,np.mean(donors,axis=0)]
        yield d,[(loc[i],added[i],int(y[i]),int(e[i,2]),int(switch[j]),*scores[j],beta)
                 for j,i in enumerate(idx)]


def report(gate,thin,rule,out):
    print("panel",gate,thin,rule)
    early,added = [],[]
    for d,rows in out.items():
        a = np.array([r[1:] for r in rows])
        agg = np.r_[len(a),a[:,:4].sum(0),a[:,4:].mean(0)]
        print("day",d,*np.round(agg,9))
        if d not in MAY:
            early.append(agg)
        more = a[a[:,0]==1]
        if len(more):
            if d not in MAY:
                added.append(np.r_[len(more),more[:,1].sum(),more[:,4:10].mean(0)])
            print("added",d,len(more),int(sum(more[:,1])),*np.round(more[:,4:10].mean(0),9))
        k = np.argmax(a[:,7]-a[:,6])
        print("miss",d,*rows[k][0],*np.round(a[k,:10],8))
    if added:
        more = np.array(added)
        changes = more[:,4]-more[:,5]
        lo = (sum(changes)-max(changes))/(len(changes)-1)
        hi = (sum(changes)-min(changes))/(len(changes)-1)
        print("added early",len(more),*map(int,more[:,:2].sum(0)),
              *np.round(more[:,2:].mean(0),9),"smooth gain omission range",lo,hi)
    b = np.array(early)
    print("early",gate,thin,rule,len(b),*map(int,b[:,:5].sum(0)),*np.round(b[:,5:].mean(0),9))
    sample = np.random.default_rng(43887).integers(len(b),size=(9999,len(b)))
    for i,name in ((5,"history"),(6,"flag"),(7,"smooth"),(9,"constant"),(10,"donor")):
        gain = b[:,i]-b[:,8]
        omit = (sum(gain)-gain)/(len(gain)-1)
        ci = np.quantile(gain[sample].mean(1),[.025,.975])
        print("gain",name,sum(gain>1e-12),*np.round([gain.mean(),*ci,min(omit),max(omit)],9))


def build(table,root,pins=Path(__file__).with_name('inputs.sha256'),verbose=False):
    data = read(table,root,pins)
    for gate in ("end","opening"):
        for thin in (False,True):
            selected = select(data,gate,thin,verbose)
            if verbose:
                for may in (False,True):
                    tri = [v for d,seq in selected.items() if (d in MAY)==may for v in seq]
                    print("coverage",gate,thin,may,len({p.rec for _,p,*_ in tri}),
                          len({c for _,p,a,b,_ in tri for c in (p,a,b)}),
                          sum(b.start<a.end for _,p,a,b,_ in tri))
            for rule in ("median","maximum"):
                yield gate,thin,rule,dict(predict(selected,rule))


if __name__=="__main__":
    for args in build(*map(Path,sys.argv[1:]),verbose=True):
        report(*args)
