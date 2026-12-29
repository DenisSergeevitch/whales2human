"""Find geometric witnesses at the reported delays, without processing audio."""
import csv
import hashlib
import itertools
import math
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

IMAGES = (-808, 3392, -3392, 5008)
LIMITS = ([50, 20], [20000, 2050])
INPUTS = [
    ("test_windows.csv", "212a43c98db87017c898827a04f27c5f6a8767de705b17df2bc2e76098661115", 6),
    ("test_windows_wave2.csv", "b8dc152b67823c9c4cdd7bb9d571efaae07db657a06b34fbbb8cbea351c9582f", 15),
]


def residual(point, images, delays):
    r, z = point
    d = math.hypot(r, z-808)
    return [math.hypot(r, z-a)-d-lag for a, lag in zip(images, delays)]


def exact(images, delays):
    mat = [[2*t, 2*(a-808)] for a,t in zip(images, delays)]
    rhs = [a*a-808**2-t*t for a,t in zip(images, delays)]
    try:
        d,z = np.linalg.solve(mat, rhs)
    except np.linalg.LinAlgError:
        return None
    square = d*d-(z-808)**2
    if d <= 0 or square <= 0:
        return None
    point = (math.sqrt(square), z)
    if all(lo <= x <= hi for lo,x,hi in zip(LIMITS[0],point,LIMITS[1])):
        if math.hypot(*residual(point,images,delays)) <= 1e-6:
            return point
    return None


def tolerant(images, delays):
    for start in itertools.product((1500,4500,9000),(300,800,1300)):
        fit = least_squares(residual,start,bounds=LIMITS,args=(images,delays),max_nfev=150)
        if math.hypot(*fit.fun) <= 15:
            return True
    return False


def check(row, label):
    delays = [float(row[k])*1.475 for k in ("lag1_ms","lag2_ms")]
    reported = [float(row[k]) for k in ("r_m","z_m")]
    assert min(math.hypot(*residual(reported,p,delays))
               for p in itertools.permutations(IMAGES[:2])) <= 15.05
    fits = [[],[]]
    orders = [[],[]]
    for pair in itertools.permutations(IMAGES,2):
        k = int(set(pair) != set(IMAGES[:2]))
        orders[k].append(pair)
        point = exact(pair,delays)
        if point is not None:
            fits[k].append((pair,point))
    both = all(fits)
    loose = all(group or any(tolerant(p,delays) for p in routes)
                for group,routes in zip(fits,orders))
    coords = [point for group in fits for _,point in group]
    spans = [max(col)-min(col) for col in zip(*coords)] if coords else [0,0]
    print(label, "flag",row["unique_bottom_zone"],"exact counts",len(fits[0]),len(fits[1]),
          "spans_m %.2f %.2f"%tuple(spans),"within15",int(loose))
    for group in fits:
        for (a,b),(r,z) in group:
            print("  images %d %d range_depth_m %.6f %.6f"%(a,b,r,z))
    return row["file"], int(row["unique_bottom_zone"]), both, loose


for wave,(name,pin,total) in enumerate(INPUTS,1):
    path = Path(sys.argv[1])/name
    assert hashlib.sha256(path.read_bytes()).hexdigest() == pin
    with path.open() as f:
        results = [check(row,f"W{wave} row{i}") for i,row in enumerate(csv.DictReader(f),1)
                   if int(row["real_rz"]) == 1]
    assert len(results) == total
    for label,group in [("all",results),("flagged",[v for v in results if v[1]])]:
        for tag,k in [("total",None),("exact",2),("within15",3)]:
            selected = [v for v in group if k is None or v[k]]
            print("wave",wave,label,tag,"windows files",len(selected),len({v[0] for v in selected}))
