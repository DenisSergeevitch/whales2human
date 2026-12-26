#!/usr/bin/env python3
"""POST HOC (written after the frozen run of ornament_echo.py abstained).

What the 2 echoes in 46 ornamented cues can and cannot exclude:
1. date-stratified expectation and the exact chance of >= observed echoes when
   the cue labels are shuffled within each date (product of hypergeometrics);
2. a one-sided 95% upper bound on the share of ornamented cues followed by an
   ornamented target (Clopper-Pearson; treats cues as independent, which the
   clustering on 2 March 2015 does not justify, so it is optimistic);
3. how often the plan's abstain gate (>= 5 echoes) would have been reached if a
   share q of ornamented cues were answered by an ornament on top of the
   observed targets (planted on the real units, 2,000 draws per q).
Reuses build_units from the frozen scorer; nothing in it is changed.
"""
import argparse
import os
import sys
from collections import defaultdict

import numpy as np
from scipy.stats import beta, hypergeom

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ornament_echo as oe  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dialogues", required=True)
    ap.add_argument("--ornaments", required=True)
    a = ap.parse_args()
    labels = oe.load_labels(a.ornaments)
    units, _ = oe.build_units(oe.load_rows(a.dialogues, labels))

    for name, us, cue in (("primary", units, "x"),
                          ("mirror heard", [u for u in units if u["f"] is not None], "x"),
                          ("mirror unheard", [u for u in units if u["f"] is not None], "f")):
        by = defaultdict(list)
        for u in us:
            by[u["date"]].append(u)
        dist = np.array([1.0])
        exp = obs = 0
        for d, g in by.items():
            n, K, m = len(g), sum(u["y"] for u in g), sum(u[cue] for u in g)
            obs += sum(u["y"] * u[cue] for u in g)
            exp += m * K / n
            pmf = hypergeom(n, K, m).pmf(np.arange(min(K, m) + 1))
            dist = np.convolve(dist, pmf)
        p_ge = dist[obs:].sum()
        print(f"{name}: echoes {obs}, date-stratified expectation {exp:.2f}, "
              f"P(>= {obs} | within-date shuffle) = {p_ge:.3f}")

    ncue = sum(u["x"] for u in units)
    both = sum(u["x"] * u["y"] for u in units)
    up = beta.ppf(0.95, both + 1, ncue - both)
    base = sum(u["y"] for u in units if not u["x"]) / sum(1 for u in units if not u["x"])
    print(f"echo share after an ornamented cue {both}/{ncue} = {both / ncue:.3f}; "
          f"one-sided 95% upper bound {up:.3f}; share after other cues {base:.3f}")

    rng = np.random.default_rng(2512)
    cue_idx = [k for k, u in enumerate(units) if u["x"]]
    y0 = np.array([units[k]["y"] for k in cue_idx])
    for q in (0.05, 0.10, 0.15, 0.20, 0.30):
        hits = 0
        for _ in range(2000):
            y = np.maximum(y0, rng.random(len(cue_idx)) < q)
            hits += y.sum() >= 5
        print(f"planted echo share q = {q:.2f}: abstain gate (>= 5 echoes) reached in {hits / 2000:.3f} of draws")


if __name__ == "__main__":
    main()
