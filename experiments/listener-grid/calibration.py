"""Use the two published array matrices to reconstruct the original search."""
from collections import defaultdict
import csv
import hashlib
from itertools import product
import json
import os
from pathlib import Path
import sys
import tempfile

import duckdb
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from check import distance, regroup
from grid import MISSING, sweep
from run import report, scan
from source import AXES, CSV, calendar, table, vectors, verify
from witness import UNIT, compare, detail, detector, from_audio, selected


def array(year, lander):
    path = HERE.parent / "whale-minutes"
    with (path / "recorders.csv").open() as f:
        row, = [r for r in csv.DictReader(f) if r["recorder"] == str(year)]
    with (path / "moved.csv").open() as f:
        assert not any(r["recorder"] == str(year) for r in csv.DictReader(f))
    assert row["corner"] == "3" and row.get("swapped") != "yes"
    arms = np.array([float(row[k])/100 for k in ("x_cm", "y_cm", "up_cm")])
    r = (lander.VERT[[1, 3, 0]] - lander.VERT[2]) / arms[:, None]
    old = json.loads((CSV / "array.json").read_text())[str(year)]
    return np.linalg.solve(r.T, np.array(old["T"]).T), np.array(old["up"]), r


def agreement(f, t, az, rows):
    # Number nearby, same signed change when nearby, exact centre,
    # and exact centre with all activity bits reproduced.
    result = np.zeros(4, int)
    bits = np.full(f.printed.shape[:2], -1)  # -1 missing, 0 different, 1 identical
    for i, members in regroup(t, az, 0, UNIT):
        for j in np.flatnonzero(distance(f.original, i, 1) <= 6):
            hist = np.bincount((t[members]/5).astype(int), minlength=f.starts.max()+12)
            for k, split in enumerate(f.starts):
                sl = slice(split-12, split+12)
                active = hist[sl] >= 2
                change = int(active[12:].sum()) - int(active[:12].sum())
                same = i == f.original[j]
                assert bits[j, k] == -1
                bits[j, k] = np.array_equal(active, rows[j][sl])
                result += [1, change == f.printed[j, k, 1] - f.printed[j, k, 0],
                           same, same and bits[j, k]]
    return result, bits.ravel()


def compare_bits(pairs):
    week, a, b = np.array(pairs).T
    print("nearby activity bits without requiring the same centre")
    for label, keep in [("all", week > 0), ("both found", (a >= 0) & (b >= 0))]:
        old, new = (a[keep] == 1).astype(int), (b[keep] == 1).astype(int)
        diff = new - old
        gain = np.array([diff[week[keep] == w].sum() for w in np.unique(week[keep])])
        print(label, "cases and equal old/new", len(diff), old.sum(), new.sum())
        for name, x in [("cases", diff), ("weeks", gain)]:
            print(name, "gain loss tie", (x > 0).sum(), (x < 0).sum(), (x == 0).sum())


def convert(files, folder, lander, counts, pairs):
    year = files[0].year
    matrix, up, _ = array(year, lander)
    a, b = AXES[year]
    old = defaultdict(list)
    for r in table(year, "listeners"):
        if r["who"] == "listener":
            old[r["recording"].split(".")[1]].append(
                np.array([int(k, 36) >= 2 for k in r["clicks_in_5s"]]))
    for f, t, v, fits in vectors(files, folder):
        w = v @ matrix
        norm = np.linalg.norm(w, axis=1)
        assert np.all(norm > 0)
        angles = [np.degrees(np.arctan2(v @ b, v @ a)),
                  lander.azel(w / norm[:, None], up)[0]]
        gates = [fits, abs(norm - 1) < .12]
        for i, j in product(range(2), repeat=2):
            az = angles[i]
            ok = gates[j] & (distance(az[:, None], f.callers, 1) > 15).all(1)
            row, bits = agreement(f, t[ok], az[ok], old[f.stamp])
            counts[i, j] += row
            if (i, j) == (0, 0):
                initial = bits
            if (i, j) == (1, 1):
                pairs.extend((f.week, a, b) for a, b in zip(initial, bits))
                yield f, t[ok], az[ok]


