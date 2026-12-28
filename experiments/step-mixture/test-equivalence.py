"""Algebraic counterexample, independent of either archive or fitted parameters."""
from itertools import product

import numpy as np

D = np.diff(np.eye(4), axis=0)
s = [1, 2, .5, 3]
N = D @ np.diag(s) @ D.T
q = np.linalg.eigvalsh(N)[0] / 2
all_changes = q * np.eye(3)
t = [4, .25, 3]
gaps = np.array([.2, .18, .13, .15])
for j in range(3):
    step = 3*t[j] * np.outer(np.eye(3)[j], np.eye(3)[j])
    recording = N - all_changes + step
    np.testing.assert_allclose(recording + all_changes, N + step)
    factor = np.linalg.cholesky(recording)
    z = factor @ np.array([.12, -.5, .25])
    observed = gaps * np.exp(np.r_[0., z.cumsum()])
    observed *= gaps.sum()/observed.sum()
    assert min(observed) > 0
    np.testing.assert_allclose(observed.sum(), gaps.sum())
    np.testing.assert_allclose(D @ (np.log(observed) - np.log(gaps)), z, atol=1e-14)
print("all regimes have the same conditional covariance and preserve both endpoints")

# Cross-view fourth moments for two true processes with identical one-view law.
# Conditional on two independent jumps j and k, attached either to source or sensor,
# and a separate sensor draw for view B, every joint law is centered Gaussian.
jumps = [3*t[j]*np.outer(v, v) for j, v in enumerate(np.eye(3))]
pairs = [(a+b)/2 for a in jumps for b in jumps]


def fourth_delta(cases, i, j):
    means = []
    for x, a, b in cases:
        aa, bb, ab = x[i, i]+a[i, i], x[j, j]+b[j, j], x[i, j]
        means.append([aa, bb, ab, aa*bb + 2*ab**2])
    u, v, w, raw = np.mean(means, axis=0)
    return raw - u*v - 2*w**2


for i, j in [(0, 1), (0, 2), (1, 2)]:
    source = [(p, N, N) for p in pairs]
    sensor = [(all_changes, N-all_changes+a, N-all_changes+b) for a, b in product(pairs, repeat=2)]
    assert abs(fourth_delta(source, i, j) + .5*t[i]*t[j]) < 1e-12
    assert abs(fourth_delta(sensor, i, j)) < 1e-12
print("two independent views distinguish jump origin in all three boundary pairs")
