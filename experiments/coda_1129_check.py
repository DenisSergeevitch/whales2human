"""T-1129. Independent grouped check of the sound speed comparison.

No archived files extracted to disk. Use the pinned Hokkaido survey archive
and the SeaGap field definitions listed in the registration.
"""
from collections import defaultdict
from decimal import Decimal
from hashlib import sha256
from math import ceil, cos, dist, floor, fsum, isfinite, radians, sin
from pathlib import Path
from statistics import fmean, median
import sys
import tarfile

import numpy as np
from scipy.optimize import brentq

PIN = "9b2ee41377c41c379b5bf19c626b31a687a4076f8571ad5d8739239df5d7369a"
ORDER = ("KS-19-12", "KS-20-16", "KS-21-05", "D3K22-01", "KS-23-04",
         "D3K23-01", "KS-24-07")
SITES = ("G21", "G22", "G23")


def inputs(path):
    if sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError("Unexpected archive")
    files = defaultdict(dict)
    with tarfile.open(path, "r|gz") as archive:
        for member in archive:
            fields = member.name.split("/")
            if not member.isfile() or not fields[-1].endswith(".inp") or fields[-1].startswith("."):
                continue
            site = fields[1]
            key = fields[2].split("_")[0] if len(fields) == 4 else "fixed"
            assert site in SITES and (key in ORDER or key == "fixed")
            assert fields[-1] not in files[site, key]
            files[site, key][fields[-1]] = archive.extractfile(member).read().splitlines()
    assert len(files) == 21
    return files


def head(row, arm):
    """Extrinsic y, x, -z rotations using scalar trigonometry."""
    east, north, up = row[:3]
    h, p, r = map(radians, row[3:])
    x, y, z = arm
    x, z = x*cos(r)+z*sin(r), z*cos(r)-x*sin(r)
    y, z = y*cos(p)-z*sin(p), y*sin(p)+z*cos(p)
    return east+x*cos(h)+y*sin(h), north+y*cos(h)-x*sin(h), up+z


def unpack(data):
    arm = tuple(map(float, data["tr-ant.inp"][0].split()))
    profile = np.array([line.split() for line in data["ss_prof.inp"]], dtype=float)
    assert len(arm)==3 and profile.shape[1]==2 and np.all(np.isfinite(profile))
    assert np.all(np.diff(profile[:,0])>0) and np.all(profile[:,1]>0)
    return arm, profile.T


def records(data, arm, target):
    """Retain every calibration record or the earliest eligible record per bin."""
    kept = {}
    count = 0
    for n, line in enumerate(data["obsdata.inp"], 1):
        cols = line.split()
        if len(cols)!=18:
            raise ValueError("Unexpected row shape")
        if int(cols[17])!=1 or int(cols[0]) not in target:
            continue
        count += 1
        t = Decimal(cols[2].decode("ascii"))
        k = floor(t/300) if len(target)==1 else n
        if k not in kept or kept[k][0]>t:
            kept[k] = t, n, cols
    rows = []
    for _, n, cols in sorted(kept.values()):
        a = list(map(float,cols))
        if not all(map(isfinite,a)) or a[1]<=0 or (len(target)==1 and a[9]<=a[2]):
            raise ValueError("Invalid selected observation")
        legs = (head(a[3:9],arm),head(a[10:16],arm))
        rows.append((n,int(a[0])-1,a[1],legs))
    return count,rows


def ray(a,b,profile,step):
    span = a[2]-b[2]
    assert span>0 and -b[2]<=profile[0,-1]
    n = ceil(span/step)
    dz = span/n
    depths = -a[2]+(np.arange(n)+.5)*dz
    c = np.interp(depths,*profile)
    ratio = c/c.max()
    distance = dist(a[:2],b[:2])

    def mismatch(q):
        # q is horizontal slowness multiplied by the maximum layer speed.
        s = q*ratio
        return dz*np.sum(s/np.sqrt((1-s)*(1+s)))-distance

    upper = np.nextafter(1.,0.)
    if mismatch(upper)<0:
        return None
    solution = brentq(mismatch,0.,upper,xtol=1e-14)
    s = solution*ratio
    return float(dz*np.sum(1/(c*np.sqrt((1-s)*(1+s)))))


def fmt(a):
    return " ".join(f"{x:.8f}" for x in a)