def precision(folder, f, d, lander):
    """Do the two versions actually start with the same usable peaks?"""
    q = duckdb.execute("""
        SELECT second, loud, alike, x, y, up, loud > 11.8 AS strong, alike > .4 AS clear
        FROM read_parquet(?) WHERE recording = ? ORDER BY second
    """, [str(folder / f"{f.year}.parquet"), f.stamp]).fetchnumpy()
    matrix, up, r = array(f.year, lander)
    v = np.column_stack([q[k] for k in ("x", "y", "up")])
    component = d[:, 2:5].astype(float) @ r.T
    if len(d) != len(v):
        print("different row counts", len(d), len(v))
        return
    bad = [int((q["second"] != d[:, 0]).sum()),
           int((q["loud"] != d[:, 1].round(1)).sum()),
           int((q["alike"] != d[:, 7].round(2)).sum()),
           int(np.any(v != component.round(3).astype("f4"), axis=1).sum())]
    print("mismatched seconds / loud / alike / vector", *bad)
    if any(bad) or f.stamp != "20221017T062110Z":
        return
    native = json.loads((CSV / "array.json").read_text())[str(f.year)]["T"]
    print("original precision loud / alike / vector, kept, widths (-, zero, +, missing)")
    for i, j, k in product(range(2), repeat=3):
        w = d[:, 2:5].astype(float) @ np.array(native).T if k else v.astype(float) @ matrix
        norm = np.linalg.norm(w, axis=1)
        ok = (d[:, 1] > 11.8 if i else q["strong"]) & (d[:, 7] > .4 if j else q["clear"])
        ok &= abs(norm-1) < .12
        az = lander.azel(w / norm[:, None], up)[0]
        ok &= (distance(az[:, None], f.callers, 1) > 15).all(1)
        if (i, j, k) == (0, 1, 0):
            dropped = ok & ~q["clear"]
            print("within this screen, original alike > .4 but released .40",
                  int((dropped & (q["alike"] == np.float32(.4))).sum()))
        out = sweep(f, d[ok, 0].astype(float), az[ok], UNIT)
        assert out.nearby.shape[1:] == (1, 1)
        delta = out.nearby[1::2, 0, 0]
        width = np.diff(np.r_[out.key[::2]//2, UNIT])
        print(i, j, k, int(ok.sum()), *(width[mask].sum() for mask in
              (delta < 0, delta == 0, (delta > 0) & (delta != MISSING), delta == MISSING)))


def examples(data, old, audio, slow, folder):
    first = 0
    for f, t, az in data:
        out = sweep(f, t, az, UNIT)
        valid = (out.nearby != MISSING).all(0)
        signs = out.nearby[1::2]
        both = valid & (signs.min(0) < 0) & (signs.max(0) > 0)
        if f.stamp not in old:
            if not both.any() or first >= 3:
                continue
            first += 1
        cases = sorted(set(old.get(f.stamp, [])) | set(map(tuple, np.argwhere(both))))
        print("earlier" if f.stamp in old else "additional", f.stamp, len(cases), flush=True)
        if audio is None:
            continue
        u, angle, literal, d = from_audio(f, audio, slow)
        precision(folder, f, d, slow.lander)
        for j, k in cases:
            print("listener/start", j+1, k+1, "previous case", (j, k) in old.get(f.stamp, []))
            print("transformed")
            x = detail(f, t, az, j, k)
            print("sound")
            y = detail(f, u, angle, j, k, literal)
            compare(x, y)


def main(folder, audio):
    verify(folder)
    for entry in (HERE / "calibration.sha256").read_text().splitlines():
        sha, name = entry.split()
        data = (HERE.parent / name).read_bytes().replace(b"\r\n", b"\n")
        assert hashlib.sha256(data).hexdigest() == sha
    slow = detector()
    counts = np.zeros((2, 2, 4), int)
    panels, by_year, pairs = [], [], []
    for year in AXES:
        files = calendar(year)
        data = list(convert(files, folder, slow.lander, counts, pairs))
        by_year.append(data)
        panels.append(scan(files, folder, UNIT, False, True, reader=lambda *_: data))
    print("change angles / length, nearby, same signed change, exact centre, also all bits")
    for i, j in product(range(2), repeat=2):
        print(i, j, *counts[i, j])
    compare_bits(pairs)
    report("transformed", panels, UNIT)
    old = {f.stamp: list(map(tuple, cases)) for f, _, _, cases in selected(folder)}
    for data in by_year:
        examples(data, old, audio, slow, folder)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Keep assertions enabled.")
    with tempfile.TemporaryDirectory() as cache:
        os.environ["NUMBA_CACHE_DIR"] = cache
        main(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv) > 2 else None)
