"""T-1100. Transfer a marked slowdown from earlier seven-click codas."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from fractions import Fraction
from pathlib import Path
from statistics import mean, median
from typing import NamedTuple

import numpy as np
import openpyxl

PINS = {
    "S02":"96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
    "S28V":"0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8",
}


class Train(NamedTuple):
    day: date
    line: int
    group: str
    gaps: tuple


class Event(NamedTuple):
    row: Train
    size: int
    tempo: int
    click: int


def source(key,path):
    if key=="S02":
        with path.open(encoding="utf-8-sig",newline="") as f:
            for r in csv.DictReader(f):
                yield r
    else:
        book = openpyxl.load_workbook(path,read_only=True,data_only=True)
        records = book["FULL"].values
        header = next(records)
        for a in records:
            yield dict(zip(header,a))
        book.close()


def read(key,path):
    if hashlib.sha256(path.read_bytes()).hexdigest()!=PINS[key]:
        raise ValueError(f"Unexpected source {key}")
    panel = []
    counts = Counter()
    for line,r in enumerate(source(key,path),2):
        n = int(r["nclicks" if key=="S02" else "NumClicks"] or 0)
        if n not in range(7,11):
            counts["length"] += 1
            continue
        if key=="S02":
            try:
                day = date.fromisoformat(r["date"])
            except ValueError:
                counts["date"] += 1
                continue
            if day.year!=int(r["year"]):
                counts["year"] += 1
                continue
            if r["clan_name"] in ("","NA","#N/A") or not r["loc"]:
                counts["group"] += 1
                continue
            group = r["clan_name"]+"/"+r["loc"]
        else:
            day = date(int(r["Year"]),int(r["Month"]),int(r["Day"]))
            group = str(r["FVUnit"] or "")
            if group in ("","UNK") or "-" in group:
                counts["group"] += 1
                continue
        gaps = tuple(int((Decimal(str(r[f"ICI{i}"] or 0))*10**6).to_integral_value(
            rounding=ROUND_HALF_UP)) for i in range(1,n))
        if min(gaps)<15000:
            counts["gap"] += 1
            continue
        panel.append(Train(day,line,group,gaps))
    print(key,"eligible before duplicates",len(panel),"removed",dict(counts))
    return panel


def events(rows,variant):
    kept = defaultdict(list)
    counters = Counter()
    for row in rows:
        if variant=="recent" and row.day.year<2019:
            continue
        g = row.gaps
        n = len(g)+1
        bag = kept[row.day,n]
        if variant!="all" and any(max(abs(a-b) for a,b in zip(g,h))<2000 for h in bag):
            counters["copy"] += 1
            continue
        bag.append(g)
        ratios = sorted(((Fraction(b,a),j) for j,(a,b) in enumerate(zip(g,g[1:]),2)),reverse=True)
        peak,j = ratios[0]
        if 5*peak<6 or 10*peak<11*ratios[1][0]:
            counters["no peak"] += 1
            continue
        counters[n] += 1
        yield Event(row,n,int(2*median(g)),j)
    print("filter",variant,dict(counters))


def centre(history,use_median):
    days = defaultdict(list)
    for obs in history:
        days[obs.row.day].append(obs.click)
    if not use_median:
        return mean(Fraction(sum(v),len(v)) for v in days.values())
    masses = Counter()
    for clicks in days.values():
        for click in clicks:
            masses[click] += Fraction(1,len(clicks))
    acc = Fraction()
    for click in sorted(masses):
        acc += masses[click]
        if 2*acc >= len(days):
            return Fraction(click)
    raise ValueError("Empty history")


def forecast(rows,variant):
    history = defaultdict(list)
    days = defaultdict(list)
    for target in sorted(events(rows,variant),key=lambda x:x.row.day):
        row,n,t,j = target

        def earlier(size):
            return [r for r in history[row.group,size] if r.row.day<row.day
                    and 4*max(t,r.tempo)<=5*min(t,r.tempo)]

        if n>7:
            seven, peers = earlier(7), earlier(n)
            if seven and peers:
                u = centre(seven,variant=="median")
                choices = (1+(u-1)*(n-1)/6,u,u+n-7,centre(peers,True))
                loss = tuple(abs(p-j) for p in choices)
                days[row.day].append((target,choices,loss))
        history[row.group,n].append(target)
    return days


def average(values):
    return tuple(map(mean,zip(*values)))


def fmt(vals):
    return " ".join(f"{float(x):.8f}" for x in vals)


def report(key,variant,period,days,dates):
    cases = [obs for d in dates for obs in days[d]]
    groups = {obs.row.group for obs,_,_ in cases}
    k = len(dates)
    if k==0:
        print(key,variant,period,"empty")
        return
    daily = [average(v for _,_,v in days[d]) for d in dates]
    mu = average(daily)
    print(key,variant,period,"rows",len(cases),"dates",k,"groups",len(groups),"means",fmt(mu))
    print("dates",dates[0],dates[-1],"lengths",dict(Counter(t.size for t,_,_ in cases)))
    g = [tuple(x-v[0] for x in v[1:]) for v in daily]
    print("gains",fmt(average(g)))
    if k>1:
        omissions = [average(g[:i]+g[i+1:]) for i in range(k)]
        print("omit min",fmt(map(min,zip(*omissions))),"max",fmt(map(max,zip(*omissions))))
        support = k>=10 and len(groups)>=2
        passed = min(average(g))>0 and min(map(min,omissions))>0
        print("gate", "inadequate" if not support else "pass" if passed else "fail")
        rng = np.random.default_rng(1100)
        weights = rng.multinomial(k,np.full(k,1/k),9999)
        lo,hi = np.quantile(weights@np.array(g,dtype=float)/k,[.025,.975],axis=0)
        print("paired date bootstrap 95%",fmt(lo),fmt(hi))
    if variant=="main":
        for idx in range(1,4):
            t,choices,v = max(cases,key=lambda x:x[2][0]-x[2][idx])
            print("example",idx,t.row.day,t.row.line,t.row.group,t.size,t.click,fmt(choices),fmt(v))
        if "--dates" in sys.argv:
            for d,v in zip(dates,daily):
                print("date",d,len(days[d]),fmt(v))


if __name__=="__main__":
    for i,archive in enumerate(PINS,1):
        data = read(archive,Path(sys.argv[i]))
        for panel in ("main","all","median","recent"):
            if archive=="S02" and panel=="recent":
                continue
            outcomes = forecast(data,panel)
            dates = sorted(outcomes)
            cut = len(dates)-len(dates)//2
            report(archive,panel,"early",outcomes,dates[:cut])
            report(archive,panel,"late",outcomes,dates[cut:])
