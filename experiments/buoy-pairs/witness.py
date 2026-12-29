"""Construct actual times and paths at synchronized receivers."""
from collections import Counter
from dataclasses import replace
from itertools import product
from math import dist
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from clocks import BUOYS, F, SETTINGS, Test, locations, panel
from rays import merge, search_direct
from score import signed
from sync import ASSIGNMENTS, C, MM, minus, norm2

SHIFTS = sorted((d for d in product(range(-2000,2001,500),repeat=3)
                 if norm2(d)<=2000**2),key=lambda d:(norm2(d),d))


def candidates(p, mm, extra):
    rows = product((0,1),repeat=4) if extra else ((0,)*4,(1,)*4)
    offsets = (0,-1000,1000,-2000,2000) if extra else (0,-450,450,-900,900)
    for take in rows:
        marks = {s:p.arrivals_us[r][s] for s,r in zip(BUOYS,take)}
        for signs in product((1,-1),repeat=4):
            xyz = {}
            for j,r in enumerate(take):
                x,y,h = mm[4*r+j]
                xyz[BUOYS[j]] = F(x,1000),F(y,1000),F(signs[j]*h,1000)
            trial = replace(p,positions=xyz,arrivals_us=(marks,))
            yield from search_direct(trial,0,offsets,proposal=True)


def allowed(t, pt, targets, receivers, tolerance):
    """Union of U windows at one buoy, before any position adjustment."""
    times = []
    for mark,(x,y,h) in zip(targets,receivers):
        d = mark-dist(pt,(x,y,h))*MM/C
        s = mark-dist(pt,(x,y,-h))*MM/C
        times.append((d,s,d,s))
    intervals = []
    for j,k in ASSIGNMENTS:
        a,b = times[0][j],times[1][k]
        if (j<2 and abs(t-a)>tolerance) or (k<2 and abs(t-b)>tolerance):
            continue
        if j<2 and k<2:
            return [(t-2000000,t+2000000)]
        if j<2:
            a = b
        elif k<2:
            b = a
        intervals.append((max(a,b)-tolerance,min(a,b)+tolerance))
    return merge(intervals)


def confirm(t, u, pt, targets, receivers, extra):
    """Integer squared ranges, common station displacement, no clock offset."""
    for shift in (SHIFTS if extra else [(0,0,0)]):
        valid = []
        for mark,(x,y,h) in zip(targets,receivers):
            x,y,h = x+shift[0],y+shift[1],h+shift[2]
            if h <= 0:
                raise ValueError("station above surface")
            row = []
            for emitted in (t,u):
                dt = mark-emitted
                for z in (h,-h):
                    d2 = norm2(minus(pt,(x,y,z)))*MM**2
                    row.append(dt>=-1000 and
                               (max(0,dt-1000)*C)**2 <= d2 <= ((dt+1000)*C)**2)
            valid.append(row)
        for a,b in ASSIGNMENTS:
            if valid[0][a] and valid[1][b]:
                return shift,a,b


def find(p, marks, mm, extra=False):
    stations = [(mm[j],mm[j+4]) for j in range(4)]
    tol = 2370 if extra else 1000
    for pt,t in candidates(p,mm,extra):
        windows = [(t-2000000,t-1),(t+1,t+2000000)]
        for obs,pair in zip(marks,stations):
            bounds = allowed(t,pt,obs,pair,tol)
            windows = merge((max(a,c),min(b,d)) for a,b in windows for c,d in bounds)
            if not windows:
                break
        for a,b in windows:
            u = round((a+b)/2)
            labels = []
            for obs,pair in zip(marks,stations):
                result = confirm(t,u,pt,obs,pair,extra)
                if not result:
                    break
                labels.append(result)
            if len(labels)==4:
                return pt,t,u,labels


def encode(witness,rival):
    first = second = "-"
    if witness:
        pt,t,u,labels = witness
        # The table certifies unadjusted positions only.
        assert all(shift == (0,0,0) for shift,_,_ in labels)
        first = " ".join(map(str,(*pt,t,u,*(f"{a}{b}" for _,a,b in labels))))
    if rival:
        a,t,b,u = rival
        second = " ".join(map(str,(*a,t,*b,u)))
    return first,second


def run(folder,out):
    stats = Counter()
    print("table","first","second","test","stationary","distinct",sep="\t",file=out)
    for p,marks,mm,nominal,motion in panel(folder):
        test = Test(nominal)
        ref = BUOYS.index(p.group[-1])
        src = (*nominal[ref][:2],500000)
        predicted = [tuple(round(dist(src,(x,y,z))*MM/C) for z in (h,-h))
                     for x,y,h in nominal]
        if test.solve(predicted,single=True) != "open":
            raise ValueError("true control lost")
        stats["checks"] += 1
        special = signed(p,1) or signed(p,-1)
        if special:
            stats["T-3114 cases"] += 1
            for k,opt in SETTINGS.items():
                stats["single excluded "+k] += test.solve(marks,motion,single=True,**opt)!="open"
        decision = test.solve(marks,motion)
        rival = locations(p,mm)
        if decision != "open":
            print(p.group[0],*p.lines,decision,*encode(None,rival),sep="\t",file=out)
            continue
        stats["tested"] += 1
        witness = find(p,marks,mm)
        if witness:
            if test.solve(marks,motion,**SETTINGS["nominal"]) != "open":
                raise ValueError("successful witness vetoed")
            stats["stationary"] += 1
            stats["T-3114 stationary"] += special
            stats["also distinct"] += bool(rival)
            stats[p.group[2]] += 1
        if special and not witness:
            witness = find(p,marks,mm,True)
            stats["extra"] += bool(witness)
        print(p.group[0],*p.lines,decision,*encode(witness,rival),sep="\t",file=out)
        if "--details" in sys.argv:
            print("stationary",p.group[0],p.lines,witness,flush=True)
    print("counts",sorted(stats.items()))


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    with (folder/"proofs.tsv").open("w",encoding="utf8",newline="\n") as output:
        run(folder,output)
