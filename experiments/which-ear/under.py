"""The planned scores again without moments at the surface. Added after T-1487.

Usage: python3 -I experiments/which-ear/under.py S19A.csv S06_DIR
A call, real or moved, counts only if the tag stays at 2 m or deeper in all its windows.
"""
import importlib.util
import pathlib
import sys

import numpy as np
import scipy.io

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
tags = s.read(*sys.argv[1:3])
for t in tags:
    m = scipy.io.loadmat(next(pathlib.Path(sys.argv[2]).glob(f"sw??_{t.name[2:]}prh*.mat")), variable_names=["p", "fs"])
    p = m["p"].ravel()
    depth = p[np.minimum(np.round(np.arange(t.n) * float(m["fs"].squeeze())).astype(int), len(p) - 1)]
    up = np.r_[0, np.cumsum(depth < 2)]
    q = np.arange(2 * s.W, t.n - s.W - 3)
    under = np.zeros(t.n, bool)
    under[q] = up[q + s.W + 3] == up[q - 2 * s.W]
    for k in t.fine:
        t.fine[k] &= under
        t.refit(k)
s.real(tags)
