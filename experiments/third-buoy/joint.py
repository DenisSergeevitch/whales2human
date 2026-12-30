"""Post-score consistency check, restricted to real gaps with four arrival times."""
from collections import defaultdict
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import least_squares

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import paths
import score
import separation


def arrivals(folder):
    views = defaultdict(list)
    for g in score.load(folder, "gaps"):
        views[score.key(g)].append(g)
    for m in score.load(folder, "matches"):
        rows = views[score.key(m)]
        g, = [r for r in rows if int(r["keep"])]
        if m["state"] != "single" or not int(g["q"]) or len(rows) < 2:
            continue
        seq = {r["witness"]: [int(r["w"+k]) for k in "PAMBN"] for r in rows}
        assert all(r[k] == g[k] for r in rows for k in "pabn")
        peak = int(g["at_q"]) + int(g["offset"])
        seq[g["target"]] = [int(g["p"]), int(g["a"]), peak, int(g["b"]), int(g["n"])]
        seq["D"] = [int(m[k]) for k in ("dp", "da", "m", "db", "dn")]
        assert set(seq) == set("ABCD")
        yield g["date"], np.array([seq[dev] for dev in "ABCD"]).T


def solutions(xyz, delays):
    # Point and null direction of the 3 x 4 linear system relative to A.
    b = xyz[1:] - xyz[0]
    matrix = np.column_stack([b, delays[1:]])
    rhs = ((b*b).sum(axis=1) - delays[1:]**2)/2
    point, _, rank, _ = np.linalg.lstsq(matrix, rhs, rcond=None)
    assert rank == 3
    direction = np.linalg.svd(matrix, full_matrices=True)[2][-1]

    def dot(u, v):
        return u[:3] @ v[:3] - u[3]*v[3]

    roots = np.roots([dot(direction, direction), 2*dot(point, direction), dot(point, point)])
    valid = []
    for t in roots:
        if t.imag != 0:
            continue
        r = point + t.real*direction
        if min(r[3]+delays) < 0:
            continue
        source = xyz[0] + r[:3]
        ranges = np.linalg.norm(xyz-source, axis=1)
        assert abs(ranges[0]-r[3]) < 1e-5
        assert np.max(abs(ranges-ranges[0]-delays)) < 1e-5
        valid.append(bool(source[2] < 0))
    return len(valid), sum(valid)


def approximate(xyz, delays):
    i, j = np.triu_indices(4, 1)

    def errors(x):
        v = np.linalg.norm(x-xyz, axis=1) - delays
        return v[i]-v[j]

    def derivative(x):
        u = x-xyz
        u /= np.linalg.norm(u, axis=1, keepdims=True)
        return u[i]-u[j]

    x0 = xyz.mean(axis=0)
    x0[2] -= np.linalg.norm(xyz[i]-xyz[j], axis=1).max()/2
    fit = least_squares(errors, x0, jac=derivative, method="trf", loss="linear",
                        bounds=(-np.inf, [np.inf, np.inf, 0]), max_nfev=2000,
                        ftol=1e-11, xtol=1e-11, gtol=1e-11)
    return abs(errors(fit.x)).max(), fit.success


def report(folder, tracks):
    for date, rows in arrivals(folder):
        for label, samples in zip("PAMBN", rows, strict=True):
            xyz = []
            for dev, tick in zip("ABCD", samples, strict=True):
                t, *coords = tracks[date, dev].T
                assert t[0] <= tick/16000 <= t[-1]
                xyz.append([np.interp(tick/16000, t, x) for x in coords])
            delays = (samples-samples[0])*1468/16000
            n, below = solutions(np.array(xyz), delays)
            error, ok = approximate(np.array(xyz), delays)
            print(date, label, "solutions", n, "negative z", below,
                  "max error m", round(error, 5), "converged", ok)


if __name__ == "__main__":
    report(HERE, paths.positions())
    if len(sys.argv) > 1:
        panel = HERE / "supplement"
        report(panel, separation.original(Path(sys.argv[1]).resolve(), panel))
