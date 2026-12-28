"""Check paired T-3903 cases through the original #2647 fitter, not prior.py."""
import csv
import hashlib
import math
import sys
from decimal import Decimal, ROUND_CEILING
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.spatial.transform import Rotation

BASE = Path(__file__).resolve().parents[2]
E = BASE / "experiments"
sys.path[:0] = [str(BASE/"tools"), str(E/"nose-axis")]
import s06
import axis
import frame
import slide


def checked(file, digest):
    if hashlib.sha256(file.read_bytes()).hexdigest() != digest:
        raise ValueError(file)
    return file


def cases(r, calls, limit):
    tag, fs, s = r["tag"], r["fs"], r["s"]
    bounds = next(z for z in axis.table("deployments.csv") if z["tag"] == tag)
    on, off = float(bounds["on_whale_s"])+30, float(bounds["off_whale_s"])-30
    for row in sorted(calls, key=lambda z: float(z["TsTo"])):
        if row["Tag"][2:] != tag[5:] or row["Focal"] != "0.0" or int(row["nClicks"]) < 3:
            continue
        gaps = [float(row["ICI"+i] or "nan") for i in "12"]
        if not all(.015 <= x <= 1 for x in gaps):
            continue
        t, d = float(row["TsTo"]), sum(gaps)
        left, right = t-12, t+d+4
        ix = np.round((t+np.r_[np.arange(-120, 0)/10, d+2, d+4])*fs, 9)
        first, last = math.floor(ix[0]), math.ceil(ix[-1])
        cut = (last//s + 1)*s
        if cut > limit or left < on or right > off or first < 0 or last >= len(r["p"]):
            continue
        if any(left <= h+1 and right >= l-1 for l, h in s06.FAULTS.get(tag, ())):
            continue
        if any(left <= x <= right for x in s06.jumps(tag)):
            continue
        at = Decimal(row["TsTo"])
        if ((at-Decimal(".1"))*Decimal(str(fs))).to_integral_value(
                rounding=ROUND_CEILING) >= at*Decimal(str(fs)):
            continue
        dp = (t-np.array([.1,5.1]))*fs
        if not np.isfinite(r["p"][np.r_[np.floor(dp),np.ceil(dp)].astype(int)]).all():
            continue
        for a, b, stored in frame.read(tag, every=False):
            if a <= first/fs and last/fs < b:
                yield cut, ix, d, stored


def evaluate(A, nose, ix, d):
    # Use the forward row on only the samples needed for the window.
    k = np.arange(math.floor(ix.min()), math.ceil(ix.max())+1)
    forward = A[k] @ nose
    angles = np.degrees(np.arcsin(np.clip(forward/np.linalg.norm(A[k], axis=1), -1, 1)))
    theta = np.interp(ix, k, angles)
    assert np.isfinite(theta).all()
    t = np.arange(-120, 0)/10
    fits = []
    for j in range(8, 31):
        arg = 2*np.pi*(j/100)*t
        X = np.column_stack((t, np.ones(120), np.sin(arg), np.cos(arg)))
        b, err, rank, _ = np.linalg.lstsq(X, theta[:120], rcond=None)
        assert rank == 4
        v = 2*np.pi*(j/100)*np.array([d+2, d+4])
        change = np.diff(b[2]*np.sin(v)+b[3]*np.cos(v))[0]
        fits.append((err.item(), j, change))
    return np.array([theta[:120].mean(), min(fits)[2], theta[-1]-theta[-2]])


def assess(path, calls):
    r = slide.record(path)
    A = loadmat(path, variable_names=["A"])["A"].astype(float)
    dives = axis.parts(r["p"], r["fs"], r["tag"])
    selected = list(cases(r, calls, dives[0][0]))
    assert selected
    common = max(x[0] for x in selected)
    print(r["tag"], "windows", len(selected), "last cut", common)
    original = np.asarray([evaluate(A @ f.T, [1., 0., 0.], ix, d)
                           for _, ix, d, f in selected])
    answers = {}
    for size in (0, 5, 20):
        for label in (["x"] if not size else ["x","y","z"]):
            for angle in ([0] if not size else [-size, size]):
                matrix = Rotation.from_euler(label, angle, degrees=True).as_matrix()
                # Re-average transformed raw accelerations and refit EVERY dive.
                # The finite C mask is invariant. Magnetometer beat diagnostics
                # do not enter the returned direction or readability gate.
                acc = A.copy()
                start = min(x[0] for x in selected)
                acc[start:] = A[start:] @ matrix.T
                G = slide.unit(axis.blocks(acc, r["s"]))
                good = []
                for a, b in dives:
                    assert a >= common
                    v = slide.dive(r, a, b, G, r["C"])
                    if v and v["readable"]:
                        good.append(v)
                # All cuts precede these dives. Reuse their fits but recompute
                # the calm-block median separately for each block boundary.
                cache = {}
                for cut, *_ in selected:
                    if cut in cache:
                        continue
                    gravity = G.copy()
                    gravity[:cut//r["s"]] = r["G"][:cut//r["s"]]
                    turns = frame.turns(dict(r, G=gravity), good)
                    assert turns[0][0]*r["fs"] <= min(x[1][0] for x in selected)
                    assert turns[0][1]*r["fs"] >= common
                    cache[cut] = turns[0][-1][0]
                for shared in (False, True):
                    v = np.asarray([evaluate(A, cache[common if shared else cut], ix, d)
                                    for cut, ix, d, _ in selected])
                    answers[shared, label, angle] = v
    print("zero vs stored", np.max(abs(original-answers[False, "x", 0]), axis=0))
    assert np.max(abs(original-answers[False, "x", 0])) < .01
    return answers


def main(root):
    sha = (E/"heard-call.sha256").read_text().split()[0]
    with checked(root/"s.csv", sha).open(encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    results = []
    for line in (E/"inputs.sha256").read_text().splitlines():
        digest, name = line.split()
        if name.startswith(("S06/sw15_061b", "S06/sw15_090a", "S06/sw16_134a")):
            results.append(assess(checked(root/name, digest), rows))
    assert len(results) == 3
    answers = {k: np.vstack([r[k] for r in results]) for k in results[0]}
    zero = answers[False, "x", 0]
    assert len(zero) == 52
    for shared in (False, True):
        for size in (5, 20):
            group = np.array([v for (s, _, a), v in answers.items() if shared == s and abs(a) == size])
            delta = abs(group-zero).max(axis=0)
            flip = (group*zero < 0) & (abs(group) > 1) & (abs(zero) > 1)
            print("shared", shared, size, "large", (delta > [5, 1, 1]).sum(axis=0),
                  "P,Y flips", flip.any(axis=0).sum(axis=0)[1:],
                  "max", np.round(delta.max(axis=0), 5))
    print("shared +20 y, mean >5", sum(abs(answers[True, "y", 20][:, 0]-zero[:, 0]) > 5))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
