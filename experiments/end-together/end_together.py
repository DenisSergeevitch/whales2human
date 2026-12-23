"""Do two dives that began together also end together, more than each whale's own dive times give by chance?

end_together.py S06 --plan   dives, their length and power; joint dives are counted, their ends not compared
end_together.py S06          the score

Needs numpy and scipy. Rules: plan.md
"""
import hashlib
import sys
from itertools import combinations
from pathlib import Path

import numpy as np
from scipy.io import loadmat

# Offsets from clicks that both tags list (T-1229). Two sensor records skip seconds (theories/failed/next-click.md).
PAIRS = {"sw14_119": {"a": 0, "b": 1870.17}, "sw15_061": {"b": 0, "c": 3833.84},
         "sw15_078": {"a": 0, "b": 1224.22, "c": 2466.84}, "sw15_090": {"a": 0, "b": 1449.72}, "sw15_091": {"a": 0, "b": 2011.47}}
SKIP = {"sw15_091a": (6432, 11.23)}
END = {"sw15_078c": 16346}                     # after this its clock is off by an unknown 9 to 17 s
SURFACE, DEEP, TOGETHER, TURN = 10.0, 200.0, 60.0, .8


def load(folder):
    known = dict(reversed(line.split()) for line in Path(__file__).with_name("inputs.sha256").read_text().splitlines())
    tags = {}
    for d, g in PAIRS.items():
        for x in g:
            f = Path(folder) / f"{d}{x}prh10.mat"
            with open(f, "rb") as h:
                assert hashlib.file_digest(h, "sha256").hexdigest() == known["S06/" + f.name], f.name
            m = loadmat(f, variable_names=["p", "fs"])
            fs = float(m["fs"].ravel()[0])
            p = m["p"].ravel().astype(float)
            tags[d + x] = (p[:int(END[d + x] * fs)] if d + x in END else p), fs
    return tags


def common(tag, i, fs):
    at, length = SKIP.get(tag, (np.inf, 0))
    return i / fs + (length if i / fs > at else 0) + PAIRS[tag[:8]][tag[8]]


def dives(tag, p, fs):
    """Whole dives below DEEP: start (last above 10 m), turn (last below 80% of the greatest depth), end (first above 10 m)."""
    down = np.r_[False, p >= SURFACE, False]
    a, b = np.flatnonzero(down[1:] & ~down[:-1]), np.flatnonzero(~down[1:] & down[:-1])
    out = []
    for i, j in zip(a, b):
        if i > 0 and j < len(p) and p[i:j].max() >= DEEP:
            t = i + np.flatnonzero(p[i:j] >= TURN * p[i:j].max())[-1]
            out.append([common(tag, k, fs) for k in (i, t, j)])
    return np.array(out)


def joint(all_dives, within=TOGETHER):
    """Pairs of dives whose starts lie within `within` seconds: date, tags, number of each dive."""
    out = []
    for d, g in PAIRS.items():
        for x, y in combinations([d + k for k in g], 2):
            lag = np.abs(all_dives[x][:, 0][:, None] - all_dives[y][:, 0])
            for i in range(len(lag)):
                j = lag[i].argmin()
                if lag[i, j] < within and lag[:, j].argmin() == i:
                    out.append((d, (x, y), (i, j)))
    return out


def lags(rows, all_dives, point, length=None):
    """Minutes between the ends (or turns). With `length`, dive times given for each row instead of the real ones."""
    out = []
    for k, (_, tags, ij) in enumerate(rows):
        s = [all_dives[t][i, 0] for t, i in zip(tags, ij)]
        n = length[k] if length is not None else [all_dives[t][i, point] - all_dives[t][i, 0] for t, i in zip(tags, ij)]
        out.append(abs(s[0] + n[0] - s[1] - n[1]) / 60)
    return np.array(out)


def chance(rows, all_dives, point, rng, n):
    """Each whale keeps its starts and gets the time of another of its dives of the day, dealt out without repeats."""
    own = {t: v[:, point] - v[:, 0] for t, v in all_dives.items()}
    out = []
    for _ in range(n):
        new = {t: rng.permutation(v) for t, v in own.items()}
        out.append(np.median(lags(rows, all_dives, point, [[new[t][i] for t, i in zip(tags, ij)] for _, tags, ij in rows])))
    return np.array(out)


def main():
    tags = load(sys.argv[1])
    ds = {t: dives(t, *v) for t, v in tags.items()}
    rows, rng = joint(ds), np.random.default_rng(20261222)
    if sys.argv[2:] == ["--plan"]:
        wide = joint(ds, 300)
        print(f"{sum(map(len, ds.values()))} whole dives, {len(rows)} pairs begun within 60 s on {len({r[0] for r in rows})} dates, {len(wide)} within 5 min")
        for t, v in ds.items():
            n = (v[:, 2] - v[:, 0]) / 60
            print(f"  {t}: {len(n)} dives of {np.median(n):.0f} min, spread {n.std():.1f}")
        null = chance(rows, ds, 2, rng, 999)
        for pull in (0, .25, .5, .75):
            hit = 0
            for _ in range(300):
                got = []
                for _, tg, ij in rows:
                    n = [rng.choice(ds[t][:, 2] - ds[t][:, 0]) for t in tg]
                    s = [ds[t][i, 0] for t, i in zip(tg, ij)]
                    got.append(abs(s[0] + n[0] - s[1] - n[1]) / 60 * (1 - pull))
                hit += (null <= np.median(got)).mean() <= .05
            print(f"  if the ends lie {pull:.0%} nearer than by chance: found in {hit / 300:.0%}")
        return
    for name, point in (("back at the surface", 2), ("turn for the surface", 1)):
        got, null = np.median(lags(rows, ds, point)), chance(rows, ds, point, rng, 4999)
        p = (1 + (null <= got + 1e-9).sum()) / 5000
        print(f"{name}: median {got:.1f} min apart, own dive times in another order {np.median(null):.1f}, p {p:.4f}" + (("  -> " + ("they end together" if p <= .05 else "not shown")) if point == 2 else ""))


if __name__ == "__main__":
    main()
