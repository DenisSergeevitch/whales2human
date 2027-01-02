"""Planted onset and ordering errors in the preselected shallow S06 backgrounds."""
import csv
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import product
from math import ceil, inf
from pathlib import Path
import runpy
import sys

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view as windows
from scipy.io import loadmat

PARENT = "55bb1ac9d652581c4ad7bc9be1b94dbdd23b72dc9292f0f0a01078cb2c4060bf"
STAYS = "3a80c4d90513ccc16642bdf53dbbd928e5ab0654a81cfce4dc4714d8a4655c82"
EXCLUDED = {"sw16_115a", "sw16_115b", "sw16_133b", "sw16_134a"}
TICK = np.arange(-220, 101)
ZERO = 220
SCANS = ("past", "retrospective", "pressure", "change")
SOUNDS = (-100, -50, -20, -10, 10, 20, 50, 100)
PRIMARY = (.6, -12, False)
ARMS = [(0, 0, False)] + list(product((.3, .6, 1.2), (0, -12), (False, True)))
# A missing reference or calibration is None. An unsuccessful scan is inf.


def causal(y, axis, anchor):
    first = max(anchor-7200, 0)
    depths = y[first:anchor]
    steps = np.diff(depths)
    usable = (depths[:-1] > 20) & (depths[1:] > 20)
    vectors = []
    for sign in (-1, 1):
        seconds = first+1+np.flatnonzero(usable & (sign*steps >= .8))
        values = axis[seconds[:,None]*10+np.arange(10)].mean(axis=1)
        values = values[np.isfinite(values).all(axis=1)]
        if len(values) < 10:
            return None
        vectors.append(values.mean(axis=0))
    diff = vectors[0]-vectors[1]
    length = np.linalg.norm(diff)
    return diff/length if length >= .2 else None


def angles(a, forward):
    return np.rad2deg(np.arcsin(np.clip(a@forward, -1, 1)))


