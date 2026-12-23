"""T-961. Direct row audit, grouped counts and original-unit least squares."""

from collections import Counter, defaultdict
import csv
from decimal import Decimal
from math import log
from pathlib import Path
from statistics import median
import sys

import numpy as np
import xlrd

sys.path.insert(0,str(Path(__file__).resolve().parent))
import local_contrasts as study


def read_csv(path):
    with path.open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))


def source(root):
    rows = dict(enumerate(read_csv(root/"S19A/retag.csv"),2))
    auto = {r["codanum"]:r["autovpkcodastr"] for r in read_csv(root/"S58B/codasp.csv")}
    hand = {r["codanum"]:r["handv"] for r in read_csv(root/"S58B/codamd.csv")}
    sheets = {}

    def values(key,case):
        tag,rec = case.rec
        p,a,b = case.lines
        gaps = []
        times = []
        for i in case.lines:
            if "_Coda_" in rec:
                if rec not in sheets:
                    sheets[rec] = xlrd.open_workbook(str(root/"S04"/(rec+".xls"))).sheet_by_index(0)
                clicks = [round(x*60000) for x in sheets[rec].row_values(i-1)[4:] if x!=""]
                gaps.append([v-u for u,v in zip(clicks,clicks[1:])])
                times.append(clicks[0])
                rate = 60000
            else:
                r = rows[i]
                assert (r["Tag"],r["REC"]) == case.rec
                rate = 10**7
                times.append(round(Decimal(r["TsTo"])*rate))
                gaps.append([round(Decimal(r[f"ICI{k}"])*rate) for k in range(1,int(r["nClicks"]))])
        z,g,h = gaps
        wait = times[2]-times[1]-sum(g)
        assert times[1]==case.onset and (20*wait>=rate)==case.separated
        if key.startswith("fourth-cross"):
            return sum(t<g[2] for t in z[:3])>=2,sum(t<h[2] for t in z[:3])>=2
        if key.startswith("third-echo"):
            return g[0]<g[2]>g[1],h[0]<h[2]>h[1]
        if key==study.PULSE:
            def ipi(i):
                return [Decimal(rows[i][f"IPI{k}"]) for k in range(1,4)]
            x,y,w = ipi(a)
            m = median(ipi(p))
            return (min(x,y)<m<max(x,y))+(min(y,w)<m<max(y,w)), (h[0]-h[-1])*(z[0]-z[-1])<0
        num = rows[a]["codaNUM2018"]
        s = auto[num]
        rare = min("ai",key=s.count)
        if key==study.LABEL[0]:
            return hand[num]==rare,log(wait/rate)
        if key==study.LABEL[1]:
            return s[1:4] in ("aia","iai"),log(h[1]*z[0]/(h[0]*z[1]))
        if key==study.LABEL[2]:
            e = [x!=y for x,y in zip(s,s[1:])]
            return sum(e[2:])-sum(e[:2]),len(h)==2
        assert key==study.LABEL[3] and s.count(rare)==2
        return rare*2 in s,min(v-u for u,v in zip(z[:2],h[:2]))>0
    return values


def count(seq,matched):
    def unequal(group):
        return (len(group)**2-sum(n*n for n in Counter(r.cue for r in group).values()))//2
    recs = defaultdict(list)
    for r in seq:
        recs[r.rec].append(r)
    totals = [unequal(seq),0,0,0,0]
    eligible = {}
    for rec,group in recs.items():
        totals[1] += unequal(group)
        for a in group:
            for b in group:
                if b.onset<=a.onset or b.cue==a.cue or len(set(a.lines+b.lines))!=6:
                    continue
                totals[2] += 1
                if matched and a.separated!=b.separated:
                    continue
                totals[3] += 1
                totals[4] += int(a.target!=b.target)
                eligible[b.onset-a.onset,rec,a.lines,b.lines] = a,b
    return totals,eligible[min(eligible)] if eligible else None


def losses(train,pair,key):
    binary = key not in study.LABEL[:2]
    y = [r.target for r in train]
    mat = np.array([[1]+r.history+[r.cue] for r in train],float)
    def solve(x):
        s = x.std(axis=0)
        s[s<1e-12] = 1
        s[0] = 0
        linear = np.vstack([x,np.sqrt(10)*np.diag(s)])
        return np.linalg.lstsq(linear,np.r_[y,np.zeros(len(s))],rcond=None)[0]
    simple,full = solve(mat[:,:-1]),solve(mat)
    constant = np.mean(y) if binary else median(y)
    for a,b in zip(pair,reversed(pair)):
        def cost(p):
            return ((min(1,max(0,p))-a.target)**2 if binary else abs(p-a.target))
        v = [1]+a.history
        out = [cost(v@simple),cost((v+[a.cue])@full),cost(constant),cost((v+[b.cue])@full)]
        if key==study.LABEL[1]:
            out.append(cost(0))
        yield out


def check(root,manifest=Path(__file__).with_name("inputs.sha256")):
    values = source(root)
    dates = checked = comparisons = 0
    largest = 0.
    for key,raw in study.panels(root,manifest).items():
        for day,seq in raw.items():
            if len(seq)<2:
                continue
            for r in seq:
                c,y = values(key,r)
                assert c==r.cue and abs(y-r.target)<1e-12
                checked += 1
            train = [r for d,g in raw.items() if d!=day and d<"2018" and len(g)>1 for r in g]
            for matched in range(1+int(key.endswith("-opening"))):
                totals,pair = count(seq,matched)
                obs,got = study.compare(seq,matched)
                assert totals==list(obs) and pair==got
                dates += 1
                if pair:
                    diff = abs(study.score(key,train,pair)[0]-np.array(list(losses(train,pair,key))))
                    assert diff.max()<1e-9
                    comparisons += diff.size
                    largest = max(largest,diff.max())
    print("cases",checked,"date panels",dates,"individual losses",comparisons,"max error",largest)


if __name__=="__main__":
    check(*map(Path,sys.argv[1:]))
