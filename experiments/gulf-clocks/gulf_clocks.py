"""Could wrong tag clocks hide companions leaving the surface together in the Gulf of California?

gulf_clocks.py DIR --plan   how often the test finds a clock error planted in slid records. Compares no real times between whales
gulf_clocks.py DIR          the score
DIR holds accessory.csv.zip of doi:10.5441/001/1.rj857167. Rules: plan.md. Needs numpy and pandas.
"""
import hashlib
import sys
import zipfile
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd

HASH = "6189e85a2c33d2a70dde7e7e1666cbbc0c2d52c9218fcbd075e5893dce0fc36c"
GROUP = ("4400837", "4405841", "4405843", "4405963")
START, STOP = 1175021400.0 + 3 * 3600, 1175212800.0      # window of #1565: 27 March 2007 21:50 to 30 March 00:00
SLIDE, BLOCK, NEAR, SOFT = 2400.0, 4 * 3600.0, 30.0, 15.0
OFF = np.arange(-120, 121, 10)                            # clock offsets tried for each tag against the first
LAG = np.arange(-240, 241, 10)
PAIRS = list(combinations(range(4), 2))
SEED = 20261222


def read(folder):
    """whale -> (departures, arrivals): 10 m crossings of whole dives below 200 m, in seconds"""
    path = Path(folder) / "accessory.csv.zip"
    with open(path, "rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == HASH, "another version of the archive"
    z = zipfile.ZipFile(path)
    name = next(n for n in z.namelist() if n.endswith("accessory.csv") and "MACOSX" not in n)
    who, when, depth = "individual-local-identifier", "timestamp", "bar:barometric-depth"
    parts = [q[q[who].isin(GROUP)] for q in pd.read_csv(z.open(name), usecols=[who, when, depth], dtype={who: str}, chunksize=2_000_000)]
    out = []
    for w, q in pd.concat(parts).groupby(who):
        t = pd.to_datetime(q[when]).to_numpy().astype("datetime64[ms]").astype("int64") / 1000
        under = -q[depth].to_numpy(float) >= 10
        edge = np.flatnonzero(np.diff(under.astype(int))) + 1
        a = edge[under[edge]]
        b = np.array([edge[edge > k][0] if (edge > k).any() else -1 for k in a])
        deep = np.array([j > 0 and (-q[depth].to_numpy(float)[k:j]).max() >= 200 for k, j in zip(a, b)])
        out.append((t[a[deep]], t[b[deep]]))
    return out


def tables(ev, move):
    """For each fold, sign and pair: how many lags lie near each value of LAG. Softly for the fit, within NEAR for the score."""
    soft, hard = np.zeros((2, 6, len(LAG))), np.zeros((2, 6, len(LAG)))
    for kind in range(2):
        for p, (i, j) in enumerate(PAIRS):
            a, b = ev[i][kind] + move[i], ev[j][kind] + move[j]
            a = a[(a >= START) & (a < STOP)]
            g = b[None] - a[:, None]
            r, c = np.nonzero(abs(g) <= 300)
            g, fold = g[r, c], ((a[r] - START) // BLOCK).astype(int) % 2
            for f in range(2):
                d = g[fold == f][:, None] - LAG[None]
                soft[f, p] += np.exp(-.5 * (d / SOFT) ** 2).sum(0)
                hard[f, p] += (abs(d) <= NEAR).sum(0)
    return soft, hard


AT = np.array(np.meshgrid([0], OFF, OFF, OFF, indexing="ij")).reshape(4, -1)     # all sets of clocks, first tag as reference
IDX = np.stack([(AT[j] - AT[i]) // 10 + 24 for i, j in PAIRS])                     # their place in LAG


def score(ev, move=(0, 0, 0, 0)):
    """Clocks fitted on one half of the hours, counted on the other: at the fitted lags, at the mirrored lags, at zero."""
    soft, hard = tables(ev, move)
    at = mirror = zero = 0
    fits = []
    for f in range(2):
        total = sum(soft[f, p][IDX[p]] for p in range(6))
        best = np.flatnonzero(total >= total.max() - 1e-9)
        k = best[abs(AT[:, best]).sum(0).argmin()]
        fits.append(AT[:, k])
        for p in range(6):
            q = IDX[p, k]
            at += hard[1 - f, p, q]
            mirror += hard[1 - f, p, len(LAG) - 1 - q]
            zero += hard[1 - f, p, 24]
    return at, mirror, zero, fits


def slide(rng):
    return rng.uniform(-SLIDE, SLIDE, 4)


def null(ev, rng, n):
    return np.array([score(ev, slide(rng))[:3] for _ in range(n)])


def plant(ev, rng, model, share, clocks):
    """Slid records in which a companion due within 15 min joins with chance `share`."""
    new = [[k + m for k in e] for e, m in zip(ev, slide(rng))]
    for kind in range(2):
        for i, j in PAIRS:
            a, b = new[i][kind], new[j][kind]
            for k in np.flatnonzero((b >= START) & (b < STOP)):
                near = a[abs(a - b[k]).argmin()]
                if abs(near - b[k]) < 900 and rng.random() < share:
                    if model == "clock":             # together as off Dominica: 8 of 11 within 10 s, the others within 60 s
                        lag = rng.uniform(-10, 10) if rng.random() < 8 / 11 else rng.uniform(-60, 60)
                    else:                            # one follows the other after up to two minutes, whichever leaves first
                        lag = rng.choice([-1, 1]) * (rng.uniform(60, 120) if rng.random() < .75 else rng.uniform(0, 60))
                    b[k] = near + lag
    return [[k + c for k in e] for e, c in zip(new, clocks)]


def close(ev, s=120):
    n = 0
    for kind in range(1):
        for i, j in PAIRS:
            a = ev[i][kind][(ev[i][kind] >= START) & (ev[i][kind] < STOP)]
            n += (abs(ev[j][kind][None] - a[:, None]).min(1) <= s).sum()
    return n


def main():
    ev, rng = read(sys.argv[1]), np.random.default_rng(SEED)
    base = null(ev, rng, 1999)
    diff = base[:, 0] - base[:, 1]
    limit = np.quantile(diff, .95)
    if "--plan" in sys.argv:
        print("departures in the window:", [int(((e[0] >= START) & (e[0] < STOP)).sum()) for e in ev])
        print(f"slid records: fitted minus mirrored {diff.mean():.1f} (95% below {limit:.0f})")
        for share in (.08, .12, .16, .24):
            row = []
            for model in ("clock", "clock right", "follow"):
                hit, n = [], []
                for _ in range(300):
                    c = rng.uniform(-120, 120, 4) * (model == "clock")
                    new = plant(ev, rng, model.split()[0], share, c)
                    s = score(new)
                    hit.append(s[0] - s[1] > limit)
                    n.append(close(new))
                row.append(f"{model}: found in {np.mean(hit):.0%}, departures within 120 s {np.mean(n):.0f}")
            print(f"  joins in {share:.0%} of cases. " + "; ".join(row))
        return
    at, mirror, zero, fits = score(ev)
    p = (1 + (diff >= at - mirror).sum()) / 2000
    print(f"held-out hours, departures and arrivals within {NEAR:.0f} s of the lag: fitted {at:.0f}, mirrored {mirror:.0f}, zero {zero:.0f}")
    print(f"  slid records: fitted {base[:, 0].mean():.1f}, mirrored {base[:, 1].mean():.1f}, zero {base[:, 2].mean():.1f}")
    print(f"  fitted minus mirrored {at - mirror:+.0f}, by chance {diff.mean():+.1f} (95% below {limit:.0f}), p {p:.4f}")
    for f, k in enumerate(fits):
        print(f"  clocks fitted on half {f + 1}, s against {GROUP[0]}: " + ", ".join(f"{w} {o:+d}" for w, o in zip(GROUP[1:], k[1:])))


if __name__ == "__main__":
    main()
