"""Independent fixed and affine checks. From project root supply the input directory.
Uses only the readers in check.py. Includes long rows, no decoder or jitter.
"""
import csv
import runpy
import sys
from datetime import datetime
from itertools import accumulate, product
from math import gcd
from pathlib import Path

base = Path(__file__).with_name("check.py")
api = runpy.run_path(str(base))
# Homogeneous vertices (A, B, D) represent intercept A/D and slope B/D.
BOX = [(a*80,b,80) for a,b in [(20000,-1), (150000,-1), (150000,1), (20000,1)]]


def clip(poly, x, limit, sign):
    """Intersect with sign*(a+b*x-limit) <= 0, keeping exact integer coordinates."""
    out, p = [], poly[-1]
    u = sign*(p[0] + x*p[1] - limit*p[2])
    for q in poly:
        v = sign*(q[0] + x*q[1] - limit*q[2])
        if u*v < 0:
            a, b, d = (abs(u)*qj + abs(v)*pj for pj,qj in zip(p,q))
            g = gcd(a,b,d)
            out.append((a//g,b//g,d//g))
        if v <= 0:
            out.append(q)
        p, u = q, v
    return out


def solve(t, budget):
    """Store one matching per model. Vertices straddling b=0 allow a fixed delay."""
    n = len(t)
    found = {}
    def visit(indices, poly, edges, spare):
        if len(indices) <= spare:
            found.setdefault("affine",edges)
            if min(v[1] for v in poly) <= 0 <= max(v[1] for v in poly):
                found["fixed"] = edges
            return
        i = indices[0]
        x = t[i]-t[0]
        for k,j in enumerate(indices[1:],1):
            d = t[j]-t[i]
            lower = clip(poly, x, d-2000, -1)
            if not lower:
                break
            strip = clip(lower, x, d+2000, 1)
            if strip:
                visit(indices[1:k]+indices[k+1:], strip, edges+[(i+1,j+1)], spare)
                if "fixed" in found:
                    return
        if spare:
            visit(indices[1:], poly, edges, spare-1)

    assert n >= 6 and len(set(t)) == n
    visit(tuple(range(n)),BOX,[],min(n-6,budget))
    return found


def real(folder):
    data = api["load_s19"](folder)
    groups = [(day,g) for day,rows in data.items() for g in api["clusters"](rows)]
    for name, blocks in [("S19A",groups), ("S04",list(api["may"](folder)))]:
        pairs = list(api["pairs"](blocks))
        for budget in (1,2):
            fixed = affine = 0
            for p in pairs:
                hit = solve(p.time,budget)
                affine += bool(hit)
                fixed += "fixed" in hit
                if hit:
                    print("match",p.day,p.name,len(p.time),"skip <=",budget,hit)
                    poly = BOX
                    for i,j in hit["affine"]:
                        x = p.time[i-1] - p.time[0]
                        gap = p.time[j-1] - p.time[i-1]
                        poly = clip(clip(poly,x,gap-2000,-1),x,gap+2000,1)
                    slopes = [b/d for a,b,d in poly]
                    print("feasible slope range", min(slopes), max(slopes))
            print(name,len(pairs),"skip <=",budget,"fixed",fixed,"affine",affine)


def anchors(folder):
    first = {}
    with api["source"](folder,"S01/DominicaCodas.csv").open(encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            key = int(row["codaNUM2018"])
            if key > 4930 or int(row["nClicks"]) != 5 or "NOISE" in row["CodaType"]:
                continue
            day = datetime.strptime(row["Date"],"%d/%m/%Y").date()
            gaps = tuple(round(float(row[f"ICI{k}"])*10**6) for k in range(1,5))
            if 2005 <= day.year <= 2012 and min(gaps) > 0:
                first.setdefault((day,gaps),(day,key,tuple(accumulate(gaps,initial=0))))
    return list(first.values())


def mixtures(folder):
    rows = anchors(folder)
    order = sorted(rows)  # Chronological by date, then numeric coda key.
    if "--text-date" in sys.argv:  # Sensitivity to raw dd/mm/yyyy ordering.
        order = sorted(rows, key=lambda r: (r[0].strftime("%d/%m/%Y"), r[1]))
    n = len(rows)
    perm = dict(zip(order,order[n//2:]+order[:n//2]))
    near = {}
    for i,r in enumerate(rows):
        j = i
        while rows[j][0] == r[0]:
            j = (j+1)%n
        near[r] = rows[j]
    print("rows, dates",n,len({r[0] for r in rows}))
    print("one-to-one same dates", [r[1] for r in rows if r[0] == perm[r][0]])
    print("arm omit attempts eligible fixed affine eligible_anchors eligible_donors affine_anchors affine_donors")
    for mode,scale in product(("same","next","half"), (100,101)):
        trials = {3:[],5:[]}
        for r in rows:
            second = {"same":r, "next":near[r], "half":perm[r]}[mode]
            if mode != "same" and second[0] == r[0]:
                continue
            t = r[2]
            y = [round(x*scale/100) for x in second[2]]
            for drop,lag in product(trials,[37000,83000,121000]):
                added = [x+lag for k,x in enumerate(y,1) if k != drop]
                if all(abs(x-z) >= 20000 for x in t for z in added):
                    hit = solve(sorted((*t,*added)),1)
                    trials[drop].append((r[1],second[1],"fixed" in hit,bool(hit)))
                else:
                    trials[drop].append(None)
        for drop,entries in [("both",trials[3]+trials[5]),*trials.items()]:
            eligible = [e for e in entries if e]
            positive = [e for e in eligible if e[3]]
            print(mode+str(scale),drop,len(entries),len(eligible),sum(e[2] for e in eligible),
                  len(positive), *(len({e[j] for e in a}) for a in (eligible,positive) for j in (0,1)))


if __name__ == "__main__":
    real(Path(sys.argv[1]))
    mixtures(Path(sys.argv[1]))
