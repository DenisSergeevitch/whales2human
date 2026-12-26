"""After the score: two of the thirteen compasses are broken. repaired.py S06

The angle between gravity and the Earth's field must stay the same however a whale lies. @abarsegov (#1613) found that it does
not on 119b. We repeat the check on all 13 tags, below 50 m and without strong acceleration, and score again without the
pairs of the broken compasses, and with 119b repaired in both ways of #1613."""
import os
import sys
from itertools import permutations, product
from pathlib import Path

import numpy as np
from scipy.io import loadmat

import heading_turn as h


def unit(x):
    return x / np.linalg.norm(x, axis=1, keepdims=True)


def dip(a, m):
    d = np.degrees(np.arcsin(np.clip((unit(a) * unit(m)).sum(1), -1, 1)))
    lo, mid, hi = np.percentile(d, [25, 50, 75])
    return mid, hi - lo


def frame(a, m):
    x = unit(a)
    y = unit(np.cross(x, unit(m)))
    return np.stack([x, y, np.cross(x, y)], -1)


def heading(A, M):
    p, r = np.arcsin(np.clip(unit(A)[:, 0], -1, 1)), np.arctan2(A[:, 1], A[:, 2])
    x = M[:, 0] * np.cos(p) - M[:, 1] * np.sin(r) * np.sin(p) - M[:, 2] * np.cos(r) * np.sin(p)
    return np.arctan2(-(M[:, 1] * np.cos(r) - M[:, 2] * np.sin(r)), x)


def line(name, T, rng):
    r, p, mean, hi = h.test(T, rng, 9999)
    print(f"  {name}: {r:+.3f}, by chance {mean:+.3f} (to {hi:+.3f}), p {p:.4f}, {sum(x[4] for x in T)} moments, {len(T)} pairs")


def main():
    broken = []
    for l in Path(__file__).with_name("inputs.sha256").read_text().splitlines():
        if not l.split()[1].startswith("S06/"):
            continue
        f = l.split()[1][4:]
        d = loadmat(os.path.join(sys.argv[1], f), squeeze_me=True, variable_names=["A", "M", "p"])
        A, M = d["A"].astype(float), d["M"].astype(float)
        g = np.linalg.norm(A, axis=1)
        ok = np.isfinite(A).all(1) & np.isfinite(M).all(1) & (d["p"] > 50)
        ok &= abs(g - np.median(g[ok])) < .05 * np.median(g[ok])
        a, m = A[ok][::5], M[ok][::5]
        size = np.percentile(np.linalg.norm(m, axis=1), [25, 50, 75])
        tried = sorted((dip(a, m[:, list(o)] * s)[1], dip(a, m[:, list(o)] * s)[0], o, s) for o in permutations(range(3)) for s in product((1, -1), repeat=3))
        tried = [t for t in tried if t[1] < 0]
        mid, w = dip(a, m)
        if w > 10:
            broken.append(f[:9])
        print(f"{f[:9]}: dip {mid:+.1f}, middle half {w:.1f} degrees; field size varies {100 * (size[2] - size[0]) / size[1]:.0f}%; best of 48 changes of axes: {tried[0][2]} {tried[0][3]} {tried[0][1]:+.1f}, {tried[0][0]:.1f}")
    print("broken:", broken)
    R, rng = h.load(sys.argv[1]), np.random.default_rng(11)
    whole = {k: v for k, v in R.items() if k not in broken}
    for w in (300, 600, 1200, 1800):
        T = h.tables(h.news(whole, w)[0], h.mates(whole), w)
        print(f"{w // 60} min, whole compasses only")
        line("all", T, rng)
        if w in (600, 1800):
            for d in sorted({x[0][:8] for x in T}):
                line("without " + d, [x for x in T if not x[0].startswith(d)], rng)
    d = loadmat(os.path.join(sys.argv[1], "sw14_119bprh10.mat"), squeeze_me=True)
    A, M, Aw, Mw = (np.nan_to_num(d[k].astype(float)) for k in ("A", "M", "Aw", "Mw"))
    C = np.einsum("nij,nkj->nik", frame(Aw, Mw), frame(A, M))
    M2 = np.einsum("nij,nj->ni", C, M * [-1, 1, 1])
    fs, t0 = float(d["fs"]), R["sw14_119b"][0]
    for name, (a, m) in {"magnetometer": (Aw, M2), "accelerometer": (Aw * [1, -1, 1], M2 * [1, -1, 1])}.items():
        c, s = np.cos(np.arcsin(np.clip(unit(a)[:, 0], -1, 1))), heading(a, m)
        i = np.clip(np.round((np.arange(len(R["sw14_119b"][2])) + t0 - h.ADD["sw14_119b"]) * fs).astype(int), 0, len(s) - 1)
        v = np.nan_to_num(c[i][:, None] * np.c_[np.cos(s[i]), np.sin(s[i])])
        Q = {**whole, "sw14_119b": (t0, np.r_[[[0, 0]], np.cumsum(v, 0)], R["sw14_119b"][2])}
        T = h.tables(h.news(Q, h.MAIN)[0], h.mates(Q), h.MAIN)
        print(f"119b repaired, if the {name} is wrong")
        line("all", T, rng)
        line("the pair of 119", [x for x in T if x[0].startswith("sw14_119")], rng)


if __name__ == "__main__":
    main()
