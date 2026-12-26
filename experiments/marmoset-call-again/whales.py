"""Chosen after the score. In the whale table of T-2637: how many answered pairs would there be by coincidence? NumPy.
    python3 -I experiments/marmoset-call-again/whales.py TABLE      # S19A, the table of T-2637
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "same-call-again"))
import score as S  # noqa: E402

D = S.Data(S.sessions(S.load(sys.argv[1])))
rng = np.random.default_rng(10)
a, b = D.at["a"], D.at["b"]


def count(oth):
    n = [0, 0]
    for k, o in enumerate(oth):
        i = np.flatnonzero(D.sess == k)
        if len(o) and len(i):
            s = np.sort(o[:, 0])
            for j, hi in enumerate((1, 2)):
                n[j] += np.sum(np.searchsorted(s, np.minimum(a[1][i] + hi, b[0][i] - S.JOINT)) > np.searchsorted(s, a[1][i]))
    return [int((D.design(oth)[:, 0] == 0).sum()), *n]


real, null = count(D.oth), np.array([count(D.moved(rng)) for _ in range(500)])
for j, what in enumerate(("another whale's coda starts between the starts of her two (T-2637)", "within 1 s after the end of her first", "within 2 s after the end of her first")):
    lo, hi = np.percentile(null[:, j], [2.5, 97.5])
    print(f"{what}: {real[j]} of {D.n} pairs; others moved in time {null[:, j].mean():.0f} ({lo:.0f} to {hi:.0f})")