def average(rows):
    return tuple(map(fmean,zip(*rows)))


def score(visits, omit_site=None, omit_cruise=None):
    selected = defaultdict(list)
    for (site, cruise), loss in visits.items():
        if site!=omit_site and cruise!=omit_cruise:
            selected[cruise].append(loss)
    return average(average(rows) for rows in selected.values())


def gains(values):
    return [x-values[3] for x in values[:3]]


def evaluate(surveys, target, step):
    print("transponder",target,"step",step,"order 1500 calibrated preceding local")
    visits, totals = {}, []
    filtered = {}
    n_eligible, n_bins, n_rejected = 0,0,0
    for site in SITES:
        stations = [tuple(map(float,s.split())) for s in surveys[site,"fixed"]["pxp-ini.inp"]]
        training = surveys[site,ORDER[0]]
        arm, previous = unpack(training)
        n, rows = records(training, arm, {1,2,3})
        speeds = [sum(dist(a,stations[k]) for a in legs)/tt for _,k,tt,legs in rows]
        assert n==len(speeds)
        speed = median(speeds)
        # Column 10 is unused in median-speed calibration. Some July rows have
        # nonincreasing secondary times. Preserve the planned all-ping result
        # and add an explicitly post-inspection, chronology-clean sensitivity.
        def ordered(n):
            raw = training["obsdata.inp"][n-1].split()
            return float(raw[9])>float(raw[2])
        valid = [v for row,v in zip(rows,speeds) if ordered(row[0])]
        alt = median(valid)
        print("calibration",site,n,round(speed,8),"increasing times",len(valid),round(alt,8))
        for cruise in ORDER[1:]:
            if (site,cruise) not in surveys:
                continue
            survey = surveys[site,cruise]
            arm, present = unpack(survey)
            n, rows = records(survey, arm, {target})
            n_eligible += n
            n_bins += len(rows)
            errors, alt_errors = [], []
            worst = None
            for number,k,tt,legs in rows:
                station = stations[k]
                travel = [ray(leg,station,profile,step)
                          for profile in (previous,present) for leg in legs]
                if None in travel:
                    n_rejected += 1
                    continue
                length = fsum(dist(a,station) for a in legs)
                pred = (length/1500,length/speed,fsum(travel[:2]),fsum(travel[2:]))
                loss = tuple(1000*abs(value-tt) for value in pred)
                errors.append(loss)
                alt_errors.append((loss[0],1000*abs(length/alt-tt),loss[2],loss[3]))
                counter = loss[3]-loss[2]
                if worst is None or counter>worst[0]:
                    worst = (counter,number,loss)
            if len(errors)<10:
                raise ValueError("Insufficient pings")
            visits[site,cruise] = average(errors)
            totals.extend(errors)
            filtered[site,cruise] = average(alt_errors)
            print("visit",site,cruise,n,len(rows),len(errors),fmt(visits[site,cruise]))
            if worst[0]>0:
                print("counterexample row",worst[1],fmt(worst[2]))
            previous = present
    assert len(visits)==15
    print("eligible bins excluded retained",n_eligible,n_bins,n_rejected,len(totals))
    print("error above 1 ms",*[sum(q>1 for q in col) for col in zip(*totals)])
    print("control MAE loss minus local above 1 ms",
          *[sum(row[j]-row[3]>1 for row in totals) for j in range(3)])
    print("local MAE loss minus control above 1 ms",
          *[sum(row[3]-row[j]>1 for row in totals) for j in range(3)])
    for cruise in ORDER[1:]:
        ma = average(v for (s,c),v in visits.items() if c==cruise)
        print("cruise",cruise,fmt(ma),"gain",fmt(gains(ma)))
        print("omit cruise",cruise,fmt(gains(score(visits,omit_cruise=cruise))))
    for site in SITES:
        print("omit site",site,fmt(gains(score(visits,omit_site=site))))
    print("increasing-time sensitivity",fmt(score(filtered)),"gain",fmt(gains(score(filtered))))
    print("MAE",fmt(score(visits)),"gain",fmt(gains(score(visits))))


if __name__=="__main__":
    surveys = inputs(Path(sys.argv[1]))
    for transponder, step in ((4,5.),(3,5.),(4,2.5)):
        evaluate(surveys, transponder, step)
