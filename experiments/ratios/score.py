"""Do unequal neighboring gaps of calls stand in simple ratios? See plan.md.

Usage: python3 -I experiments/ratios/score.py S02.csv S782M.csv S01.csv --planted | --real
Needs NumPy and pandas.
"""
import hashlib
import pathlib
import sys

import numpy as np
import pandas as pd

SHA = ["96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
       "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
       "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"]
GRID = np.log([1.5, 2, 3])
MOVE = np.linspace(-.2, .2, 401)


def cells(d, clan, kind, day, count):
    """Median gaps of every type in every clan with 20 calls on 3 dates."""
    d = d[d[clan].notna() & d[kind].notna()]
    out = []
    for (c, k), g in d.groupby([clan, kind]):
        if len(g) < 20 or g[day].nunique() < 3:
            continue
        n = int(g[count].median())
        g = g[g[count] == n]
        if n < 3 or n > 10:
            continue
        gaps = g.groupby(day)[[f"ICI{i}" for i in range(1, n)]].median().median().values.astype(float)
        if (gaps > 0).all():
            out.append((str(c), str(k), gaps))
    return out


def read(paths):
    for path, digest in zip(paths, SHA):
        if hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest() != digest:
            sys.exit(f"unexpected version of {path}")
    a, b, c = (pd.read_csv(p, low_memory=False) for p in paths)
    return {"Pacific": cells(a[a.date.str.len() == 10], "clan_name", "coda_type", "date", "nclicks"),
            "Mediterranean": cells(b[b.codacontam == "clean"], "dialectname", "codatype", "date", "nclicks"),
            "Dominica": cells(c[~c.CodaType.str.contains("NOISE")].assign(Date=c.Date.str.replace("-", "/")), "Clan", "CodaType", "Date", "nClicks")}


def steps(table):
    """ln of longer over shorter for unequal neighbors, with weights that sum to 1 in every cell."""
    r, w = [], []
    for _, _, g in table:
        v = np.abs(np.diff(np.log(g)))
        v = v[(v >= np.log(1.2)) & (v <= np.log(3.5))]
        r += list(v)
        w += [1 / max(len(v), 1)] * len(v)
    return np.array(r), np.array(w)


def beat(r, w, grid=GRID):
    """Weighted share within 5% of a simple ratio."""
    return np.average(np.abs(r[:, None] - grid).min(1) <= np.log(1.05), weights=w)


def test(r, w):
    now = beat(r, w)
    other = np.array([beat(r + m, w) for m in MOVE])
    return now, other.mean(), np.mean(other >= now - 1e-12)


def main():
    t = read(sys.argv[1:4])
    sets = {"Pacific": t["Pacific"], "Mediterranean and Dominica": t["Mediterranean"] + t["Dominica"]}
    if "--planted" in sys.argv:
        rng = np.random.default_rng(1)
        for name, table in sets.items():
            r, w = steps(table)
            line = []
            for part in (0, .2, .4, .6):
                hits = 0
                for _ in range(300):
                    v = r + rng.uniform(-.2, .2)
                    to = GRID[np.abs(v[:, None] - GRID).argmin(1)] + rng.normal(0, .025, len(v))
                    v = np.where(rng.random(len(v)) < part, to, v)
                    hits += test(v, w)[2] <= .05
                line.append(f"{100 * part:.0f}% found {hits / 300:.2f}")
            print(f"{name}: cells {len(table)}, unequal neighbors {len(r)} in {round(w.sum())} cells |", ", ".join(line))
        return
    for name, table in [*sets.items(), ("  Mediterranean alone", t["Mediterranean"]), ("  Dominica alone", t["Dominica"])]:
        r, w = steps(table)
        now, other, p = test(r, w)
        alone = ", ".join(f"{x} {100 * beat(r, w, np.log([v])):.0f}%" for x, v in (("4:3", 4 / 3), ("3:2", 1.5), ("2:1", 2), ("5:2", 2.5), ("3:1", 3)))
        print(f"{name:27} cells {round(w.sum()):3}  on the beat {100 * now:.0f}%, other factors {100 * other:.0f}%  as high at {100 * p:.1f}% of factors | {alone}")
        print(" " * 28 + "ratios, deciles:", np.round(np.exp(np.quantile(r, np.arange(.1, 1, .1))), 2))
    v = [np.diff(np.log(g)) for table in sets.values() for _, _, g in table]
    print(f"equal neighbors, within 5%: {100 * np.mean([np.mean(np.abs(q) <= np.log(1.05)) for q in v]):.0f}% of neighboring gaps, mean over all cells")


if __name__ == "__main__":
    main()
