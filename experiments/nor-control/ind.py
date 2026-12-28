"""Independent exact fixed-point search within the five audit lists."""
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
import csv
import sys

import numpy as np
from scipy.spatial import cKDTree

PIN = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
S = 10**13
TOL = S//200
TAGS = ("241a","241b","243a","248a","248b")


def load(path):
    names = {f'"sw19_{t}"'.encode():t for t in TAGS}
    lists = {t:[] for t in TAGS}
    check = sha256()
    with path.open("rb") as source:
        for line in source:
            check.update(line)
            if b"sw19_24" in line:
                _,stamp,key,_ = line.split()
                if key in names:
                    v = Decimal(stamp.decode())*S
                    assert int(v)==v
                    lists[names[key]].append(int(v))
    if check.hexdigest()!=PIN:
        raise ValueError("Unexpected clall digest")
    for t,values in lists.items():
        marks = np.array(sorted(values),dtype=np.int64)
        gaps = np.lib.stride_tricks.sliding_window_view(np.diff(marks),12)
        good = np.all((gaps>=3*S//10)&(gaps<=2*S),axis=1)
        where = np.arange(len(gaps))[::13]
        idx = where[good[where]]
        early = marks[idx]-marks[0]<marks[-1]-marks[idx]
        yield t,gaps[good],gaps[idx],early


def search(path):
    data = list(load(path))
    for target,windows,_,_ in data:
        # Accepted gap coordinates and differences are exact in binary64.
        assert 24*S < 2**53
        tree = cKDTree(windows)
        spans = np.sort(windows.sum(axis=1))
        for query,_,points,early in data:
            if target==query:
                continue
            def hits(x):
                # SciPy's distance upper bound is strict.
                d,_ = tree.query(x,p=np.inf,distance_upper_bound=TOL+1)
                return d<=TOL
            forward,reverse = hits(points),hits(points[:,::-1])
            sums = points.sum(axis=1)
            pace = np.searchsorted(spans,sums-12*TOL)<np.searchsorted(spans,sums+12*TOL,side="right")
            for label,idx in (("early",early),("late",~early),("full",slice(None))):
                yield dict(query=query,target=target,half=label,eligible=len(points[idx]),
                           windows=len(windows),hits=int(forward[idx].sum()),
                           reverse=int(reverse[idx].sum()),pace=int(pace[idx].sum()))


def survivors(rows,drop):
    removed = {"248a","248b"}
    picks = {}
    for q in TAGS:
        for h in ("early","late"):
            pool = [r for r in rows if r["query"]==q and r["half"]==h
                    and not (drop and {q,r["target"]}==removed)]
            a,b = sorted(pool,key=lambda r:-r["hits"])[:2]
            if a["hits"]>b["hits"] and a["hits"]>=10*max(1,a["reverse"]):
                picks[q,h] = a["target"]
    return [(x,y) for x in TAGS for y in TAGS if x<y and all(
        picks.get((x,h))==y and picks.get((y,h))==x for h in ("early","late"))]


if __name__=="__main__":
    rows = list(search(Path(sys.argv[1])))
    assert len(rows)==60
    print("subset survivors before and after removal",survivors(rows,False),survivors(rows,True))
    with Path(__file__).with_name("ind.csv").open("w",newline="") as out:
        writer = csv.DictWriter(out,rows[0].keys(),lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
