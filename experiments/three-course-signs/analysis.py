"""Compatibility of one direction with three signs of sideways speed."""
import csv
import gzip
import hashlib
import math
import re
from collections import Counter, defaultdict
from itertools import combinations, product
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent / "adeon/from-sound/tables"
OTHER = {"20200315", "20200317", "20200407", "20200503", "20200520"}
VERSIONS = ("base", "h900", "guide")
TOL = 1e-9


def check_files():
    hashes = re.findall(r"`([0-9a-f]{64})`", (HERE/"plan.md").read_text())
    found = [hashlib.sha256((ROOT/v/f).read_bytes()).hexdigest() for v in VERSIONS
             for f in ("pairs.csv", "whales.csv", "windows.csv.gz")]
    if found != hashes:
        raise ValueError("inputs changed")


def margin(angles, signs):
    theta = sorted((math.degrees(b) + (0 if s else 180)) % 360 for b, s in zip(angles, signs))
    gaps = [y-x for x,y in zip(theta, theta[1:] + [theta[0]+360])]
    return (max(gaps)-180)/2


def direct(angles, signs):
    """An independent check by cells of constant signs of projections."""
    cuts = sorted((a + d) % math.tau for a in angles for d in (math.pi/2, -math.pi/2))
    best = -math.inf
    for left, right in zip(cuts, cuts[1:] + [cuts[0]+math.tau]):
        mid = (left+right)/2
        if all((1 if s else -1)*math.cos(a-mid) > 0 for a, s in zip(angles, signs)):
            best = max(best, math.degrees(right-left)/2)
    return best


def assess(row):
    tick, ids, values = row
    speeds, angles = zip(*values)
    signs = tuple(s > 0 for s in speeds)
    all_cases, matched = [], []
    for test in product((False, True), repeat=3):
        m = margin(angles, test)
        direct_score = direct(angles, test)
        if (m > TOL) != (direct_score > TOL) or (m > TOL and abs(m-direct_score) > TOL):
            raise ValueError((angles, test, m, direct_score))
        # Additional check after the first score. A null vector of the
        # three signed projection rows is their three cyclic determinants.
        # A positive projection in every row requires both signs in it.
        v = [((1 if s else -1)*math.cos(a), (1 if s else -1)*math.sin(a))
             for a,s in zip(angles, test)]
        c = [x*z-y*w for (x,y),(w,z) in zip(v, v[1:]+v[:1])]
        if min(map(abs,c)) > 1e-9 and (min(c)<0<max(c)) != (m > TOL):
            raise ValueError("inconsistent signed projections")
        if abs(m-margin([.3-a for a in angles], test)) > TOL:
            raise ValueError("mirror")
        all_cases.append(m)
        if sum(test) == sum(signs):
            matched.append(m)
    actual = margin(angles, signs)
    def fraction(z, cutoff):
        return mean(t > cutoff+TOL for t in z)
    scores = tuple(fraction(z,c) for c in (0,5) for z in ([actual],all_cases,matched))
    return actual, len(set(signs)) > 1, scores


def load(version):
    root = ROOT/version
    nights, pairs, by_time = {}, set(), defaultdict(dict)
    with (root/"whales.csv").open(newline="") as f:
        for r in csv.DictReader(f):
            k = r["recording"]
            if nights.setdefault(k, r["night"]) != r["night"]:
                raise ValueError(k)
    with (root/"pairs.csv").open(newline="") as f:
        for r in csv.DictReader(f):
            a,b = sorted((int(r["whale_a"]), int(r["whale_b"])))
            pairs.add((r["recording"],a,b))
    omit = {k for k,v in nights.items() if k[:8] in OTHER or v in OTHER}
    with gzip.open(root/"windows.csv.gz","rt",newline="") as f:
        for r in csv.DictReader(f):
            rec, whale = r["recording"], int(r["whale"])
            if rec not in omit:
                group = by_time[rec, int(r["window"])]
                if whale in group:
                    raise ValueError((rec,whale))
                group[whale] = tuple(float(r[key] or "nan") for key in ("speed","bearing","depth"))
    counts, files = Counter(), defaultdict(set)
    candidates = defaultdict(list)
    for (rec,t), data in sorted(by_time.items()):
        def count(label):
            counts[label] += 1
            files[label].add(rec)
        for ids in combinations(sorted(data),3):
            count("simultaneous")
            if not all((rec,i,j) in pairs for i,j in combinations(ids,2)):
                continue
            count("three links")
            if not all(math.isfinite(data[i][0]) and data[i][0] and math.isfinite(data[i][1]) for i in ids):
                continue
            count("speeds and bearings")
            if not all(0 < data[i][2] <= 800 for i in ids):
                continue
            count("depth")
            candidates[rec].append((t, ids, [data[i][:2] for i in ids]))
    print(version, "files with tracks", len(nights), "excluded", len(omit))
    for label in counts:
        print("  ", label, counts[label], "triple-windows in", len(files[label]), "files")
    return nights, candidates


def strength(row):
    return min(abs(x) for x,_ in row[2])


def report(nights, candidates, mode):
    recs, mixed, rows = [], 0, defaultdict(list)
    for rec, choices in sorted(candidates.items()):
        row = min(choices, key=lambda z: (0 if mode == "first" else -strength(z), z[0], z[1]))
        if mode == "floor" and strength(row) < .5:
            continue
        m, both, values = assess(row)
        recs.append((m, rec, row))
        mixed += both
        rows[nights[rec]].append(values)
    print("  selection", mode, "files", len(recs), "mixed signs", mixed, "nights", len(rows))
    if not rows:
        return
    print("  compatible", sum(m > TOL for m,_,_ in recs), "above 5 deg",
          sum(m > 5+TOL for m,_,_ in recs))
    for label,(m,rec,(t,ids,data)) in (("least",min(recs)),("greatest",max(recs))):
        print("  ", label, f"{m:+.6f}", rec, t, *ids, data)
    groups = {k:tuple(map(mean, zip(*v))) for k,v in sorted(rows.items())}
    def summary(values):
        return " ".join(f"{x:.6f}" for x in values)
    print("  compatible: observed independent fixed-plus, then the same above five degrees")
    print("  all", summary(map(mean,zip(*groups.values()))))
    if len(groups) > 1:
        for k in groups:
            rest = list(map(mean,zip(*(v for d,v in groups.items() if d != k))))
            print("  ", k, len(rows[k]), summary(groups[k]), "omitted", summary(rest))


if __name__ == "__main__":
    check_files()
    if margin([0,2*math.pi/3,4*math.pi/3], [True]*3) >= 0:
        raise ValueError("three equally spaced rays")
    if abs(margin([0,0,0], [True]*3)-90)>TOL or margin([0,0,0], [True,False,True]) > TOL:
        raise ValueError("parallel lines")
    for version in VERSIONS:
        nights, candidates = load(version)
        report(nights, candidates, "strongest")
        if version == "base":
            report(nights, candidates, "floor")
            report(nights, candidates, "first")
