"""How much of #5622's row perturbation one change per track-minute can express."""
import csv
import gzip
import hashlib
from collections import defaultdict
from pathlib import Path
from statistics import mean, median

import numpy as np

DIR = Path(__file__).resolve().parents[1] / "forecast"
SHA = {"2017-2018": "06729f80ef6c5dec3c45b8c0662bc87da3d5834e38755fcf4b3bafbe293b8acf",
       "2019-2020": "b9ca061b65d40da193212dc7abe95c4c900007457bc58af1634baa7b7b4d91be"}


def layout(season):
    path = DIR / (season+".csv.gz")
    assert hashlib.sha256(path.read_bytes()).hexdigest() == SHA[season]
    recs = defaultdict(lambda: defaultdict(dict))
    with gzip.open(path,"rt") as f:
        for r in csv.DictReader(f):
            m = int(r["minute"])
            if not r["side"] or not 0<=m<30:
                continue
            name = r["recording"]
            day = r["site"] + name.split(".")[0] + name.split(".")[1][:8]
            track = recs[day,name][r["whale"]]
            assert m not in track
            track[m] = float(r["bearing"]), float(r["range"])
    for (day,rec), tracks in recs.items():
        angles, distances, mid = {}, {}, {}
        for i, tr in tracks.items():
            s = sorted(x for x,_ in tr.values())
            cut = None
            if s[-1]-s[0]>180:
                k = np.argmax(np.diff(s+[s[0]+360]))
                if k+1<len(s):
                    cut = s[k]
            for m,(x,d) in tr.items():
                angles[i,m] = x+360 if cut is not None and x<=cut else x
                distances[i,m] = d
            mid[i] = median(angles[i,m] for m in tr)

        def window(i, first):
            return [(i,m) for m in (first,first+1) if (i,m) in angles]

        rows = []
        for i in tracks:
            others = [j for j in tracks if abs((mid[j]-mid[i]+180)%360-180)>=15]
            for m in range(30):
                o, f = window(i,m-2), window(i,m+1)
                if not o or not f:
                    continue
                choices = [p for j in others if (p:=window(j,m-2))]
                for p in choices:
                    angle = mean(angles[k] for k in p) - mean(angles[k] for k in f)
                    rows.append(((i,m), o,p,f, np.cos(np.deg2rad(angle)),
                                 1/len(choices),mean(distances[k] for k in p)))
        if rows:
            yield (season,day,rec), rows


def chains(past):
    # A singleton pins its component. Pairs give opposite signs on
    # their endpoints, so any remaining component has one free scalar.
    graph = defaultdict(set)
    pinned = set()
    for row in past:
        nz = np.flatnonzero(row)
        if len(nz)==1:
            pinned.add(nz[0])
        else:
            a,b = nz
            graph[a].add(b)
            graph[b].add(a)
    seen, cols = set(), []
    for a in range(past.shape[1]):
        if a in seen:
            continue
        z = np.zeros(past.shape[1])
        z[a] = 1
        stack = [a]
        free = True
        while stack:
            i = stack.pop()
            seen.add(i)
            free &= i not in pinned
            for j in graph[i]:
                if z[j]:
                    free &= z[i]!=z[j]
                else:
                    z[j] = -z[i]
                    stack.append(j)
        if free:
            cols.append(z)
    result = np.array(cols).reshape(-1,past.shape[1]).T
    assert np.all(past@result == 0)
    return result


def project(a, d, eps):
    u,s,_ = np.linalg.svd(a,full_matrices=False)
    frame = u[:,s>eps]
    fit = frame @ (frame.T@d)
    assert np.linalg.norm(a.T@(fit-d))<1e-7
    return frame.shape[1], np.sum(fit**2)


def evaluate(rows):
    key,o,p,f,cos,weight,_ = zip(*rows)
    cells = sorted({k for windows in (o,p,f) for w in windows for k in w})
    track = [k[0] for k in cells]
    n = len(cells)
    w = np.sqrt(np.array(weight)/sum(weight))[:,None]

    def means(windows):
        a = np.zeros((len(windows),n))
        for i,window in enumerate(windows):
            for k in window:
                a[i,cells.index(k)] = 1/len(window)
        return a

    # Columns index independent unit-variance components.
    shocks = np.column_stack([np.ones(n)*np.sqrt(.239072),
                              np.array([[i==j for j in sorted(set(track))] for i in track])*np.sqrt(.136914),
                              np.eye(n)*np.sqrt(.612632)])
    O,P,F = map(means,(o,p,f))
    d = .2*w*((np.array(cos)[:,None]*P-O)@shocks)
    past = np.vstack([O,P])
    free = np.array([[i==j for j in sorted(set(key))] for i in key])
    _,s,v = np.linalg.svd(past,full_matrices=True)
    graph = chains(past)
    check = np.linalg.lstsq(w*F@graph, d, rcond=1e-10)[0]
    fitted = (w*F@graph)@check
    for eps in (1e-9,1e-7,1e-11):
        basis = v[(s>eps).sum():].T
        assert graph.shape==basis.shape
        r, saved = zip(*(project(a,d,eps) for a in (w*free,w*F,w*F@basis)))
        assert abs(saved[-1] - np.sum(fitted**2)) < 1e-9
        assert min(-np.diff(saved))>=-1e-9
        result = np.array([len(key),*r,np.sum(d*d),*saved])
        if eps==1e-9:
            primary = result
        else:
            assert np.max(abs(result-primary))<1e-9
    return primary


def summary(label, totals):
    a = np.sum(totals,axis=0)
    print(label, len(totals), *(int(k) for k in a[:4]), f"{a[4]:.8f}",
          *(f"{v:.7f}" for v in a[5:]/a[4]))
    return a[5:]/a[4]


def main():
    pool = dict(pair for season in SHA for pair in layout(season))
    assert sum(map(len,pool.values())) == 3353
    tests = {}
    for radius,counts in [(1200,(539,22,51,427)),(1000,(341,21,40,301))]:
        subset = {k:r for k,rows in pool.items() if (r:=[row for row in rows if row[-1]<radius])}
        days = sorted({k[1] for k in subset})
        got = (sum(map(len,subset.values())),len(days),len(subset),
               sum(len({x[0] for x in rows}) for rows in subset.values()))
        assert got==counts
        print(radius,"rows days recordings target_minutes",*got)
        tests[radius] = subset,days
    print("radius or subset / files rows ranks(target-minute, future, fixed-past) summed_square retained(three)")
    for radius,(subset,days) in tests.items():
        blocks = {k:evaluate(rows) for k,rows in subset.items()}
        summary(radius,list(blocks.values()))
        for season in SHA:
            summary(season,[r for k,r in blocks.items() if k[0]==season])
        omitted = []
        for day in days:
            y = summary("without_"+day,[r for k,r in blocks.items() if k[1]!=day])
            omitted.append(y[-1])
        print("delete-day range", f"{min(omitted):.7f}", f"{max(omitted):.7f}")


if __name__=="__main__":
    main()
