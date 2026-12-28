#!/usr/bin/env python3
"""Attempts to fool heard.py before the score. No two whales of one recording are compared.

  attack.py FOLDER echo    every fourth whale gets a ghost, as an echo off a slope would make it: its own clicks 0.02 to 1.5 s earlier or later, the lag drifting by up to 6 ms/s, a third of them lost, 40 degrees to the side
  attack.py FOLDER far     pushes of 2.2 ms while our distances are off by 30% instead of 15%
  attack.py FOLDER pace    whales of different days with like beats
  attack.py FOLDER fade    how the squared push of whales of different days changes with the slide, with like beats and without
  attack.py FOLDER chance  every recording at one and the same slide, against sets with random slides: is the SD by chance right?

--sets N, --seed S. FOLDER is the one of heard.py fetch.
"""
import argparse, pathlib, sys
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import heard as h


def ghost(B, rng):
    t = B.raw; lag, drift = rng.uniform(.02, 1.5) * rng.choice((-1, 1)), rng.uniform(-6, 6) / 1000; g = np.sort(t + lag + drift * (t - t[0]) + rng.normal(0, .001, len(t)))[rng.random(len(t)) > 1 / 3]
    A = h.Whale.__new__(h.Whale); A.raw, A.age, A.bearing, A.at = g, B.age, {m: b + np.radians(40) for m, b in B.bearing.items()}, {}
    for m, p in B.at.items(): r = 1.05 * np.hypot(p[0], p[1]); A.at[m] = np.array([r * np.cos(A.bearing[m]), r * np.sin(A.bearing[m]), p[2]])
    k, n = h.follow(g); A.set(g[k], n); return A


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument("folder"); p.add_argument("what", choices=("echo", "far", "pace", "fade", "chance")); p.add_argument("--sets", type=int, default=4); p.add_argument("--seed", type=int, default=1); a = p.parse_args()
    R = h.load(a.folder); rho = h.hang(R); fade = np.zeros((2, 2, len(h.SLIDES))); print("test", "set", "estimate_ms2", "sd_by_chance", "p", "pair_minutes", "share_of_weight", sep="\t") if a.what in ("far", "pace") else None
    for s in range(a.sets):
        rng = np.random.default_rng([a.seed, s]); show = lambda name, rows, share: print(name, s + 1, *(f"{x:.3f}" for x in h.total(rows, rng)[:3]), len(rows), f"{share:.4f}", sep="\t", flush=True)
        if a.what == "echo":
            rows, tried = [], 0
            for i, (name, _, W) in enumerate(R):
                for n, B in W.items():
                    if rng.random() > .25 or not B.minutes: continue
                    A = ghost(B, rng); tried += len(h.together(A, B)) + len(h.together(B, A)); rows += [(i, n, -1, *r) for r in h.pair(A, B, rho[name])] + [(i, -1, n, *r) for r in h.pair(B, A, rho[name])]
            print(f"set {s + 1}: {len(rows)} of {tried} pair-minutes with a ghost got through; sum of their scores {sum(r[5][0] for r in rows):.1f}, of their weights {sum(r[6][0] for r in rows):.1f}", flush=True)
        if a.what == "far": h.WRONG = .3; show("2.2 ms from every whale, distances off by 30%", h.table(R, h.strangers(R, rng), 2.06, "all", False, rng), 1)
        if a.what == "pace": rows = h.table(R, h.strangers(R, rng)); like = [r for r in rows if r[7] < np.log(h.ALIKE)]; show("like beats", like, sum(r[6][0] for r in like) / sum(r[6][0] for r in rows))
        if a.what == "fade":
            for r in h.table(R, h.strangers(R, rng)): fade[int(not r[7] < np.log(h.ALIKE))] += np.nan_to_num(np.stack([r[5], r[6]]))
        if a.what == "chance":
            rows = h.table(R, h.strangers(R, rng)); rec = np.unique([r[0] for r in rows], return_inverse=True)[1]; x, w = (np.zeros((rec.max() + 1, len(h.SLIDES))) for _ in range(2))
            np.add.at(x, rec, np.nan_to_num(np.stack([r[5] for r in rows]))); np.add.at(w, rec, np.nan_to_num(np.stack([r[6] for r in rows]))); pick = rng.integers(0, len(h.SLIDES), (4000, len(x))); i = np.arange(len(x)); luck = x[i, pick].sum(1) / w[i, pick].sum(1)
            z = (x.sum(0) / w.sum(0) - luck.mean()) / luck.std(); print(f"set {s + 1}: 46 slides in SD by chance, mean {z[1:].mean():+.2f}, SD {z[1:].std():.2f}, above 1.645 {(z[1:] > 1.645).mean():.3f}; the moment without a slide {z[0]:+.2f}; sum of weights {w[:, 0].sum():.1f}", flush=True)
    if a.what == "fade":
        for lo, hi in ((0, 0), (5, 10), (12.5, 30), (32.5, 60)): k = (np.abs(h.SLIDES) >= lo) & (np.abs(h.SLIDES) <= hi); print(f"slides of {lo} to {hi} s: squared push {fade[0, 0, k].sum() / fade[0, 1, k].sum():+.2f} ms2 with like beats, {fade[1, 0, k].sum() / fade[1, 1, k].sum():+.2f} without")


if __name__ == "__main__": main()
