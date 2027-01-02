"""Necessary angle for two sideways speeds to be projections of one vector."""
import csv
import gzip
import hashlib
from collections import Counter
from math import asin, degrees, isfinite, sqrt
from pathlib import Path
from statistics import mean

TABLE = Path(__file__).resolve().parents[1] / "true-gap/both.csv.gz"
PAD = .000051


def read():
    assert hashlib.sha256(TABLE.read_bytes()).hexdigest() == "470d7e688c1bbc00c3a120be063b5ba214ab3a6af4540464fdc65ac768486560"
    rows = {}
    with gzip.open(TABLE,"rt") as f:
        for line,r in enumerate(csv.DictReader(f),2):
            v = tuple(float(r["side_"+k] or "nan") for k in ("384","705"))
            if not all(map(isfinite,v)):
                continue
            ranges = tuple(float(r["range_"+k]) for k in ("384","705"))
            key = tuple(r[k] for k in ("recording_384","whale_384","recording_705","whale_705","minute"))
            assert key not in rows and all(249.99<d<3500.01 for d in ranges)
            rows[key] = v,ranges,line
    assert len(rows)==356 and len({k[:-1] for k in rows})==148 and len({k[0][:8] for k in rows})==10
    return rows


def bounds(x, speed, factors):
    values = [(x+e)*f for e in (-PAD,PAD) for f in factors]
    return max(-speed,min(values)), min(speed,max(values))


def test(v,ranges,speed,factors,base):
    R = (min(ranges)-PAD)*factors[0]
    width = min(2.,base/R)
    possible = 2*asin(width/2)
    (a,b),(c,d) = sorted(bounds(x,speed,factors) for x in v)
    if a>b or c>d:
        return True, True, True, None
    gap = max(0.,asin(c/speed)-asin(b/speed))
    fails = gap>possible+1e-10
    # Direct dot product of reflected velocity directions that give
    # the two closest projections when rotating as little as possible.
    if c>b:
        closest = (b*c+sqrt((speed*speed-b*b)*(speed*speed-c*c)))/(speed*speed)
    else:
        closest = 1.
    assert fails==(closest<1.-width*width/2-1e-12)
    weak = c-b>speed*width+1e-10
    assert not weak or fails
    return fails, weak, False, (degrees(gap-possible),degrees(gap),degrees(possible),b,c)


def run(rows,speed,factors,base,show=False):
    outcomes = {k:test(v,r,speed,factors,base) for k,(v,r,_) in rows.items()}
    fails = [k for k,y in outcomes.items() if y[0]]
    empty = sum(t[2] for t in outcomes.values())
    weak = sum(t[1] for t in outcomes.values())
    days = Counter(k[0][:8] for k in rows)
    bad = Counter(k[0][:8] for k in fails)
    removed = [(len(fails)-bad[d])/(len(rows)-days[d]) for d in days]
    unequal = {k for k,(_,r,_) in rows.items() if r[0]!=r[1]}
    print(speed,*factors,base,len(fails),weak,empty,len({k[:-1] for k in fails}),len(bad),
          *(f"{x:.6f}" for x in (len(fails)/len(rows),mean(bad[d]/days[d] for d in days),min(removed),max(removed))),
          len(unequal.intersection(fails)),len(unequal))
    if show:
        for d in sorted(days):
            print("date",d,bad[d],days[d])
        short,k = max((t[3],k) for k,t in outcomes.items() if t[3] is not None)
        v,r,line = rows[k]
        print("line",line,*k,"speeds",*v,"ranges",*r)
        print("shortfall_deg minimum_deg available_deg nearest_projections",*(f"{x:.6f}" for x in short))


if __name__=="__main__":
    data = read()
    print("speed low high baseline failures weak_incl_empty empty tracks dates fraction equal_date delete_min delete_max unequal_fail unequal_total")
    for u in (2,3.5,5):
        for f in ((1,1),(.8,1.25),(.5,2)):
            run(data,u,f,296,u==3.5 and f==(.8,1.25))
    run(data,3.5,(.8,1.25),281)
