"""Apply the calibrated-clock veto to the original 108 examples."""
from collections import Counter
from dataclasses import replace
from hashlib import sha256
from math import dist
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bound import C, F, count
from rays import stationary, two_locations
from score import BUOYS, inputs
from sync import Test, ceil_sqrt, minus, norm2

SETTINGS = {
    "published": {},
    "nominal": {"radius_mm":0, "clock_us":0},
    "wide": {"radius_mm":5000, "error_us":3000},
    "10ms": {"clock_us":10000},
}


def panel(folder):
    pairs = [p for p in inputs()[0] if p.reference()]
    raw = (folder/"station-mm.tsv").read_bytes().replace(b"\r\n",b"\n")
    if sha256(raw).hexdigest() != "6bc8585b198c46b1f091c6382f4891021c9e2fe7957c2e0e5e7652e3d7ab9df4":
        raise ValueError("check station positions")
    for p,row in zip(pairs,raw.decode().splitlines()[1:],strict=True):
        prefix,i,j,*cols = row.split()
        if (prefix,int(i),int(j)) != (p.group[0],*p.lines):
            raise ValueError("different pair")
        mm = [tuple(map(int,cols[k:k+3])) for k in range(0,24,3)]
        marks = [tuple(t[i] for t in p.arrivals_us) for i in BUOYS]
        nominal = [mm[j+4*(b<a)] for j,(a,b) in enumerate(marks)]
        motion = [ceil_sqrt(norm2(minus(x,y))) for x,y in zip(mm[:4],mm[4:])]
        yield p,marks,mm,nominal,motion


def locations(p,mm):
    def with_stations(points):
        xyz = {i:tuple(F(q,1000) for q in pos) for i,pos in zip(BUOYS,points)}
        return replace(p,positions=xyz)
    return two_locations(with_stations(mm[:4]), with_stations(mm[4:]))


def controls(test,mm,ref):
    ref = BUOYS.index(ref)
    x,y,_ = mm[ref]
    point = x,y,500000
    moving = x+250,y,500000
    other = max(mm,key=lambda pos: dist((x,y),pos[:2]))[:2]+(500000,)

    def time(source,i,image=False):
        a,b,h = mm[i]
        return dist(source,(a,b,-h if image else h))*1000/float(C)

    sent = 25000+time(point,ref)-time(other,ref)
    known = {"image":[],"moving":[],"split":[],"far":[]}
    for i in range(4):
        d = round(time(point,i))
        r = round(time(point,i,True))
        u = round(25000+time(moving,i))
        v = round(25000+time(moving,i,True))
        known["image"].append((d,r))
        known["moving"].append((d,v) if i in (0,2) else (r,u))
        known["split"].append((d,r) if i<2 else (u,v))
        known["far"].append((d,round(sent+time(other,i))))
    for name,marks in known.items():
        result = test.solve(marks)
        if name != "far" and result != "open":
            raise ValueError((name,result))
        yield name,result


def run(folder):
    records, plants = [], Counter()
    separation = []
    for p,marks,mm,nominal,motion in panel(folder):
        test = Test(nominal)
        sep = max(motion)
        separation.append(sep)
        plants.update(controls(test,nominal,p.group[-1]))
        fitted = count(p.gaps,p.positions)[0]==2 and bool(stationary(p))
        rival = locations(p,mm)
        answers = {k:test.solve(marks,motion,**opt) for k,opt in SETTINGS.items()}
        records.append((p.group[2],fitted,bool(rival),answers))
        if "--details" in sys.argv:
            print(p.group[2],p.group[0],p.lines,fitted,rival,answers,flush=True)

    print("controls",sorted(plants.items()))
    print("station separation >0 cases",sum(d>0 for d in separation),"maximum mm",max(separation))
    print("old stationary examples",sum(f for _,f,_,_ in records),
          "new two-location witnesses",sum(r for _,_,r,_ in records))
    print("setting n duration geometry total-veto old-stationary-veto two-location-veto")
    for k in SETTINGS:
        print(k,*summary(records,k))
    print("published by date, followed by veto/total on other dates")
    total = summary(records,"published")[3]
    for day in sorted(set(r[0] for r in records)):
        take = [r for r in records if r[0]==day]
        cells = summary(take,"published")
        print(day,*cells,total-cells[3],"/",len(records)-len(take))


def summary(data,k):
    freq = Counter(r[3][k] for r in data)
    veto = [r for r in data if r[3][k] != "open"]
    return (len(data),freq["duration"],freq["geometry"],len(veto),
            sum(r[1] for r in veto),sum(r[2] for r in veto))


if __name__ == "__main__":
    run(Path(sys.argv[1]))
