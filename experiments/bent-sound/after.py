"""Looks made after the score of bent.py, none of them planned. See plan.md and ../../discoveries/bent-sound.md.

    python3 after.py escarpment.csv elsewhere.csv > after.txt          a minute"""
import sys
from pathlib import Path

import numpy as np

from bent import WATER, Bent, load, paths, planted_rows, seen


def residual(y, A):
    return y - A @ np.linalg.lstsq(A, y, rcond=None)[0]


def look(W, reps=4000):
    """metres shared by two whales of one recording, degrees of misfit they share, and how alike the depth of one is to the misfit of the other"""
    z, m, own = (np.zeros(len(W.z)) for _ in range(3))
    for s in dict.fromkeys(W.station):
        k = W.station == s
        a, x, c = np.radians(W.a[k]), W.r[k] / 1e3, (W.z[k] - np.median(W.z[k])) / 100
        A = np.column_stack([*[(W.dep[k] == q) * 1.0 for q in dict.fromkeys(W.dep[k])], x, x ** 2, np.cos(a), np.sin(a)])
        z[k], m[k], own[k] = residual(W.z[k], A), residual(W.m[k], A), residual(W.m[k], np.column_stack([A, c, c * x, c * x ** 2, c ** 2]))
    i, j, w = W.i, W.j, W.w
    _, day = np.unique(W.day[i], return_inverse=True)
    q = np.random.default_rng(0).integers(day.max() + 1, size=(reps, day.max() + 1))

    def alike(p, o):
        p, o = p / p.std(), o / o.std()
        top, all_ = np.bincount(day, w * (p[i] * o[j] + p[j] * o[i]) / 2), np.bincount(day, w)
        s = top[q].sum(1) / all_[q].sum(1)
        return top.sum() / all_.sum(), *np.percentile(s, [2.5, 97.5])
    root = lambda v: float(np.sqrt(max((w * v[i] * v[j]).sum() / w.sum(), 0)))                   # noqa: E731
    return dict(metres=root(z), degrees=root(m), depth_misfit=alike(z, m), depth_misfit_own=alike(z, own), misfits_own=alike(own, own))


def text(q):
    return f"{q[0]:+.2f} ({q[1]:+.2f} to {q[2]:+.2f})"


def tell(name, g):
    print(f"{name}\n  shared by two whales of one recording: {g['metres']:.0f} m of depth, {g['degrees']:.2f} degrees of misfit")
    print(f"  depth of one whale and misfit of the other: {text(g['depth_misfit'])}. The same with what a whale's own depth does to its echo taken out: {text(g['depth_misfit_own'])}, misfits then alike by {text(g['misfits_own'])}")


if __name__ == "__main__":
    P = {s: paths(h) for s, h in WATER.items()}
    print("What bent water does to a whale, against straight rays (bend 0.75, three quarters of the way to the sharp column of rays.py, against 0)")
    for site, depth in (("ble", (300, 450, 600)), ("sav", (250, 400, 550)), ("wil", (180, 240, 320))):
        for r in (1000, 2000, 3000):
            say = []
            for d in depth:
                _, z, m = seen(P[site], WATER[site], np.array([0.0, 0.75]), np.full(2, float(d)), np.full(2, float(r)))
                say.append(f"{d} m deep: {z[1] - z[0]:+.0f} m, echo {m[1] - m[0]:+.1f} deg" if np.isfinite(z[1]) else f"{d} m deep: no direct sound")
            print(f"  {site} {r} m away | " + " | ".join(say))
    for path in sys.argv[1:]:
        W, name = Bent(load(path), P), Path(path).stem
        print()
        tell(name, look(W))
        for lo, hi in ((0, 2000), (2000, 3000), (3000, 4000)):
            k = (W.r >= lo) & (W.r < hi)
            cut = np.quantile(W.z[k], [0, 0.25, 0.5, 0.75, 1])
            print(f"  misfit of whales {lo} to {hi} m away, by quarters of depth: " + ", ".join(f"{a:.0f}-{b:.0f} m {np.median(W.m[k & (W.z >= a) & (W.z <= b)]):+.1f}" for a, b in zip(cut, cut[1:])))
        for real, label in ((False, "depths of whales of other days"), (True, "each whale at its own depth")):
            got = [look(Bent(rows, P), 10) for rows in planted_rows(W, P, real, 1, 40, np.random.default_rng(1))]
            print(f"  planted, bent water, {label}: {np.median([g['metres'] for g in got]):.0f} m and {np.median([g['degrees'] for g in got]):.2f} degrees shared, depth and misfit {np.median([g['depth_misfit'][0] for g in got]):+.2f}, "
                  f"with the own depth taken out {np.median([g['depth_misfit_own'][0] for g in got]):+.2f}", flush=True)
