"""Reconstruct the 241a/b clock difference using pressure. See pressure-time-plan.md."""
import argparse
import hashlib
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import rdata

MIDNIGHT = datetime(2019, 8, 29, tzinfo=timezone.utc).timestamp()
TAGS = {"sw19_241a": 8*3600+32*60, "sw19_241b": 9*3600+43*60}
SHIFTS = np.array([0, -1, 1, -11.27, 11.27])


def read(root):
    for line in Path(__file__).with_name("pressure-time.sha256").read_text().splitlines():
        expected, name = line.split()
        with (root/name).open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != expected:
                raise ValueError(f"Wrong source: {name}")
    table = rdata.read_rda(root/"S160W/Supplementary_data.Rdata")["mtab"]
    if table.datetime.dtype.kind != "f":
        raise ValueError("Expected numeric UTC seconds as in #164")
    raw = {f'"{tag}"': [] for tag in TAGS}
    with (root/"S429C/clall.txt").open() as f:
        if next(f).split() != ['"sss"', '"tag"', '"z"']:
            raise ValueError("Unknown click header")
        for line in f:
            _, time, token, z = line.split()
            if token in raw:
                raw[token].append((float(time), float(z)))
    series = {}
    for tag in TAGS:
        pos = np.flatnonzero(table.ind == tag)
        t = table.datetime.to_numpy()[pos]-MIDNIGHT
        z = table.depth_first.to_numpy()[pos]
        order = np.argsort(t)
        if not np.all(np.diff(t[order]) == 60):
            raise ValueError("Expected 60 s grid")
        keep = order[np.isfinite(z[order])]
        a = np.array(raw[f'"{tag}"'])
        b = a[np.isfinite(a).all(axis=1)]
        b = b[np.argsort(b[:, 0])]
        x, first, count = np.unique(b[:, 0], return_index=True, return_counts=True)
        y = b[first, 1]
        for i in np.flatnonzero(count > 1):
            y[i] = np.median(b[first[i]:first[i]+count[i], 1])
        print(tag, "minutes, missing, clicks, missing, redundant stamps",
              len(t), len(t)-len(keep), len(a), len(a)-len(b), len(b)-len(x))
        series[tag] = (t[keep], z[keep], pos[keep]+1, x, y)
    return series


def depth(series, q, gap):
    x, y = series[-2:]
    k = x.searchsorted(q)
    left, right = x[np.maximum(0, k-1)], x[np.minimum(k, len(x)-1)]
    ok = (q >= left) & (q <= right) & ((q == right) | (right-left <= gap))
    return np.where(ok, np.interp(q, x, y), np.nan)


def fit(series, nominal, gap, omit=None):
    t, z = series[:2]
    use = t < 15*3600
    if omit is not None:
        use &= t//3600 != omit

    def search(grid):
        best = None
        for chunk in np.array_split(grid, 1+len(grid)//512):
            est = depth(series, t[use]-chunk[:, None]/100, gap)
            counts = np.isfinite(est).sum(1)
            valid = counts >= 60
            if not valid.any():
                continue
            errors = np.nanmedian(abs(est[valid]-z[use]), axis=1)
            choice = min(zip(errors.round(9), -counts[valid], chunk[valid]))
            best = choice if best is None else min(best, choice)
        if best is None:
            raise ValueError("Inconclusive training support")
        return best

    lo, hi = (nominal-5400)*100, (nominal+5400)*100
    _, _, coarse = search(np.arange(lo, hi+1, 100))
    error, neg, fine = search(np.arange(max(lo, coarse-100), min(hi, coarse+100)+1))
    return fine/100, -neg, error, fine in (lo, hi)


def median(x):
    return np.median(x, axis=0).round(7) if len(x) else np.nan


def margin(e):
    v = np.median(abs(e), axis=0)
    return min(v[1:])-v[0]


def test(tag, s, origins, gap, details):
    other, = TAGS.keys()-{tag}
    t, z, row = s[tag][:3]
    test = t >= 19.5*3600
    t, z, row = t[test], z[test], row[test]
    err = depth(s[tag], t[:, None]-(origins[tag]+SHIFTS), gap)-z[:, None]
    swap = depth(s[other], t-origins[other], gap)-z
    keep = np.isfinite(err).all(axis=1)
    print(tag, "test n, supported by shift, common", len(t),
          np.isfinite(err).sum(0), keep.sum())
    e, r, hour, swapped = err[keep], row[keep], t[keep]//3600, swap[keep]
    joint = np.isfinite(swapped)
    print("abs", median(abs(e)), "signed", median(e))
    print("swap n, own, other", joint.sum(), median(abs(e[joint, 0])), median(abs(swapped[joint])))
    if details:
        for i, values, v in zip(r, e, swapped):
            print("row, signed errors and swap", i, *values.round(6), round(v, 6))
    if len(e) < 60 or len(set(hour)) < 4 or joint.sum() < 20:
        return None
    k = abs(e[:, 0]).argmax()
    print("worst row and signed error", r[k], e[k, 0])
    omitted = []
    for h in sorted(set(hour)):
        m = hour == h
        omitted.append(margin(e[~m]))
        print("hour n, abs, signed, omission margin", int(h), m.sum(),
              median(abs(e[m])), median(e[m, 0]), omitted[-1])
    for m in (hour < 24, hour >= 24):
        print("half n, abs, signed", m.sum(), median(abs(e[m])), median(e[m]))
    print("margin and omission limits", margin(e), min(omitted), max(omitted))
    return (np.median(abs(e[:, 0])) < 1 and min([margin(e), *omitted]) > 0
            and np.median(abs(e[joint, 0])) < np.median(abs(swapped[joint])))


def run(s, gap, details):
    print("max bracket", gap, "order", SHIFTS)
    result = {k: fit(s[k], v, gap) for k, v in TAGS.items()}
    origins = {k: v[0] for k, v in result.items()}
    for k, (origin, n, err, edge) in result.items():
        print(k, "training support, error, edge", n, err, bool(edge))
    a, b = TAGS
    delta = origins[b]-origins[a]
    print("B minus A, difference from 4230.11", round(delta, 2), round(delta-4230.11, 2))
    gates = [test(k, s, origins, gap, details) for k in TAGS]
    if None in gates or any(v[-1] for v in result.values()):
        print("inconclusive")
    else:
        print("passes" if all(gates) and abs(delta-4230.11) <= .5 else "fails")
    if gap == 3:
        for k in TAGS:
            for h in sorted(set(s[k][0]//3600)):
                if h >= 15:
                    continue
                try:
                    t, n, err, edge = fit(s[k], TAGS[k], gap, h)
                    d = delta+(t-origins[k])*(1 if k == b else -1)
                    print("omit", k, int(h), n, err, bool(edge), round(d, 2))
                except ValueError:
                    print("omit", k, int(h), "insufficient training")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    series = read(args.root)
    for bracket in (3., 1.5, 5.):
        run(series, bracket, args.details)
