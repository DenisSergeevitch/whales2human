"""Exact rational check of T-3804. No imported matching or regression code."""
from collections import defaultdict
import csv
from datetime import datetime
from fractions import Fraction as F
import gzip
import hashlib
from math import sqrt
from pathlib import Path

DIR = Path(__file__).resolve().parents[1]/"slow-click-beat"
SHA = [
    "b459c98370799867d469e9363ed50272d5def355b055f42f819ba137210bd2ce",
    "e84af8395ad67c753463fc17863475c7da119f752bd1844973521724a5347f0c",
    "9f0632a58603fa148914918e3f6c56a811c26bac0718bfbc718fa5afd4386128"
]
SEC = 10**4


def ticks(column):
    out = tuple(F(x)*SEC for x in column.split())
    assert all(x.denominator==1 for x in out)
    return tuple(int(x) for x in out)


def cases(year):
    path = DIR/f"trains-{year}.csv.gz"
    if hashlib.sha256(path.read_bytes()).hexdigest()!=SHA[year-2022]:
        raise ValueError("unexpected timing export")
    seen = defaultdict(dict)
    with gzip.open(path,"rt") as f:
        data = list(csv.DictReader(f))
    for r in data:
        r["times"] = ticks(r["slow_clicks"])
        r["key"] = (r["caller"],r["times"])
        seen[r["recording"]][r["key"]]=r["times"]
    for row in data:
        rec = row["recording"]
        w = datetime.strptime(rec.split(".")[1][:8],"%Y%m%d").strftime("%G-W%V")
        hunt = ticks(row["hunting_clicks"])
        other = [x for key,s in seen[rec].items() if key!=row["key"] for x in s]
        for previous,t,nxt in zip(row["times"],row["times"][1:],row["times"][2:]):
            mirror = previous + (nxt-t)
            delta = mirror-t
            if abs(delta)<2500 or abs(delta)>10000:
                continue
            if min(mirror,t)-previous<50000 or nxt-max(mirror,t)<50000:
                continue
            if any(min(t,mirror)-50000<=x<=max(t,mirror)+50000 for x in other):
                continue

            def overlap(a,b,c,d):
                return max(0,min(b,d)-max(a,c))

            def before(q):
                return overlap(q-40000,q-20000,previous+20000,previous+40000)

            def bands(q):
                return [(q+20000,q+40000),(q-40000,q-20000),(q,q+2500)]

            windows = [pair for real,swapped in zip(bands(t),bands(mirror)) for pair in (real,swapped)]
            counts = [sum(a<=x<b for x in hunt) for a,b in windows]
            def signed(u):
                return u[1]-u[0]+u[2]-u[3]
            response = []
            for start in range(11):
                drops = [-sum(overlap(a,b,k+start*SEC,k+(start+2)*SEC) for k in row["times"])
                         for a,b in windows[:4]]
                response.append(signed(drops))
            x = [abs(delta),before(mirror)-before(t),delta]
            values = [signed(counts)*SEC,(counts[1]-counts[0])*SEC,*response]
            yield w,rec,(row["key"],t),x,counts,values


def determinant(a):
    return sum(a[0][i]*(a[1][(i+1)%3]*a[2][(i+2)%3]-a[1][(i+2)%3]*a[2][(i+1)%3])
               for i in range(3))


def first_column(s,offset):
    m = [r[:3] for r in s]
    replaced = [[r[offset],r[1],r[2]] for r in s]
    return determinant(replaced)/determinant(m)


def verify(years):
    index = {}
    for y in years:
        for week,rec,tick,*trial in cases(y):
            index.setdefault(week,{}).setdefault(rec,{}).setdefault(tick,[]).append(trial)
    total = [0]*6
    n = 0
    mass = [0,0]
    stats=[]
    mask = F(0)
    for week,recordings in index.items():
        s = [[F(0)]*16 for _ in range(3)]
        for bouts in recordings.values():
            for trials in bouts.values():
                w = F(1,len(recordings)*len(bouts)*len(trials))
                for x,counts,y in trials:
                    n += 1
                    mass[0]+=x[0]
                    mass[1]+=20000-x[0]
                    total=[a+b for a,b in zip(total,counts)]
                    mask += w*(counts[5]-counts[4])
                    for i,a in enumerate(x):
                        for j,b in enumerate(x+y):
                            s[i][j]+=w*(a*b)
        stats.append(s)
    full = [[sum(z[i][j] for z in stats) for j in range(16)] for i in range(3)]
    coef = first_column(full,3)
    raw = ((full[0][4]*full[2][2]-full[2][4]*full[0][2])/
           (full[0][0]*full[2][2]-full[2][0]*full[0][2]))
    print(years,"cases x ticks",n,"weeks",len(stats),"totals",*total)
    print("exclusive,shared",*(n/SEC for n in mass))
    print(f"current={float(coef):+.6f} raw={float(raw):+.6f} immediate={float(mask/len(stats)):+.6f}")
    if len(years)==2:
        omitted = []
        for one in stats:
            leave = [[full[i][j]-one[i][j] for j in range(16)] for i in range(3)]
            omitted.append(float(first_column(leave,3)))
        mean = sum(omitted)/len(omitted)
        se = sqrt((1-1/len(stats))*sum((x-mean)**2 for x in omitted))
        print(f"deletions={min(omitted):+.6f},{max(omitted):+.6f} SE={se:.6f}")
        print("responses by lag",*(f"{float(first_column(full,k)):+.6f}" for k in range(5,16)))


if __name__=="__main__":
    for years in [(2022,2024),(2022,),(2023,),(2024,)]:
        verify(years)
