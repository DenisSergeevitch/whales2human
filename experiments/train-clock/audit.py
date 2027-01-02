"""T-3278. One affine clock for all three 090 stretches, slack in metres."""
from hashlib import file_digest
from itertools import product
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import linprog

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "experiments"
sys.path[:0] = [str(ROOT / "tools"), str(EXP / "click-maker"), str(EXP / "hear-who-copies")]
import s06
import click_maker as edges
import score as clock


def depth(folder, tag, t):
    path = folder / f"{tag}prh10.mat"
    pins = {Path(f).name: h for h, f in
            (s.split() for s in (EXP / "inputs.sha256").read_text().splitlines()
             if len(s.split()) == 2)}
    with path.open("rb") as stream:
        if file_digest(stream, "sha256").hexdigest() != pins[path.name]:
            raise ValueError(path.name)
    data = s06.loadmat(str(path), variable_names=["p", "fs"])
    fs = data["fs"].item()
    pressure = data["p"].ravel()
    return np.interp(t*fs, np.arange(len(pressure)), pressure, left=np.nan, right=np.nan)


def collect(csv, clall, folder):
    if clock.sha(csv) != clock.RETAG_SHA or clock.sha(clall) != edges.SHA256:
        raise ValueError("Check S19A and S429C")
    rows = clock.load_retag(csv)
    fit = clock.coda_clock(rows["sw090a"], rows["sw090b"])
    assert fit["n"] == 176
    a, b = "sw15_090a", "sw15_090b"
    clicks = edges.read(clall)
    ta, tb = clicks[a][0], clicks[b][0]+1449.72
    bouts = edges.bouts(ta, tb)
    names = [edges.maker(ta, tb, v) for v in bouts]
    sizes = [len(v) for v in bouts]
    print("stretches", sizes, names)
    assert names == ["a", "b", "b"] and sizes == [251, 131, 101]
    train = np.repeat(np.arange(3), sizes)
    x, d = np.vstack(bouts).T
    y = x+d-1449.72
    print("distinct times", len(np.unique(x)), len(np.unique(y)))
    lag = 1000*(y+fit["a"]+fit["b"]*y-x)
    z = abs(depth(folder, a, x)-depth(folder, b, y))
    lo = min(y.min(), (fit["ta0"]-fit["a"])/(1+fit["b"]))
    hi = max(y.max(), (fit["ta1"]-fit["a"])/(1+fit["b"]))
    allowance = 10+3000*fit["sd"]
    print("clock", fit["n"], fit["a"], fit["b"]*1e6, allowance)
    for i in range(3):
        mask = (train == i) & np.isfinite(z)
        if not mask.any():
            raise ValueError("No usable pressure")
        print("train", i+1, mask.sum(), sizes[i]-mask.sum(), lag[mask].min(),
              lag[mask].max(), z[mask].min(), z[mask].max())
    keep = np.isfinite(z)
    return train[keep], lag[keep], z[keep], ((y-lo)/(hi-lo))[keep], allowance


def solve(data, names, mode="joint", omit=None):
    train, lag, gap, u, e = data
    if omit is not None:
        train, lag, gap, u = (v[train != omit] for v in (train, lag, gap, u))
    if names is None:
        sign = np.repeat([1, -1], len(train))
        train, lag, gap, u = (np.tile(v, 2) for v in (train, lag, gap, u))
    else:
        sign = np.array([1 if c == "A" else -1 for c in names])[train]
    if mode == "flat":
        gap = np.zeros_like(gap)
    if mode == "fixed":
        e = 0.
    if mode == "double":
        e *= 2
    weights = np.column_stack((1-u, u))
    if mode == "offset":
        weights = np.ones((len(train), 1))
    if mode == "separate":
        weights = np.hstack([weights*(train == i)[:, None] for i in range(3)])
    # Map B onto A. B later favors A. Endpoint corrections are in ms.
    matrix = np.column_stack((-1.5*sign[:, None]*weights, -np.ones(len(train))))
    rhs = 1.5*sign*lag-gap
    k = weights.shape[1]
    fit = linprog([0.]*k+[1.], A_ub=matrix, b_ub=rhs,
                  bounds=[(-e, e)]*k+[(0, None)], method="highs")
    if not fit.success or np.max(matrix@fit.x-rhs) > 1e-6:
        raise ValueError(fit.message)
    return fit.x[-1], fit.x[:-1]


if __name__ == "__main__":
    data = collect(*map(Path, sys.argv[1:]))
    modes = ["joint", "fixed", "offset", "separate", "double", "flat"]
    print("makers", *modes, "omit1 omit2 omit3 left_ms right_ms")
    for chars in product("AB", repeat=3):
        name = "".join(chars)
        values = [solve(data, name, mode)[0] for mode in modes]
        omissions = [solve(data, name, omit=i)[0] for i in range(3)]
        print(name, *(f"{v:.6f}" for v in (*values, *omissions, *solve(data, name)[1])))

    # Any constant in the intersection works for both signs of every pair.
    train, lag, gap, _, e = data
    for omit in (None, 0, 1, 2):
        mask = train != omit if omit is not None else np.ones_like(train, bool)
        radius = (20-gap[mask])/1.5
        low = max(-e, np.max(-lag[mask]-radius))
        high = min(e, np.min(-lag[mask]+radius))
        print("both signs, omit", omit, "affine", solve(data, None, omit=omit)[0],
              "constant", solve(data, None, "offset", omit)[0], "interval", low, high)
