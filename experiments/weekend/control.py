"""R2: is the weekend difference in the Caribbean larger than in the open Pacific? See plan-2.md.

Usage: python3 -I experiments/weekend/control.py S02.csv S782M.csv S01.csv S28V.xlsx
"""
import contextlib
import importlib.util
import io
import pathlib
import sys

import numpy as np
import pandas as pd


def load(name, argv):
    spec = importlib.util.spec_from_file_location(name, pathlib.Path(__file__).with_name(name + ".py"))
    m = importlib.util.module_from_spec(spec)
    old, sys.argv = sys.argv, argv
    with contextlib.redirect_stdout(io.StringIO()):
        spec.loader.exec_module(m)
    sys.argv = old
    return m


s = load("score", sys.argv)
r = s.read(sys.argv[1:4])
new = load("repeat", ["repeat.py", sys.argv[4], "--quiet"]).r
new = pd.DataFrame(dict(sea="Caribbean, other years", block=new.LocName + new.Year.astype(str), Count=new.Count, day=new.day))
every = pd.concat([r[r.sea != "Mediterranean"][["sea", "block", "Count", "day"]], new], ignore_index=True)
rng = np.random.default_rng(2)


def fakes(g, first, k=20000):
    y, day, block = g.Count.values, g.day.values, pd.factorize(g.sea + g.block)[0]
    turned = (day + rng.integers(0, 7, (k, block.max() + 1))[:, block]) % 7
    return s.gap(y, day >= first), s.gap(y, turned >= first)


for label, first in (("weekend", 5), ("Sunday", 6)):
    near, near0 = fakes(every[every.sea != "Pacific"], first)
    far, far0 = fakes(every[every.sea == "Pacific"], first)
    d, d0 = near - far, near0 - far0
    d0 = d0[np.isfinite(d0)]
    print(f"{label}: Dominica and the Caribbean {100 * (np.exp(near) - 1):+.1f}%, p lower {np.nanmean(near0 <= near):.4f}; Pacific {100 * (np.exp(far) - 1):+.1f}%; difference {100 * d:+.1f} points, p lower {(1 + np.sum(d0 <= d)) / (len(d0) + 1):.4f}")
