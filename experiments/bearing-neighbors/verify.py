"""Independent track selection and plane solution. Print only aggregate checks."""
from collections import defaultdict
from itertools import combinations, product
from pathlib import Path
import runpy

import numpy as np

ch = runpy.run_path(str(Path(__file__).with_name("check.py")))
tab = ch["table"]


def alternatives(b, lag, ms, hide, expanded):
    # Rotate the plane until the first vector is on +x and second in xy.
    i, j = [k for k in range(1, 4) if k != hide]
    u = b[i] / np.linalg.norm(b[i])
    v = b[j] - u*(u @ b[j])
    v /= np.linalg.norm(v)
    w = np.cross(u, v)
    if expanded:
        bins = np.array(list(product([-.5, 0., .5], repeat=2)))
    else:
        bins = np.zeros((1, 2))
    di, dj = ((lag[[i, j]]+bins)/ms).T[:, :, None]
    r = np.exp2(np.linspace(-2, 5, 281))
    x = (b[i]@b[i] - di*(di+2*r)) / (2*(u@b[i]))
    y = (b[j]@b[j] - dj*(dj+2*r) - 2*x*(u@b[j])) / (2*(v@b[j]))
    z2 = r*r-x*x-y*y
    take = (z2 >= -1e-10) & (di+r >= 0.) & (dj+r >= 0.)
    z = np.sqrt(np.maximum(z2[take], 0.))
    xyz = np.concatenate([np.stack([x[take], y[take], sign*z], axis=1)
                          for sign in (1, -1)])
    p = xyz @ np.array([u, v, w])
    dist = np.linalg.norm(p[:, None]-b[[0, hide]], axis=2)
    residual = (dist[:, 1]-dist[:, 0])*ms-lag[hide]
    selected = p[abs(residual) <= 2.5, :2]
    counts = [1, not len(p), bool(len(selected)), np.any(abs(residual-30.) <= 2.5)]
    if len(selected):
        radius = np.hypot(*selected.T)
        angles = np.sort(np.arctan2(*selected[radius > 1e-8, ::-1].T))
        wide = (len(angles) > 1 and np.max(np.diff(np.r_[angles, angles[0]+2*np.pi]))
                <= 2*np.pi - np.pi/6)
        return counts+[radius.max() >= 2*radius.min() and radius.max() > 0., wide]
    return counts+[0, 0]


def main():
    marks = defaultdict(list)
    buoys = tab("s09-3of4-pace-buoys.tsv")
    key = lambda r: tuple(r[k] for k in ("date", "file", "ref", "wave", "seg_start"))
    for r in tab("s09-3of4-pace-clicks.tsv"):
        if not int(r["is_3of4"]):
            marks[key(r)].append(r)
    tally = defaultdict(lambda: np.zeros((2, 6), int))
    synthetic = 0
    for row in buoys:
        order = row["ref"]+"ABCD".replace(row["ref"], "")
        xyz = np.array([[float(row[q+"_"+a]) for a in "xyz"] for q in order])
        scale = max(np.linalg.norm(i-j) for i, j in combinations(xyz, 2))
        b, ms = (xyz-xyz[0])/scale, scale/1.4691
        s = float(row["t0_abs"])
        tracks = defaultdict(list)
        for ix, r in enumerate(marks[key(row)]):
            t = float(r["t_abs_s"])
            if abs(s-t) <= 1.:
                delays = np.array([float(r["tau_"+q+"_ms"] or "nan") for q in order])
                if np.isfinite(delays).all():
                    tracks[r["tid"]].append((abs(t-s), t, ix, delays))
        for rows in tracks.values():
            delays = min(rows)[3]
            for m, h in product((0, 1), (1, 2, 3)):
                tally[row["date"]][m] += alternatives(b, delays-delays[0], ms, h, m)
        for r, sign in product((.25, 1., 8., 32.), (-1., 1.)):
            known = np.array([.36, .48, .8*sign])*r
            tau = (np.linalg.norm(known-b, axis=1)-r)*ms
            for h in (1, 2, 3):
                pts, _ = ch["surface"](b, tau, h, ms, False)
                assert np.min(np.linalg.norm(pts-known, axis=1)) < 1e-6
                synthetic += 1
    rows = Path(__file__).with_name("result.txt").read_text().splitlines()
    for date, counts in sorted(tally.items()):
        saved = next(line for line in rows if line.startswith(date+" "))
        assert list(counts.ravel()) == list(map(int, saved.split()[4:]))
    print("dates matched by alternate inversion", len(tally))
    print("synthetic inverse checks", synthetic)
    windows = tab("male-slow-clicks-windows.tsv")
    bouts = tab("male-slow-clicks-bouts.tsv")
    code = lambda r: r["stream"] == "real" and r["role"] == "holdout" and int(r["n_clicks"]) >= 3
    matches = [(x, r) for x in bouts if code(x) for r in buoys for w in windows
               if x["date"] == r["date"] == w["date"] and r["file"] == w["file"]]
    assert len({id(x) for x, _ in matches}) == 6
    assert not any(float(x["t0"]) <= float(r["t0_abs"]) <= float(x["t_end"]) for x, r in matches)
    print("same file but no overlapping snapshots verified")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("assertions required")
    main()
