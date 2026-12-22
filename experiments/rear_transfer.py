"""Last-quarter duration and the final gap. S19A/S04 readers adapted from T-947."""

import sys
from collections import Counter, defaultdict
import csv
from datetime import date
from hashlib import sha256
from itertools import combinations
from math import log
from pathlib import Path
from fractions import Fraction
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


def select(days, thin, verbose):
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
                elif any(c in veto or starts[c.start]>1 or len(c.gaps)<2
                         or min(c.gaps[:2])<sec//100 for c in (p,a,b)):
                    stats["quality"]+=1
                elif (p.role,a.role,b.role)!=(1,0,1) or p.identity!=b.identity or p.identity==9999:
                    stats["roles"]+=1
                elif p.end >= a.start or max(a.start-p.start,b.start-a.start)>30*sec:
                    stats["history"]+=1
                elif not old:
                    stats["gate"]+=1
                else:
                    order = (rec,b.start) if may else (b.start,rec)
                    eligible.append((order,p,a,b))
        seen = set()
        group = []
        for _,p,a,b in sorted(eligible):
            if thin and not seen.isdisjoint((p,a,b)):
                stats["reuse"]+=1
                continue
            seen.update((p,a,b))
            group.append((sec,p,a,b))
        if len(group)>=2:
            kept[d] = group
            stats['kept'] = len(group)
        else:
            stats['single'] = len(group)
        if verbose:
            print("selection",thin,d,len(recs),sum(stats.values()),dict(stats))
    return kept


def mass(g):
    n = len(g)
    bins = []
    for j in range(4):
        # On a common integer lattice 4n, each gap has width 4.
        value = 0
        for i, length in enumerate(g):
            shared = min(4*i+4,(j+1)*n)-max(4*i,j*n)
            value += max(shared,0)*length
        bins.append(Fraction(value,4*sum(g)))
    assert sum(bins)==1
    return bins


def design(case):
    sec,p,a,b = case
    prior,incoming,ret = [mass(v.gaps) for v in (p,a,b)]
    x = list(prior)
    extra = []
    for c in (p,a):
        g = c.gaps
        x.extend((log(len(g)),log(sum(g)/sec),log(g[0]/sec),log(g[-1]/sec)))
        share = Fraction(g[-1],sum(g))
        piece = share*min(Fraction(len(g),4),1)
        if len(g)<=4:
            assert piece==mass(g)[-1]
        extra.extend((share,piece))
    x += [log((a.start-p.end)/sec),log((a.start-p.start)/sec)]
    # The original history keeps both reference columns even when identical.
    x += [prior[-1]-Fraction(1,4)]*2
    loc = (b.rec,p.row,a.row,b.row)
    return (loc,list(map(float,x)),list(map(float,extra)),prior[-1],incoming[-1],
            float(ret[-1]-prior[-1]),tuple(len(v.gaps) for v in (p,a,b)))


def predict(panel):
    cases = [(d,*design(c)) for d in panel for c in panel[d]]
    dates,loc,x,extra,prior,q,y,lengths = zip(*cases)
    u = np.array([float(a-p) for a,p in zip(q,prior)])
    dates,x,extra,y = map(np.asarray,(dates,x,extra,y))
    for d in panel:
        train = (dates!=d) & ~np.isin(dates,MAY)
        idx = np.flatnonzero(dates==d)
        losses,slopes = [],[]
        for base in (x,np.c_[x,extra]):
            plain,_ = fit(base,y,train)
            full,beta = fit(np.c_[base,u],y,train)
            slopes.append(beta)
            losses.append(abs(plain(base[idx])-y[idx]))
            losses.append(abs(full(np.c_[base[idx],u[idx]])-y[idx]))
            shifts = []
            for step in range(1,len(idx)):
                donor = [float(q[j]-prior[i]) for i,j in zip(idx,np.roll(idx,step))]
                shifts.append(abs(full(np.c_[base[idx],donor])-y[idx]))
            losses.append(np.mean(shifts,axis=0))
        losses.extend((abs(y[idx]-np.median(y[train])),abs(y[idx])))
        result = np.column_stack(losses)
        yield d,[(loc[i],lengths[i],u[i],y[i],*result[j],*slopes)
                 for j,i in enumerate(idx)]


def report(thin,out):
    early,grouped = [],defaultdict(list)
    for d,rows in out.items():
        scores = np.asarray([r[4:] for r in rows])
        mean = scores.mean(0)
        active = len({r[2] for r in rows})
        print("day",thin,d,len(rows),active,*np.round(mean,9))
        label = d if d in MAY else "early"
        if d not in MAY:
            early.append(mean)
        n = np.asarray([r[1] for r in rows])
        for name,mask in (("A",n[:,1]<=4),("PA",n[:,:2].max(1)<=4),("B",n[:,2]<=4)):
            for side,idx in (("short",mask),("other",~mask)):
                if idx.any():
                    grouped[label,name,side].append(np.r_[sum(idx),scores[idx,:8].mean(0)])
        for k,ref in ((1,0),(1,7),(4,3)):
            worst = np.argmax(scores[:,k]-scores[:,ref])
            loc,counts,*values = rows[worst]
            print("miss",thin,d,k,ref,*loc,*counts,*np.round(values[:10],8))
    for keys,items in grouped.items():
        a = np.asarray(items)
        print("subset",thin,*keys,len(a),int(sum(a[:,0])),*np.round(a[:,1:].mean(0),9))
    b = np.array(early)
    print("early",thin,len(b),*np.round(b.mean(0),9))
    sample = np.random.default_rng(43947).integers(len(b),size=(9999,len(b)))
    for k,refs in ((1,(0,2,6,7)),(4,(3,5,6,7))):
        for j in refs:
            gain = b[:,j]-b[:,k]
            omit = (sum(gain)-gain)/(len(gain)-1)
            ci = np.quantile(gain[sample].mean(1),[.025,.975])
            print("gain",thin,k,j,sum(gain>1e-12),*np.round([gain.mean(),*ci,min(omit),max(omit)],9))


def build(table,root,pins=Path(__file__).with_name("inputs.sha256"),verbose=False):
    data = read(table,root,pins)
    for thin in (False,True):
        selected = select(data,thin,verbose)
        if verbose:
            for may in (False,True):
                tri = [v for d,seq in selected.items() if (d in MAY)==may for v in seq]
                print("coverage",thin,may,len(tri),len({p.rec for _,p,*_ in tri}),
                      len({c for _,p,a,b in tri for c in (p,a,b)}))
        yield thin,dict(predict(selected))


if __name__=="__main__":
    for args in build(*map(Path,sys.argv[1:]),verbose=True):
        report(*args)
