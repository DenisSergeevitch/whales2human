"""Match published BLE clicks and test simultaneous direction and delay intervals."""
import csv
import hashlib
import math
import sys
from bisect import bisect_left
from collections import defaultdict
from datetime import datetime, timedelta
from itertools import product
from pathlib import Path
from statistics import median

import numpy as np
import pyarrow.parquet as pq
from scipy.optimize import linprog

PINS = {
    "BLE2018-384.parquet": "25e5e0070b5186a761e2e917a7b77800d824b531a34e4dfaf346671e39d05fd4",
    "BLE2019-705.parquet": "52991c7b17f5306b5c2b410b2bf3e795e2d6cd0e6f0ef7e3a60a7ad6afec94e8",
    "windows.csv": "4a0d351c60d878d5cbab48e49138775f3eb6fe21816f0b52f0b7792c1fb20d49",
}
SECOND = 1_000_000
SUSPECT = ("20191105T184618Z", "20191105T183956Z")
WITNESS = ("2019-11-01T20:45:27Z", "2019-11-02T15:07:27Z", "2019-11-05T19:06:27Z")
PIVOT = "20191105"
# Label, maximum absolute Z or None for the relaxed model, timing plus free vertical allowance.
MODELS = [("relaxed", None, 43.), ("zero", 0., 15.), ("signed", 14., 15.)]


def file(folder, name):
    path = folder / name
    if name == "windows.csv" and not path.exists():
        path = Path("experiments/two-track-minutes/audit") / name
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != PINS[name]:
            raise ValueError(f"unexpected version of {name}")
    return path


def clicks(path, keys):
    names = sorted({name for name, _ in keys})
    table = pq.read_table(path, columns=["recording", "whale", "second", "bearing", "height"],
                          filters=[("recording", "in", names), ("echo", "=", False)])
    result = defaultdict(dict)
    for name, track, sec, az, el in zip(*(col.to_pylist() for col in table.columns)):
        key = name, track
        if key in keys and math.isfinite(az):
            assert math.isfinite(el)
            result[key].setdefault(round(sec * SECOND), (az, el))
    return result


def match(a, b):
    # Earliest winning half-open peak, then first available compatible marks.
    xs, ys = sorted(a), sorted(b)
    gaps = sorted(x-y for x in xs for y in ys if abs(x-y) < 2*SECOND)
    counts = {g: bisect_left(gaps, g+30000) - bisect_left(gaps, g) for g in gaps}
    peak = max(counts, key=counts.get)
    runner = max((n for g, n in counts.items() if abs(g-peak) > 100000), default=0)
    assert counts[peak] >= max(12, 2*runner)
    pairs, j = [], 0
    for x in xs:
        while j < len(ys) and x-ys[j] >= peak+30000:
            j += 1
        if j < len(ys) and x-ys[j] >= peak:
            pairs.append((x, ys[j]))
            j += 1
    assert len(pairs) >= 12
    return pairs


def link(a, b, start_a, start_b):
    def window(track, start):
        return {t-start: val for t, val in track.items() if start <= t < start+60*SECOND}

    aa, bb = window(a, start_a), window(b, start_b)
    groups = [[] for _ in range(6)]
    for x, y in match(aa, bb):
        az, el = map(math.radians, bb[y])
        assert math.isfinite(el)
        groups[x // (10*SECOND)].append((math.cos(el)*math.cos(az), math.cos(el)*math.sin(az),
                                       math.sin(el), x-y))
    out = {}
    for i, hits in enumerate(groups):
        if len(hits) >= 2:
            u = np.array(hits)
            out[i] = np.r_[u[:, :3].mean(axis=0), median(u[:, 3]) / SECOND]
    return out


def reconstruct(folder):
    with file(folder, "windows.csv").open(encoding="utf-8", newline="") as f:
        rows = [r for r in csv.DictReader(f) if r["d_ms"]]
    assert len(rows) == 141
    ids = [tuple(map(int, r["group"].strip("()").split(","))) for r in rows]
    a = clicks(file(folder, "BLE2018-384.parquet"), {(r["A"], t) for r, q in zip(rows, ids) for t in q[::2]})
    b = clicks(file(folder, "BLE2019-705.parquet"), {(r["B"], t) for r, q in zip(rows, ids) for t in q[1::2]})
    bins, summaries = [], []
    for r, (i, j, k, l) in zip(rows, ids):
        ta, tb = [datetime.strptime(r[device], "%Y%m%dT%H%M%SZ") for device in "AB"]
        start = ta + timedelta(seconds=60*int(r["minute"])-51)
        assert start.strftime("%Y-%m-%dT%H:%M:%SZ") == r["start_utc"]
        assert start.strftime("%Y%m%d") == r["day"]
        offsets = [60*int(r["minute"])*SECOND, int((start-tb).total_seconds())*SECOND]
        u = link(a[r["A"], i], b[r["B"], j], *offsets)
        v = link(a[r["A"], k], b[r["B"], l], *offsets)
        values = np.array([u[s]-v[s] for s in sorted(u.keys() & v.keys())])
        assert len(values) >= 3
        med = np.median(values, axis=0)
        expected = [float(r[key]) for key in ("local_x", "local_y", "d_ms")]
        assert np.max(abs(med[[0, 1, 3]] * [1, 1, 1000] - expected)) < 1e-8
        bins.append(values)
        summaries.append(med)
    return rows, bins, np.array(summaries)


