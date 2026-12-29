"""Exact FRAM image-pair recount with rational inversion and forward distances."""
import csv
from fractions import Fraction as Q
from hashlib import sha256
from itertools import permutations
from math import hypot, sqrt
from pathlib import Path
import sys

parent = (-808, 3392)
images = (*parent, -3392, 5008)


def error(r, z, route, extra):
    direct = hypot(r, z-808)
    return hypot(*(hypot(r, z-h)-direct-float(d) for h,d in zip(route,extra)))


def solution(route, extra):
    # For each image h and excess d, direct length = offset - slope * depth.
    (a,b),(c,e) = [((h*h-808**2-d*d)/(2*d), (h-808)/d) for h,d in zip(route,extra)]
    if b == e:
        return
    z = (a-c)/(b-e)
    direct = a-b*z
    r2 = direct**2-(z-808)**2
    if direct < 0 or not 20 <= z <= 2050 or not 50**2 <= r2 <= 20000**2:
        return
    for h,d in zip(route,extra):
        assert (direct+d)**2 == r2+(z-h)**2
    r = sqrt(r2)
    assert error(r,float(z),route,extra) <= 1e-6
    return r,float(z)


def count(label, records):
    print(label)
    for name,predicate in [
        ("selected",lambda p,q: True), ("parent",lambda p,q: p),
        ("alternative",lambda p,q:q), ("both",lambda p,q:p and q)]:
        files = [file for file,flag,p,q in records if predicate(p,q)]
        print(name, "windows files", len(files),len(set(files)))
    spans = [(max(coords)-min(coords)) for file,flag,p,q in records if p and q
             for coords in zip(*(p+q))]
    if spans:
        for i,key in enumerate(("range","depth")):
            print(key,"span min max (m)",f"{min(spans[i::2]):.6f}",f"{max(spans[i::2]):.6f}")


def verify(path, pin, expected):
    assert sha256(path.read_bytes()).hexdigest() == pin
    records,errors = [],[]
    with path.open(newline="") as stream:
        for row in csv.DictReader(stream):
            if row["real_rz"] != "1":
                continue
            extra = tuple(Q(row[key])*1475/1000 for key in ("lag1_ms","lag2_ms"))
            r,z = float(row["r_m"]),float(row["z_m"])
            errors.append(min(error(r,z,p,extra) for p in permutations(parent)))
            p,q = [],[]
            for route in permutations(images,2):
                point = solution(route,extra)
                if point:
                    (p if set(route)==set(parent) else q).append(point)
            records.append((row["file"],row["unique_bottom_zone"]=="1",p,q))
    assert len(records)==expected and max(errors)<=15.05
    print(path.name,"rounded fits",len(errors),"maximum residual (m)",f"{max(errors):.9f}")
    count("all",records)
    count("unique_bottom_zone", [record for record in records if record[1]])


folder = Path(sys.argv[1])
verify(folder/"test_windows.csv","212a43c98db87017c898827a04f27c5f6a8767de705b17df2bc2e76098661115",6)
verify(folder/"test_windows_wave2.csv","b8dc152b67823c9c4cdd7bb9d571efaae07db657a06b34fbbb8cbea351c9582f",15)
