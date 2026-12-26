"""The four scores once more, with none of the code of third.py or course.py.     python3 second.py DATA"""
import sys

import numpy as np
import scipy.io

END = {"061b": 26800, "061c": 21860, "090b": 32480, "090c": 30140, "090a": 36851}          # the tag came off, tools/s06.py
R = {}
for t in ("061a", "061b", "061c", "090a", "090b", "090c"):
    m = scipy.io.loadmat(f"{sys.argv[1]}/sw15_{t}prh10.mat")
    n = END.get(t, 10 ** 9) * 10
    R[t] = m["p"].ravel()[:n], (np.cos(m["pitch"]) * np.exp(1j * m["head"])).ravel()[:n]
for a, b, late in (("061a", "061b", 4986), ("061a", "061c", 8818), ("090c", "090a", -4789), ("090c", "090b", -3340)):
    (p, z), (q, w) = R[a], R[b]
    top = low = n = 0
    for s in range(max(late, 0) * 10, len(p) - 600, 600):
        k = s - late * 10
        if 0 <= k <= len(q) - 600 and min(p[s:s + 600].reshape(-1, 10).mean(1).min(), q[k:k + 600].reshape(-1, 10).mean(1).min()) > 100:
            x, y = z[s:s + 600].mean(), w[k:k + 600].mean()
            top, low, n = top + (x * y.conj()).real, low + abs(x) * abs(y), n + 1
    print(f"{a} with {b}: {n} minutes, {top / low:+.3f}")
