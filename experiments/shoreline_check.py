"""Independent site selection by chord distance between unit vectors."""
from collections import defaultdict
from datetime import date
from hashlib import sha256
from math import asin, cos, log, radians, sin, dist
from pathlib import Path
from statistics import median, fmean
import csv
import sys


def surface(lat, lon):
    p, q = radians(lat), radians(lon)
    return (cos(p)*cos(q), cos(p)*sin(q), sin(p))


def compare(path, destination):
    if sha256(path.read_bytes()).hexdigest() != "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf":
        raise ValueError("S02 v2 required")
    source = defaultdict(lambda:defaultdict(list))
    with path.open(encoding="utf-8-sig") as f:
        rows = csv.reader(f)
        next(rows)
        for v in rows:
            try:
                day = date.fromisoformat(v[6])
                lat, lon = float(v[7]),float(v[8])
            except ValueError:
                continue
            if v[0] in ("","#N/A") or int(v[10])<3 or min(map(float,v[12:14]))<=0:
                continue
            source[day.year,v[0],v[4]][day].append((lat,lon,log(float(v[13]))-log(float(v[12]))))
    expected = {}
    for (year,clan,area),days in source.items():
        entries = {}
        for d,v in sorted(days.items()):
            if len(v)<5:
                continue
            lat, lon, rhythm = map(median,zip(*v))
            point = surface(lat,lon)
            previous = {k:(12742*asin(dist(point,site)/2),n,value) for k,(site,n,value) in entries.items()}
            best = None
            for near,(small,n,_) in previous.items():
                for far,(large,m,_) in previous.items():
                    span = abs((near-far).days)
                    if large-small<10 or span>3 or max(n/m,m/n)>2:
                        continue
                    one,two = sorted([near,far])
                    key = (round(small-large,9),span,one,two)
                    if best is None or key<best[0]:
                        best = key,near,far
            if best is not None:
                _,i,j = best
                estimates = [previous[x][2] for x in (i,j,max(i,j))]
                estimates.append(median(r[2] for r in previous.values()))
                errors = [abs(value-rhythm) for value in estimates]
                expected[str(d),area,clan] = ([str(i),str(j),str(len(v)),str(previous[i][1]),
                                            str(previous[j][1])],errors)
            entries[d] = point,len(v),rhythm
    print("dates",len({k[0] for k in expected}),"cases",len(expected))
    print("errors",*map(fmean,zip(*(v[1] for v in expected.values()))))
    print("near wins",sum(v[1][0]<v[1][1] for v in expected.values()))
    with destination.open(newline="") as f:
        entries = csv.reader(f,delimiter="\t")
        next(entries)
        for row in entries:
            choices, errors = expected.pop(tuple(row[:3]))
            if choices!=row[3:8] or len(row)!=12 or any(abs(float(x)-y)>1e-10 for x,y in zip(row[8:],errors)):
                raise ValueError("mismatched comparison")
    if expected:
        raise ValueError("data omitted")
    print("verified all identities, sizes and four predictions")


compare(Path(sys.argv[1]),Path(sys.argv[2]))
