"""Descriptive: which call types carry the likeness of neighbors, and in what pattern?

Usage: python3 -I experiments/inner-clock/types.py S02.csv S782M.csv S01.csv S19A.csv
Rhythms are grouped by the outline of their mean gaps, long (L) or short (s), split at the geometric
middle; E marks an even rhythm. Written after all scores. No test is claimed.
"""
import collections
import importlib.util
import pathlib
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)

kinds = collections.defaultdict(list)
for key, x in s.read(sys.argv[1:5]):
    m = x.mean(0)
    outline = "E" * len(m) if m.max() / m.min() < 1.3 else "".join("L" if v > np.sqrt(m.max() * m.min()) else "s" for v in m)
    kinds[key[0], outline].append((key, x))
rng = np.random.default_rng(1)
for (sea, outline), groups in sorted(kinds.items(), key=lambda v: (v[0][0], -sum(len(x) for _, x in v[1]))):
    d = s.by_date(groups)
    calls = sum(len(x) for _, x in groups)
    if len(d) < 5:
        continue
    c = sum(len(x) * np.corrcoef(x.T) for _, x in groups) / calls
    v = np.array(list(d.values()))
    gaps = np.average([x.mean(0) for _, x in groups], axis=0, weights=[len(x) for _, x in groups])
    spread = np.average([x.std(0) for _, x in groups], axis=0, weights=[len(x) for _, x in groups])
    print(f"{sea:13} {outline:9} dates {len(d):3} calls {calls:5}  D {v.mean():+.3f}  above 0 on {np.mean(v > 0):.0%}  gaps ms {gaps.round().astype(int).tolist()}  spread ms {spread.round(1).tolist()}")
    print("              neighbors", np.diag(c, 1).round(2).tolist(), " two apart", np.diag(c, 2).round(2).tolist(), " first-last", round(c[0, -1], 2))
