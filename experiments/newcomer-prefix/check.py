"""Independent score replay for 66ff28107. Input is a private table of fits.

python -IB experiments/newcomer-prefix/check.py FITS.csv

The upstream acquisition check (at least 60 recording starts) is separate.
This verifies the case gate, slot correspondence and conditional scores.
"""
import csv
import math
import sys
from collections import defaultdict

import numpy as np

SCALE = 0.6255097052952243
SEPT = {"20180909", "20180910", "20180911"}


def read(stream):
    cases = defaultdict(lambda: defaultdict(dict))
    runs = {}
    for row in csv.DictReader(stream):
        date = row["day"].replace("-", "")
        key = row["deployment"], date, row["stamp"], row["newcomer"]
        arm = row["arm"]
        slot = row["whale"], int(row["k"])
        if not row["run"] or runs.setdefault(key, row["run"]) != row["run"]:
            raise ValueError("inconsistent run")
        if arm not in ("B", "H", "F", "M", "R") or slot in cases[key][arm]:
            raise ValueError("invalid arm or repeated slot")
        if slot[1] not in ((-1,) if arm == "B" else (0, 1)):
            raise ValueError("unexpected window")
        cases[key][arm][slot] = row
    for arms in cases.values():
        if len(arms["B"]) != 1 or not arms["H"]:
            raise ValueError("missing or duplicate B or absent H")
        if any(arms[a].keys() != arms["H"].keys() for a in "FMR" if a in arms):
            raise ValueError("incomplete slot match")
    return cases, runs


def vectors(r):
    # Project common velocity onto the two printed axes.
    phi = math.radians(float(r["bearing"]))
    u, v = math.cos(phi), math.sin(phi)
    axis = np.array([[u, v], [-v, u]])
    speed = np.array([float(r["along"]), float(r["across"])])
    variance = np.array([float(r["error_along"])**2 + (0.05 + float(r["range"])/10000)**2,
                         float(r["error_across"])**2 + 0.05**2])
    if abs(speed[0]) > 4:
        speed[0], variance[0] = 0., 81.
    if not np.isfinite([*speed, *variance, phi]).all():
        raise ValueError("nonfinite fit")
    return axis, speed, 1/(variance + 0.40)


def hunter(rows):
    # A 4I penalty adds two rows with coefficient 2 and target zero.
    design = [2*np.eye(2)]
    values = [np.zeros(2)]
    for r in rows.values():
        axis, speed, w = vectors(r)
        design.append(np.sqrt(w)[:, None]*axis)
        values.append(np.sqrt(w)*speed)
    return np.linalg.lstsq(np.vstack(design), np.concatenate(values), rcond=None)[0]


def sufficient(arms):
    """Case terms, one vector per arm. No extrapolation for missing fits."""
    axis, y, w = vectors(next(iter(arms["B"].values())))
    m = {a: hunter(arms[a]) for a in "HFMR" if a in arms}
    out = {}
    for a, (e, n) in m.items():
        x = axis @ [e, n]
        z = axis @ [-n, e]  # rotation through +pi/2
        delta = axis @ (m[a] - m["H"])
        out[a] = np.array([
            w @ (y*x), w @ (x*x), w @ (y*y), w @ ((y-SCALE*x)**2),
            w @ (delta*delta), w.sum(), w @ (y*z), w @ (z*z), 2*(w @ (x*z))])
    return out


def ratio(a, b):
    if np.any(b <= 0):
        raise ArithmeticError("undefined ratio")
    return a/b


def estimates(total):
    xy, xx, yy, error, distance, mass = np.moveaxis(total[..., :6], -1, 0)
    return np.stack((ratio(xy, xx), 100*(1-ratio(error, yy)), np.sqrt(ratio(distance, mass))), axis=-1)


def fmt(x):
    return " ".join(f"{u:.8f}" for u in np.ravel(x))


def compare(arms, keys, runs, data):
    names = sorted({runs[k] for k in keys})
    print(arms, "cases dates runs outside-Sep", len(keys), len({k[1] for k in keys}),
          len(names), sum(k[1] not in SEPT for k in keys))
    if not names:
        return
    groups = np.stack([[sum(data[k][a] for k in keys if runs[k] == run)
                        for a in arms] for run in names])
    totals = groups.sum(axis=0)
    idx = np.random.default_rng(3175).integers(len(names), size=(10000, len(names)))
    angles = np.random.default_rng(0).uniform(0., 2*math.pi, size=idx.shape)
    c, s = np.cos(angles), np.sin(angles)
    for j, arm in enumerate(arms):
        try:
            v = estimates(totals[j])
            diff = v[1] - estimates(totals[0])[1]
            print(" ", arm, "slope saving% RMS delta-pp", fmt(v), fmt(diff))
            if len(names) > 1:
                omit = estimates(totals[j]-groups[:, j])
                d = omit[:, 1] - estimates(totals[0]-groups[:, 0])[:, 1]
                drop = np.column_stack((omit, d))
                print("   omit min/max", fmt(drop.min(axis=0)), "/", fmt(drop.max(axis=0)))
            draw = estimates(groups[:,j][idx].sum(axis=1))
            change = draw[:, 1] - estimates(groups[:,0][idx].sum(axis=1))[:, 1]
            low, high = np.percentile(np.column_stack((draw, change)), [2.5, 97.5], axis=0, method="linear")
            print("   bootstrap", fmt(low), "/", fmt(high))
            xy, xx, _, _, _, _, zy, zz, twice_xz = groups[:, j].T
            turned = ratio(c@xy + s@zy, (c*c)@xx + (s*s)@zz + (c*s)@twice_xz)
            print("   rotation", fmt((1+np.count_nonzero(turned >= v[0]))/10001))
        except ArithmeticError as exc:
            print("   abstain", exc)


def main(stream):
    cases, runs = read(stream)
    populations = {arms: [k for k, r in cases.items() if all(a in r for a in arms)]
                   for arms in ("H", "HF", "HM", "HR", "HFMR")}
    matched = populations["HF"]
    n = len(matched)
    r = len({runs[k] for k in matched})
    outside = sum(k[1] not in SEPT for k in matched)
    print("case gate F, runs, outside Sep 9-11", n, r, outside)
    if n < 40 or r < 8 or outside < 15:
        print("unsupported, no scores")
        return
    data = {k: sufficient(arms) for k, arms in cases.items()}
    for arms, keys in populations.items():
        compare(arms, keys, runs, data)


if __name__ == "__main__":
    with open(sys.argv[1], newline="", encoding="utf-8-sig") as stream:
        main(stream)
