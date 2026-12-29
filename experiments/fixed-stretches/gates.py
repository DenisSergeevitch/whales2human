"""T-4443. Aggregate only. Run with the two paths specified in README."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from collections import Counter, defaultdict
from fractions import Fraction as F
from math import sqrt, fsum
from statistics import median
from inputs import M,G,PAD,inputs,panel
from phase import phase

BINS = [(0,4),(4,10),(-4,0),(-10,-4)]


def rows(data,guarded,counts):
    for tag,date,cues,fixed,other in panel(data,guarded,counts):
        b = max(fixed+other)
        width = b+PAD
        good = phase(fixed,other,width,b,G)
        for who,dive,t in cues:
            scores = []
            for lo,hi in BINS:
                i,j = t+lo*M,t+hi*M
                obs = sum(i<u<=j for u in other)
                real = max(0,min(width,j)-max(0,i))
                grid = max(0,min(width,j+1)-max(0,i+1))
                scores.append((obs-F(real*len(other),width),
                               obs-F(grid*len(other),width),
                               obs-F(good.pairs(other,i,j),good.total)))
            yield (tag,date,who,dive,scores,bool(other),good.total,width)


def contrast(rows,column=2,equal=False):
    groups = defaultdict(lambda: [[],[]])
    for tag,date,who,dive,scores,*_ in rows:
        groups[who][dive].append([s[column] for s in scores])
    weighted = []
    for low,high in groups.values():
        u,v = len(low),len(high)
        if min(u,v)<5:
            continue
        def means(z):
            return [fsum(map(float,v))/len(z) for v in zip(*z)]
        d = [a-b for a,b in zip(means(high),means(low))]
        w = 1 if equal else sqrt(u*v/(u+v))
        weighted.append((d,w,u+v,v))
    if not weighted:
        return None
    scale = fsum(z[1] for z in weighted)
    parts = [fsum(d[i]*w for d,w,*_ in weighted)/scale for i in range(4)]
    totals = [sum(z[i] for z in weighted) for i in (2,3)]
    gate = parts[0]+parts[1]-parts[2]-parts[3]
    return [*parts,gate,len(weighted),*totals]


def test(rows):
    a,b = contrast(rows,0),contrast(rows,2)
    if a is None:
        return None
    return (b[4]>0 and b[4]>=a[4]/2, b[1]>=b[4]/2)


def dates(rows):
    dates = sorted({r[1] for r in rows})
    tags = {}
    out = []
    for day in dates:
        c = Counter(r[0] for r in rows if r[1]==day)
        tags[day] = min(c,key=lambda t:(-c[t],t))
        left = [r for r in rows if r[1]!=day]
        s = contrast(left)
        if s is not None:
            out.append((s,test(left)))
    print("dates, defined deletions, retaining first, second, both",len(dates),len(out),
          sum(x[0] for _,x in out),sum(x[1] for _,x in out),sum(all(x) for _,x in out))
    for k in (0,1,4):
        v = [s[k] for s,_ in out]
        print("deletion range",k,f"{min(v):+.8f} {max(v):+.8f}")
    return [r for r in rows if tags[r[1]]==r[0]]


def show(label,z):
    if z is None:
        print(label,"undefined")
        return
    print(label,*(f"{v:+.9f}" for v in z[:5]),*z[5:])


def run(data,guarded):
    counts = Counter()
    r = list(rows(data,guarded,counts))
    print("guarded" if guarded else "original screening")
    print(" | ".join(f"{k} {v}" for k,v in sorted(counts.items())))
    print("cue tags and dates",len({x[0] for x in r}),len({x[1] for x in r}))
    # Rebuild the per-stretch panel so identical summaries are not collapsed.
    supports = []
    for _,_,cues,f,o in panel(data,guarded,Counter()):
        if o:
            b = max(f+o)
            u = phase(f,o,b+PAD,b,G)
            supports.append((u.total,u.width,len(cues)))
    print("active stretches, singleton phase stretches, cues there",
          len(supports),sum(t==1 for t,w,n in supports),sum(n for t,w,n in supports if t==1))
    v = [t/w for t,w,_ in supports]
    print("phase fraction min median mean max",*(f"{s:.10g}" for s in (min(v),median(v),fsum(v)/len(v),max(v))))
    print("columns (0,4] (4,10] (-4,0] (-10,-4] asymmetry groups cues sinking")
    for j,key in enumerate(["continuous","full grid","kept phases"]):
        show(key,contrast(r,j))
    print("prediction",test(r))
    if not guarded:
        assert counts["copies"]==23 and counts["collapsed"]==2
        z = contrast(r,0)
        assert z[5]==12 and abs(z[0]+0.023)<=0.0015 and abs(z[4]-0.173)<=0.0015
        show("equal full",contrast(r,0,True))
        show("equal kept",contrast(r,2,True))
        single = dates(r)
        show("one view full",contrast(single,0))
        show("one view kept",contrast(single,2))
        print("one view prediction",test(single))


if __name__=="__main__":
    data = inputs(*sys.argv[1:])
    for guarded in (False,True):
        run(data,guarded)
