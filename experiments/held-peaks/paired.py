"""Post hoc check at linked positions and within a single triplet."""
from collections import Counter
from fractions import Fraction as F
from hashlib import file_digest
from pathlib import Path
import sys

import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
from measure import load, path, project, reader  # noqa: E402


def decisions(peaks, query, target):
    a, b, _, d = peaks(query)
    return sum(abs(p-target)<=32 for p in (a,b,d) if p>=0) >= 2


def assess(x, y, j, readers):
    p, _, scale = project(x,y,j)
    u = 1 if j==0 else 0
    delta = F(x[j]-x[u])-scale*(y[j]-y[u])
    return (readers[16](x[j])[2]>=0, abs(p-x[j])<=32, delta, scale,
            {factor: tuple(decisions(peak, at, x[j]) for at in (p,x[j]))
             for factor, peak in readers.items()})


def pairs(folder, audio):
    pins, examples = load(folder)
    unique, mixed, already = {}, {}, set()
    plain, greedy = [], []
    for files, r in examples:
        if r["reference"] != "E":
            continue
        x, y = path(r, "b"), path(r, "d")
        measures = []
        for path_name, here, there in zip(files, (x,y), (y,x)):
            if path_name not in already:
                with (audio/path_name).open("rb") as src:
                    assert file_digest(src,"sha256").hexdigest()==pins[path_name]
                already.add(path_name)
            with sf.SoundFile(audio/path_name) as f:
                checks = {k:reader(f,k) for k in (8,16,32)}
                triplet = [assess(here, there, j, checks) for j in range(3)]
            measures.append(triplet)
            if len({v[0] for v in triplet})==2:
                mixed.setdefault((path_name,here), (r["day"],triplet))
        for j,(a,b) in enumerate(zip(*measures)):
            assert a[3]*b[3]==1 and a[2] == -a[3]*b[2]
            key = (files[0],x[j]),(files[1],y[j])
            if a[0] != b[0]:
                if not a[0]:
                    a,b = b,a
                unique.setdefault(key, (r["day"],a,b))
    used = set()
    for key,val in unique.items():
        plain.append(val)
        if not used.intersection(key):
            greedy.append(val)
            used.update(key)
    return plain, greedy, mixed


def panel(rows):
    dates = sorted({d for d,*_ in rows})
    print("pairs", len(rows), "dates", len(dates))
    if not rows:
        return
    for k in (8,16,32):
        for i, center in enumerate(("project","center")):
            tab = Counter((a[4][k][i],b[4][k][i]) for d,a,b in rows)
            net = sum(x[4][k][i]-y[4][k][i] for _,x,y in rows)
            print(k, center, *(tab[t] for t in [(1,1),(1,0),(0,1),(0,0)]),
                  "mean difference", F(net,len(rows)))
    for drop in dates:
        rest = [r for r in rows if r[0]!=drop]
        diffs = [sum(a[4][16][j]-b[4][16][j] for _,a,b in rest) for j in (0,1)]
        print("drop",drop,"n",len(rest),"project and center net",*diffs)


def triples(mixed):
    def diff(row,j):
        return sum(F(sum(a[4][16][j] for a in row if a[0]==state),
                     sum(a[0]==state for a in row))*(1 if state else -1)
                   for state in (True,False))
    print("Distinct mixed triples",len(mixed),"dates",len({d for d,_ in mixed.values()}))
    for i,name in enumerate(("project","center")):
        ds = [diff(r,i) for d,r in mixed.values()]
        print(name,"equal-triplet D",sum(ds)/len(ds),"positive, zero, negative",
              sum(d>0 for d in ds),ds.count(0),sum(d<0 for d in ds))


if __name__ == "__main__":
    linked, disjoint, mixed = pairs(*map(Path,sys.argv[1:]))
    print("Both / pass side only / fail side only / neither")
    assert disjoint == linked
    print("Paired and greedy disjoint sets agree")
    panel(linked)
    print("Both within two ms")
    panel([r for r in linked if r[1][1] and r[2][1]])
    triples(mixed)
