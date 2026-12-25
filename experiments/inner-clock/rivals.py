"""Post hoc: two plain reasons why neighbors could be alike without drifting tempo.

Usage: python3 -I experiments/inner-clock/rivals.py S02.csv S782M.csv S01.csv S19A.csv
1. Sections. In 1+1+3 the two long gaps are neighbors, and so are the short ones. Even rhythms
   have no sections. 2. Mixed whales. If each whale has its own habitual shape, mixing whales
   links neighbors. Known callers are therefore scored one whale at a time.
Written after the planned result.
"""
import importlib.util
import pathlib
import sys

import numpy as np
import pandas as pd

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)


def even(x):
    m = x.mean(0)
    return m.max() / m.min() < 1.3


def known(path, column, own):
    """Dominica groups of one identified whale, one date and one type."""
    d = pd.read_csv(path, low_memory=False)
    if own:
        d = d[d.Focal == 1].assign(kind=lambda t: t.guy_coda_type, day=lambda t: t.Date, who=lambda t: t.Tag, n=lambda t: t.nClicks)
    else:
        d = d.assign(who=pd.to_numeric(d[column], errors="coerce").fillna(0))
        d = d[(d.who > 0) & (d.who != 9999)].assign(kind=d.CodaType, day=d.Date.str.replace("-", "/"), n=d.nClicks)
    d = d[~d.kind.astype(str).str.contains("NOISE|i$") & d.n.between(5, 10)]
    mixed, single = [], []
    for keys, out in ((["day", "kind", "n"], mixed), (["day", "who", "kind", "n"], single)):
        for k, g in d.groupby(keys):
            x = 1000 * g[[f"ICI{i}" for i in range(1, int(g.n.iloc[0]))]].to_numpy(float)
            x = x[(x > 0).all(1)]
            x = x[(np.abs(x / np.median(x, 0) - 1) <= .5).all(1)] if len(x) else x
            if len(x) >= 8 and (x.std(0) > 0).all():
                out.append((("Dominica", "DOM", k[0]), x))
    return mixed, single


def pairs(groups):
    """Mean correlation for each pair of positions in five-click calls."""
    five = [(len(x), np.corrcoef(x.T)) for _, x in groups if x.shape[1] == 4]
    c = sum(n * m for n, m in five) / sum(n for n, _ in five)
    return "  ".join(f"{i + 1}-{j + 1} {c[i, j]:.2f}" for i, j in ((0, 1), (1, 2), (2, 3), (0, 2), (1, 3), (0, 3)))


rng = np.random.default_rng(3)
groups = s.read(sys.argv[1:5])
for sea in s.SEAS:
    part = [g for g in groups if g[0][0] == sea]
    for name, use in (("even rhythms", [g for g in part if even(g[1])]), ("uneven rhythms", [g for g in part if not even(g[1])])):
        if len({g[0] for g in use}) >= 5:
            s.report(f"{sea}, {name}", use, rng)
            if name == "even rhythms":
                s.report(f"{sea}, {name}, ranks", use, rng, True)
            if any(x.shape[1] == 4 for _, x in use):
                print("    gaps of five-click calls:", pairs(use))
        else:
            print(f"{sea}, {name}: {len(use)} groups on {len({g[0] for g in use})} dates, too few")
for name, path, column, own in (("S01 known callers", sys.argv[3], "IDN", False), ("S19A tag wearers", sys.argv[4], "Tag", True)):
    mixed, single = known(path, column, own)
    for label, use in (("whales mixed", mixed), ("one whale at a time", single), ("one whale, even", [g for g in single if even(g[1])]),
                       ("one whale, uneven", [g for g in single if not even(g[1])])):
        if len({g[0] for g in use}) >= 5:
            s.report(f"{name}, {label}", use, rng)
        else:
            print(f"{name}, {label}: {len(use)} groups on {len({g[0] for g in use})} dates, too few")
