"""After review: early against late with the pose, or the steadiness of the body, truly held. Usage: held.py S06_DIR

flip.py and attack.py turned the jolts in a circle over the whole rest. That moves them from one pose into the other, and
the ratio is then below 1 by chance alone. Here the jolts of a rest are turned only within the seconds of their own class.
"""
import importlib.util
import pathlib
import sys

import numpy as np
import scipy.io
from scipy.stats import binomtest

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
rng = np.random.default_rng(6)
rows, got = [], {}
for t, a, n, j in s.rests(sys.argv[1]):
    if t not in got:
        m = scipy.io.loadmat(next(pathlib.Path(sys.argv[1]).glob(f"{t}prh*.mat")), variable_names=["Aw", "pitch", "fs"])
        fs = float(m["fs"].squeeze())
        k = (np.arange(int(len(m["pitch"]) / fs) + 1) * fs).astype(int)
        A = np.add.reduceat(np.nan_to_num(m["Aw"]), k[:-1], 0)[: len(k) - 1]
        x = np.degrees(np.nan_to_num(m["pitch"].ravel()))
        got[t] = A / np.linalg.norm(A, axis=1, keepdims=True), np.array([np.median(x[u:v]) for u, v in zip(k, k[1:])])
    up, pitch = got[t]
    down = np.convolve(pitch[a + 60:a + 60 + n] > 0, np.ones(31) / 31, "same") <= .5
    w = np.array([np.degrees(np.arccos(np.clip(up[u - 40] @ up[u - 20], -1, 1))) for u in range(a + 60, a + 60 + n)])
    hit = np.zeros(n)
    hit[j.astype(int)] = 1
    rows.append((t, hit, down, w <= np.median(w), np.arange(n) < n / 2))


def ratio(rs):
    """Early to late, Mantel and Haenszel over the two classes. rs: hits, class, early"""
    A = np.zeros((2, 2, 2))
    for h, c, e in rs:
        for i in (0, 1):
            for g in (0, 1):
                k = (c == i) & (e == g)
                A[i, g] += h[k].sum(), k.sum()
    up = sum(A[i, 1, 0] * A[i, 0, 1] / A[i, :, 1].sum() for i in (0, 1))
    return up / sum(A[i, 0, 0] * A[i, 1, 1] / A[i, :, 1].sum() for i in (0, 1))


def turn(h, c):
    out = np.zeros_like(h)
    for i in (0, 1):
        k = np.flatnonzero(c == i)
        if len(k):
            out[k] = np.roll(h[k], rng.integers(len(k)))
    return out


for word, col in (("pose", 2), ("steadiness", 3)):
    rs = [(r[1], r[col].astype(int), r[4]) for r in rows]
    v, z = ratio(rs), np.array([ratio([(turn(h, c), c, e) for h, c, e in rs]) for _ in range(2000)])
    print(f"early to late with {word} held, jolts turned within their class: {v:.2f} times, chance {np.quantile(z, .025):.2f} to {np.quantile(z, .975):.2f} (median {np.median(z):.2f}), two-sided p {min(1, 2 * min(np.mean(z >= v), np.mean(z <= v))):.3f}")
e = [sum(r[1][~r[2] & (r[4] == g)].sum() for r in rows) for g in (True, False)]
t = [sum((~r[2] & (r[4] == g)).sum() for r in rows) for g in (True, False)]
print(f"head up: first half {e[0]:.0f} jolts in {t[0] / 3600:.2f} h, second half {e[1]:.0f} in {t[1] / 3600:.2f} h, exact p {binomtest(int(e[0]), int(sum(e)), t[0] / sum(t)).pvalue:.2f}")


def place(cut):
    q = [cut(r) for r in rows]
    q = [h for h in q if h.sum()]
    f = lambda v: np.concatenate([(np.flatnonzero(h) + .5) / len(h) for h in v]).mean()
    z = np.array([f([np.roll(h, rng.integers(len(h))) for h in q]) for _ in range(4000)])
    v = f(q)
    return int(sum(h.sum() for h in q)), len(q), v, np.mean(np.abs(z - .5) >= abs(v - .5))


print("head-up time alone as the rest: %d jolts in %d rests, place %.3f, two-sided p %.3f" % place(lambda r: r[1][~r[2]]))
print("without sw15_090b: %d jolts in %d rests, place %.3f, two-sided p %.3f" % place(lambda r: r[1] if r[0] != "sw15_090b" else np.zeros(1)))
v = [((np.flatnonzero(r[1]) + .5) / len(r[1])).mean() for r in rows if r[1].sum()]
print(f"rests with jolts whose mean place is in the first half {sum(x < .5 for x in v)} of {len(v)}, sign test p {binomtest(sum(x < .5 for x in v), len(v)).pvalue:.3f}; whales 5 of 5, p {binomtest(5, 5).pvalue:.4f}")