def fit(values, height, tolerance):
    # Rows carry x,y,z,d(seconds). With relaxed or zero height the third
    # column gets zero coefficient. The two allowances still differ.
    x, y = values[:, :3], 1500*values[:, 3]
    if np.linalg.matrix_rank(x[:, :2]) < 2:
        return None
    h = height or 0.
    g = np.vstack((x, -x))
    model = linprog([0., 0., 0., 1.], np.c_[g, -np.ones(len(g))], np.r_[y, -y],
                    bounds=[(None, None), (None, None), (-h, h), (0, None)], method="highs-ds")
    if not model.success or abs(model.x[2]) > h + 1e-7:
        return None
    if abs(np.max(abs(x @ model.x[:3] - y)) - model.fun) > 1e-6:
        return None
    return model.fun - tolerance


def eliminate(triple, height, tolerance):
    # For rank two, annihilate both horizontal columns. Minimize the
    # remaining scalar over Z. The L1 norm converts that bound to metres
    # per row, attained by equal errors with the signs of the weights.
    w = np.cross(triple[:, 0], triple[:, 1])
    w /= np.abs(w).sum()
    gap = abs(w @ (1500*triple[:, 3])) - (height or 0)*abs(w @ triple[:, 2])
    return max(0., gap) - tolerance


def test():
    rays = np.array([[1., 0., 0.], [0., 1., 0.], [.6, 0., .8], [0., .6, -.8]])
    first = np.array([14., 5., -17.])
    second = np.array([104., -115., -9.])
    delay = (10 - rays @ first / 1500) - (10 - rays @ second / 1500)
    values = np.c_[rays, delay]
    assert np.allclose(np.linalg.lstsq(rays, 1500*delay, rcond=None)[0], [90, -120, 8])
    assert abs(fit(values, 14., 15.) + 15.) < 1e-7
    assert fit(values, 0., 15.) > -15. + 1e-6


def audit(rows, bins, medians):
    starts = [r["start_utc"] for r in rows]
    chosen = [starts.index(s) for s in WITNESS]
    print("Witness minutes, eligible intervals", *(len(bins[j]) for j in chosen))
    print("Witness medians, relaxed excess_m", f"{fit(medians[chosen], None, 43.):.6f}")
    print("model combinations compatible incompatible abstain min_extra_m max_extra_m")
    for label, h, tol in MODELS:
        results = []
        n = 0
        for group in product(*(bins[i] for i in chosen)):
            v = np.array(group)
            n += 1
            t = fit(v, h, tol)
            if t is not None:
                assert abs(t - eliminate(v, h, tol)) < 1e-6
                results.append(t)
        ok = sum(t < -1e-5 for t in results)
        fail = sum(t > 1e-5 for t in results)
        print(label, n, ok, fail, n-ok-fail,
              f"{min(results):.6f} {max(results):.6f}" if results else "NA NA")

    days = np.array([r["day"] for r in rows])
    rest = np.array([(r["A"], r["B"]) != SUSPECT for r in rows])
    cases = {"all": np.ones(len(days), bool), "without-pair": rest,
             "early": rest & (days < PIVOT), "Nov05": rest & (days == PIVOT),
             "late": rest & (days > PIVOT)}
    cases.update({"-" + d: rest & (days != d) for d in sorted(set(days))})
    print("Panels after first row omit the known file pair. Negative means slack.")
    print("panel dates pairs minutes intervals | excess_m median_relaxed bin_relaxed bin_zero bin_signed")
    for label, mask in cases.items():
        idx = np.flatnonzero(mask)
        values = np.vstack([bins[i] for i in idx])
        pairs = {(rows[i]["A"], rows[i]["B"]) for i in idx}
        scores = [fit(medians[idx], None, 43.)] + [fit(values, h, tol) for _, h, tol in MODELS]
        print(label, len(set(days[idx])), len(pairs), len(idx), len(values),
              *(f"{t:.6f}" if t is not None else "NA" for t in scores))
        if label == "without-pair":
            assert abs(scores[0] - 121.589808) < 1e-6


if __name__ == "__main__":
    test()
    audit(*reconstruct(Path(sys.argv[1])))
