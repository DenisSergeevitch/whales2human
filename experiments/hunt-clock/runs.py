"""T-2729. Reconstruct runs and compare to pressure on the same tag."""
from dataclasses import dataclass
from pathlib import Path
import hashlib
import sys

import numpy as np
from scipy.io import loadmat

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)] + [str(HERE.parent / p) for p in ("dive-memory", "good-hunt")]
from clock import bounds
import dive_memory as dm
import good_hunt as gh

EXPOSURE = HERE.parent / "sonar-recheck" / "exposed.txt"
SUSPECT = {"sw15_078c", "sw15_091a", "sw16_115b", "sw16_134ad"}


@dataclass
class Run:
    tag: str
    block: int
    start: float
    end: float
    whole: bool  # boundary only, before applying either depth gate
    gate: bool
    all: float
    usual: float
    linear: float
    lo: float
    hi: float
    status: str
    minute: float
    buzz: int
    pressure: float = np.nan
    error: float = np.nan
    last_mark: float = np.nan
    compared: int = 0
    outside: int = 0
    padding: float = 0.


def reconstruct(tag, t, z):
    gaps = np.diff(t) > .2
    indices = np.flatnonzero(np.r_[True, gaps] & np.r_[gaps, True])
    buzz = gh.buzzes(t)
    pieces = np.split(indices, np.flatnonzero(np.diff(t[indices]) >= 480) + 1)
    for k, j in enumerate(pieces):
        if not len(j) or t[j[-1]] - t[j[0]] < 600:
            continue
        sl = slice(j[0], j[-1] + 1)
        u, d = t[sl], z[sl]
        whole = k < len(pieces)-1 and (k > 0 or u[0] >= 480)
        ok = np.isfinite(d)
        bins = ((u[ok] - u[0]) // 60).astype(int)
        n, total = np.bincount(bins), np.bincount(bins, weights=d[ok])
        minute = np.median(total[n > 0] / n[n > 0]) if ok.any() else np.nan
        usual = z[j]
        yield Run(tag, k, u[0], u[-1], whole, np.median(usual) >= 200,
                  np.median(d[ok]) if ok.any() else np.nan,
                  np.nanmedian(usual) if np.isfinite(usual).any() else np.nan,
                  *bounds(u, d), minute, ((u[0] <= buzz) & (buzz <= u[-1])).sum(), last_mark=t[-1])


def load(root):
    pins = [s.split() for s in (HERE / "inputs.sha256").read_text().splitlines()]
    for digest, name in pins:
        with (root / name).open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != digest:
                raise ValueError(f"check {name}")
    if hashlib.sha256(EXPOSURE.read_bytes()).hexdigest() != (
            "d0a5835ca799d4ca8bb064988f54336cc465f4916cc8d4190394fb918147934b"):
        raise ValueError("check T-2373 roster")
    marks = dm.cs.read(root / "S429C" / "clall.txt")
    singles = dm.single(marks)
    runs = {tag: list(reconstruct(tag, t, z)) for tag, (t, z) in marks.items() if len(t) >= 100}
    errors = {}
    for _, name in pins:
        if not name.endswith(".mat"):
            continue
        tag = Path(name).name.split("prh")[0]
        if tag == "sw16_134a":
            tag += "d"
        if tag not in runs:
            continue
        rec = loadmat(root / name, variable_names=["p", "fs"])
        p, fs = rec["p"].ravel().astype(float), rec["fs"].item()
        t, z = marks[tag]
        x = t * fs
        ok = np.isfinite(z) & (x >= 0) & (x <= len(p)-1)
        delta = z[ok] - p[np.rint(x[ok]).astype(int)]
        err = np.nanmedian(np.abs(delta))
        if tag == "sw15_061a":  # post hoc test for a constant offset
            print("061a residual count, range, 90% span, allowance",
                  np.isfinite(delta).sum(), round(np.nanmax(delta)-np.nanmin(delta), 4),
                  round(np.diff(np.nanpercentile(delta, [5, 95])).item(), 4), 2+4/fs)
        errors[tag] = err
        for h in runs[tag]:
            h.error = err
            a, b = h.start * fs, h.end * fs
            if a >= 0 and b <= len(p)-1 and np.isfinite(h.linear):
                sample = p[int(np.ceil(a)):int(np.floor(b))+1]
                if np.isfinite(sample).all():
                    h.pressure = np.median(sample)
                    # Post hoc. A half-sample at 4 m/s adds at most 2/fs metres.
                    use = (t >= h.start) & (t <= h.end) & np.isfinite(z)
                    diff = abs(z[use] - p[np.rint(x[use]).astype(int)])
                    h.compared = np.isfinite(diff).sum()
                    h.outside = (diff > 1+2/fs).sum()
                    h.padding = max(0., np.nanmax(diff)+2/fs-1)
    print("tags total, >=100, singleton candidates, S06 matches",
          len(marks), len(runs), len(singles), len(errors))
    print("S06 median absolute difference >2 m", {t: round(float(e), 4)
                                                for t, e in errors.items() if not e <= 2})
    return runs, singles


def rosters(runs, singles, regate=False):
    hunts = {t: [h for h in group if (h.linear >= 200 if regate else h.gate)]
             for t, group in runs.items()}
    memory = {t: [h for h in hunts[t][1:] if h.whole] for t in singles}
    good = {}
    for t, group in hunts.items():
        counts = [h.buzz for h in group if h.whole]
        if t != "sw19_248b" and len(counts) >= 5 and np.median(counts) >= 4:
            good[t] = group
    return {t: v for t, v in memory.items() if len(v) >= 4}, good
