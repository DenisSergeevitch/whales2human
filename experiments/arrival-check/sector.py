"""Post hoc specificity test at a fixed six degrees from the earlier direction."""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from audit import RATE, direction, offsets, read, evaluate
from roster import verified

ANGLES = tuple(range(0,360,45))


def outside(u):
    up = direction(90,90)
    h = np.cross(up,u)
    h /= np.linalg.norm(h)
    v = np.cross(u,h)
    g = np.deg2rad(6.)
    for angle in ANGLES:
        a = np.deg2rad(angle)
        d = np.cos(g)*u + np.sin(g)*(np.cos(a)*h+np.sin(a)*v)
        assert abs(np.dot(d,u)-np.cos(g)) < 1e-12
        yield angle,d


def matches(results):
    peaks = [s.peak for s in results]
    return all(s.vote==1 for s in results) and max(peaks)-min(peaks)<=16


def compare(x, y, origin, p):
    def test(d, fixed=None):
        opts = []
        for k in range(4):
            tri,delta = offsets(d,k)
            i = fixed[k].peak if fixed else None
            opts.append(evaluate(x,y,origin,p.time,tri,k,delta,i))
        return opts

    u = direction(p.bearing,p.height)
    base = test(u)
    if not matches(base):
        return None
    wins, both, dominates = [],[],[]
    for angle,d in outside(u):
        aligned = test(d,base)
        if not matches(aligned):
            continue
        wins.append(angle)
        if all(a.a**2 >= b.a**2 for a,b in zip(aligned,base)):
            dominates.append(angle)
            print("Dominates",p.index,angle,"changes in A",
                  *(f"{a.a**2-b.a**2:+.6f}" for a,b in zip(aligned,base)))
        rescanned = test(d)
        steps = [a.peak-b.peak for a,b in zip(rescanned,base)]
        if matches(rescanned) and max(map(abs,steps))<=16:
            both.append(angle)
        if p.index in (168,220):
            margin = min(r.a**2-r.b**2 for r in aligned)
            print("Witness",p.index,angle,"min A-B",f"{margin:.6f}","rescan shifts",*steps,
                  "strict",angle in both)
    return wins,both,dominates


def report(rows):
    print("Angle order", *ANGLES)
    for name, fn in (("visible",lambda p:p.kind=="visible"),("gap",lambda p:p.kind=="gap"),
                     ("unlisted",lambda p:p.kind=="gap" and not p.listed)):
        cases = {p:r for p,r in rows.items() if fn(p)}
        print(name,"total, any fixed, both, fixed A at least original on all faces",len(cases),
              *(sum(bool(v[i]) for v in cases.values()) for i in range(3)))
        for j in (0,1):
            print(("fixed","both")[j],*(sum(a in r[j] for r in cases.values()) for a in ANGLES))
        do = sorted({p.day for p in cases})
        for day in do:
            some = [v for p,v in cases.items() if p.day==day]
            print(day,len(some),*(sum(bool(v[i]) for v in some) for i in range(3)))
        if name=="gap":
            for j in (0,1):
                frac = []
                for day in do:
                    rest = [v for p,v in cases.items() if p.day!=day]
                    frac.append(sum(bool(v[j]) for v in rest)/len(rest))
                print("Omit day",("fixed","both")[j],f"{min(frac):.6f}",f"{max(frac):.6f}")
    for p,v in rows.items():
        if p.index in (168,220):
            print("Probe",p.index,"fixed",v[0],"both",v[1],"dominates",v[2])


def main(tables,audio):
    keep = {}
    for name,group in sorted(verified(tables,audio).items()):
        if not group:
            continue
        blocks = read(audio/name,group)
        for p in group:
            sec = p.time//RATE
            x,y = (np.concatenate([blocks[s][i] for s in (sec-1,sec,sec+1)]) for i in (0,1))
            result = compare(x,y,(sec-1)*RATE,p)
            if result is not None:
                keep[p] = result
    report(keep)


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