def traces(folder, parent):
    source = parent.read_bytes().replace(b"\r\n", b"\n")
    if sha256(source).hexdigest() != PARENT:
        raise ValueError("Unexpected visit module")
    lib = runpy.run_path(str(parent))
    files, wear, faults = lib["metadata"](Path("."))
    tbl = lib["pinned_text"](Path("experiments/nose-axis/stays.csv"), STAYS)
    stays = list(csv.DictReader(tbl.splitlines()))
    for tag, (name, digest) in sorted(files.items()):
        if tag in EXCLUDED:
            continue
        path = folder/name
        lib["check"](path, digest)
        y, _ = lib["seconds"](path, tag, wear, faults)
        m = loadmat(path, variable_names=["p","fs","A","pitch"], squeeze_me=True)
        assert m["fs"] == 10
        a = m["A"].astype(float)
        with np.errstate(invalid="ignore", divide="ignore"):
            a /= np.linalg.norm(a, axis=1, keepdims=True)
        p = m["p"].astype(float)
        published = np.rad2deg(m["pitch"].astype(float))
        date = lib["date"](tag)
        for visit in lib["visits"](tag, y):
            if not len(visit.times):
                continue
            zero = int(visit.times[0])-15
            k = zero*10+TICK
            # The qualifying minute covers the complete simulation segment.
            assert np.isfinite(y[k//10]).all() and np.isfinite(p[k]).all()
            vector = causal(y[:zero-5], a[:(zero-5)*10], zero-5)
            past = None
            if vector is not None:
                theta = angles(a[k], vector)
                baseline = np.median(theta[(TICK >= -100) & (TICK < -50)])
                if np.isfinite(baseline):
                    past = theta-baseline
            retro, seams = published[k].copy(), np.zeros(len(k), int)
            for j, row in enumerate(stays, 1):
                if row["tag"] != tag or not (int(row["drifts"]) or float(row["off"]) >= 20):
                    continue
                region = (k >= float(row["from_s"])*10) & (k < float(row["to_s"])*10)
                turn = np.array([[float(row[key+"_"+u]) for u in "xyz"]
                                 for key in ("forward","right","up")])
                rotated = a[k[region]]@turn.T
                unit = rotated[:,0]/np.linalg.norm(rotated, axis=1)
                retro[region] = np.rad2deg(np.arcsin(np.clip(unit,-1,1)))
                seams[region] = j
            yield date, tag, (p[k], past, retro, seams)


def plant(trace, v, pitch, missing):
    p, past, retro, seams = trace
    dep = p + v*np.maximum(TICK/10, 0)
    turn = pitch*np.clip(TICK/10, 0, 1)
    if missing:
        dep[ZERO:ZERO+20] = np.nan
        turn[ZERO:ZERO+20] = np.nan
    return dep, None if past is None else past+turn, retro+turn, seams


def scan(p, past, retro, seams):
    d = np.r_[np.full(4, np.nan), np.median(windows(p, 5), axis=1)]
    candidates = np.arange(ZERO-150, ZERO-49)
    ref = candidates[windows(d <= 5, 50).all(axis=1)[candidates-49]]
    if not len(ref):
        return (None,)*4
    i = np.arange(ZERO-49, len(d))
    def ok(width):
        return (i-ref[-1] >= width) & np.isfinite(windows(d, width+1)[i-width]).all(axis=1)
    def flag(mask):
        return int(i[mask][0]-ZERO) if mask.any() else inf
    steady = ok(30) & (d[i]-d[i-30] >= 1.5)
    for delta in (0,10,20):
        steady &= d[i-delta]-d[i-delta-10] >= .2
    speed = d[i]-d[i-10]
    faster = ok(40) & (speed >= .4) & (speed-(d[i-10]-d[i-40])/3 >= .4)
    def gated(angle, retrospective):
        if angle is None:
            return None
        test = np.median(windows(angle, 20)[i-19], axis=1) <= -5
        if retrospective:
            test &= np.ptp(windows(seams, 20)[i-19], axis=1) == 0
        return flag(steady & test)
    return gated(past, False), gated(retro, True), flag(steady), flag(faster)


def controls():
    flat = np.zeros_like(TICK, float)
    trace = flat+1, flat, flat, flat
    assert scan(*trace) == (inf,)*4
    assert scan(*plant(trace, *PRIMARY))[:3] == (27,)*3
    assert scan(*plant(trace, .6,-12,True))[:3] == (54,)*3
    assert scan(flat+6,flat,flat,flat) == (None,)*4
    assert scan(flat+1,None,flat,flat)[0] is None


def gradual_controls():
    """Post hoc speed ramps on noiseless flat traces, pressure gate only."""
    t = np.maximum(TICK/10, 0)
    zero = np.zeros_like(t)
    print("ramp_s pressure_flag_s")
    for ramp in (0, 2, 5, 8, 10):
        depth = .6*t if not ramp else .6*np.where(
            t < ramp, t*t/(2*ramp), t-ramp/2)
        when = scan(1+depth, zero, zero, zero)[2]
        print(ramp, when/10 if when != inf else "no flag by +10 s")


def q95(x):
    return sorted(x)[ceil(.95*len(x))-1] if x else inf


def bounds(flags):
    observed = [x for x in flags if x is not None and x != inf]
    absolute = [abs(x) for x in observed]
    med = float(np.median(observed))/10 if observed else None
    radius = 1+q95(absolute+[inf]*(len(flags)-len(absolute)))/10
    return (flags.count(None), flags.count(inf), len(observed), sum(x<0 for x in observed),
            med, q95(absolute)/10, radius)


def orders(flags):
    valid = [i for i in flags if i is not None and i != inf]
    return [(sum((i-t)*t > 0 for i in valid), valid.count(t)) for t in SOUNDS]


def blocks(dates):
    prev = None
    groups = {}
    for day in sorted(set(dates)):
        if prev is None or (day-prev).days > 3:
            start = day
        groups[day] = start
        prev = day
    return [groups[d] for d in dates]


def audit(folder, parent):
    controls()
    flags, dates, tags = defaultdict(list), [], Counter()
    for date, tag, trace in traces(folder,parent):
        dates.append(date)
        tags[tag] += 1
        for arm in ARMS:
            test = plant(trace, *arm)
            values = scan(*test)
            flags[arm].append(values)
            when = values[0]
            if when is not None and when != inf:
                assert scan(*(x[:ZERO+when+1] for x in test))[0] == when
    assert len(dates) == 239
    groups = blocks(dates)
    print("visits, recording dates, blocks",len(dates),len(set(dates)),len(set(groups)))
    print("visits by tag", dict(tags))
    print("speed pitch gap method abstain miss detected early signed_median_s abs_p95_s radius_s")
    print("Order cells are reversals/ties for seconds", *(t//10 for t in SOUNDS))
    print("Missing orders equal abstain + miss. Control flags describe background only.")
    for arm in ARMS:
        for label, values in zip(SCANS,zip(*flags[arm])):
            print(*arm, label, *bounds(values))
            if arm[0]:
                print("order", *(f"{a}/{b}" for a,b in orders(values)))
    print("Primary omissions. Columns give method and the same timing statistics.")
    for method, values in zip(SCANS,zip(*flags[PRIMARY])):
        checks = []
        for skip in [None,*sorted(set(groups))]:
            kept = [x for g,x in zip(groups,values) if g != skip]
            stats = bounds(kept)
            print("omit",skip, method, *stats)
            checks.append(stats[-1] < 10)
        print("radius below 10 throughout",method,all(checks))


if __name__ == "__main__":
    if sys.argv[1:] == ["--ramp"]:
        controls()
        gradual_controls()
    else:
        audit(Path(sys.argv[1]),Path(sys.argv[2]))
