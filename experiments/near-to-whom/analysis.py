"""Distances on the recorded layout of #5622. No measured speed enters a score."""
import csv
import gzip
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass
from math import cos, dist, radians, sin
from pathlib import Path
from statistics import mean, median

import numpy as np
from scipy.optimize import minimize_scalar

INPUT = Path(__file__).resolve().parents[1] / "forecast"
FILES = {"2017-2018": "06729f80ef6c5dec3c45b8c0662bc87da3d5834e38755fcf4b3bafbe293b8acf",
         "2019-2020": "b9ca061b65d40da193212dc7abe95c4c900007457bc58af1634baa7b7b4d91be"}


@dataclass
class Row:
    season: str
    day: str
    file: str
    weight: float
    receiver_range: float
    mean_distance: float
    simultaneous: list
    common_mean: float


def apart(a,b):
    return abs((a-b+180)%360-180)


def middle(track):
    v = sorted(x for x,_ in track.values())
    if v[-1]-v[0]>180:
        gaps = np.diff([*v,v[0]+360])
        i = int(np.argmax(gaps))
        if i+1 < len(v):
            v = v[i+1:] + [a+360 for a in v[:i+1]]
    return median(v)


def center(window):
    return tuple(mean(r*fn(radians(x)) for x,r in window.values()) for fn in (cos,sin))


def records(season,sha):
    path = INPUT/(season+".csv.gz")
    assert hashlib.sha256(path.read_bytes()).hexdigest()==sha
    tracks = defaultdict(lambda:defaultdict(dict))
    with gzip.open(path,"rt") as stream:
        for r in csv.DictReader(stream):
            if not r["side"] or not 0<=int(r["minute"])<30:
                continue
            name = r["recording"]
            day = r["site"]+name.split(".")[0]+name.split(".")[1][:8]
            t = tracks[day,name][r["whale"]]
            m = int(r["minute"])
            assert m not in t and float(r["range"])>0
            t[m] = float(r["bearing"]),float(r["range"])
    for (day,name),block in tracks.items():
        medians = {i:middle(t) for i,t in block.items()}
        for m in range(30):
            past = {i:{k:t[k] for k in (m-2,m-1) if k in t} for i,t in block.items()}
            for i,o in past.items():
                if not o or not block[i].keys() & {m+1,m+2}:
                    continue
                choices = [p for j,p in past.items() if p and apart(medians[i],medians[j])>=15]
                for p in choices:
                    pairs = [(o[k][1],p[k][1],apart(o[k][0],p[k][0])) for k in o.keys() & p.keys()]
                    # Post-score reconciliation of the published mean-position
                    # counts. This cannot change membership or the main bound.
                    common = o.keys() & p.keys()
                    common_mean = (dist(center({k:o[k] for k in common}),center({k:p[k] for k in common}))
                                   if common else float("inf"))
                    yield Row(season,day,name,1/len(choices),mean(r for _,r in p.values()),
                              dist(center(o),center(p)),pairs,common_mean)


def bounds(a,b,angle,scenario):
    lo,hi,delta = scenario
    # For fixed radii distance increases with the smaller angle.
    z = radians(max(0.,angle-2*delta))
    far = radians(min(180.,angle+2*delta))
    x,y = (lo*a,hi*a),(lo*b,hi*b)
    closest = lambda u,v: max(v[0],min(v[1],u*cos(z)))

    def length(u,v,theta):
        return dist((u,0),(v*cos(theta),v*sin(theta)))

    # The convex quadratic has a minimum at a boundary. On that
    # boundary clamp the foot of the perpendicular to the segment.
    least = min(length(u,closest(u,v),z) for w,v in [(x,y),(y,x)] for u in w)
    most = max(length(u,v,far) for u in x for v in y)
    if lo!=hi:
        def reduced(u):
            v = closest(u,y)
            return (u-v)**2+4*u*v*sin(z/2)**2
        res = minimize_scalar(reduced,bounds=x,method="bounded",options={"xatol":1e-9})
        assert res.success
        alt = min(reduced(x[0]),reduced(x[1]),res.fun)**.5
        assert abs(alt-least)<.001
    else:
        assert abs(least-most)<1e-7
    return least,most


def evaluate(rows,cut,scenario):
    within = defaultdict(float)
    for row in rows:
        within[row.file] += row.weight
    results = []
    for row in rows:
        intervals = [bounds(*pair,scenario) for pair in row.simultaneous]
        sure = any(hi<cut for lo,hi in intervals)
        possible = not intervals or any(lo<cut for lo,hi in intervals)
        results.append([sure,possible,*[row.weight*q/within[row.file] for q in (sure,possible)],row.weight/within[row.file]])
    return np.array(results)


def record(label,tab):
    lo,hi,wlo,whi,w = tab.sum(axis=0)
    print(label,len(tab),int(lo),int(hi),*(f"{v:.6f}" for v in (lo/len(tab),hi/len(tab),wlo/w,whi/w)))


def compare(pool,cut,expected):
    rows = [r for r in pool if r.receiver_range<cut]
    days = sorted({r.day for r in rows})
    assert len(rows)==expected
    if cut==1200:
        assert len(days)==22 and len({r.file for r in rows})==51
    print("cut",cut,"selected",len(rows),"days",len(days))
    counts = Counter()
    for r in pool:
        distances = [dist((a,0),(b*cos(radians(t)),b*sin(radians(t)))) for a,b,t in r.simultaneous]
        relation = "unknown" if not distances else "close" if min(distances)<cut else "far"
        counts[r.receiver_range<cut,relation,r.mean_distance<cut] += 1
    print("selected close_in_shared_min close_mean_positions other_mean_positions")
    for keep in (True,False):
        for relation in ("close","far","unknown"):
            print(keep,relation,counts[keep,relation,True],counts[keep,relation,False])
    print("close mean positions total",sum(n for k,n in counts.items() if k[-1]))
    print("post-score shared-minute means: full selected",
          sum(r.common_mean<cut for r in pool),sum(r.common_mean<cut for r in rows))
    print("scenario n lower upper fractions(lower upper file_weighted_lower file_weighted_upper)")
    for setting in [(1,1,0),(.8,.8,0),(1.25,1.25,0),(.8,1.25,5),(.5,2,10)]:
        scores = evaluate(rows,cut,setting)
        record(setting,scores)
        for season in FILES:
            record(season,scores[[r.season==season for r in rows]])
        for day in days:
            record("omit_"+day,scores[[r.day!=day for r in rows]])


if __name__=="__main__":
    pool = [r for name,sha in FILES.items() for r in records(name,sha)]
    assert len(pool)==3353
    compare(pool,1200,539)
    compare(pool,1000,341)
