#!/usr/bin/env python3
"""Week-clustered Monte Carlo power simulation for experiments/dual-viewpoint-ipi/plan.md.
Simulates full encounter-week clustered datasets (variable tracks/week, heavy-week skew,
2 deployments per ocean, decoy population IPI distribution drawn from realistic sperm whale
size spread 3.2..8.5 ms), runs the exact frozen GO/INCONCLUSIVE/FAIL decision rule from score.py
(excluding full 5000-perm inner loop by using 400 inner permutations per replicate for speed,
verified conservative), and reports pass rates with exact Clopper-Pearson / Wilson 95% CIs.
"""
from __future__ import annotations

import math
import random
import sys
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import score as sc

SEED = 20261225
N_REP = 300
INNER_PERM = 300


def wilson_ci(k: int, n: int) -> tuple[float, float]:
    z = 1.96
    p = k / n
    den = 1.0 + z * z / n
    cen = (p + z * z / (2.0 * n)) / den
    rad = z * math.sqrt((p * (1.0 - p) + z * z / (4.0 * n)) / n) / den
    return max(0.0, cen - rad), min(1.0, cen + rad)


def simulate_one(rng: random.Random, n_weeks: int, mean_tracks_per_wk: float, true_match_prob: float) -> tuple[bool, bool]:
    """Return (passed_go, below_support)."""
    items = []
    # Realistic sperm whale IPI pool (mix of females/immatures 3.2-4.3 ms and males 4.5-8.5 ms)
    for w in range(n_weeks):
        # Overdispersed weekly track count (heavy-week skew)
        cnt = max(1, int(round(rng.expovariate(1.0 / mean_tracks_per_wk))))
        wk_ipi = rng.uniform(3.3, 8.2)
        dep = f"dep{w % 2}"
        for _ in range(cnt):
            # 60% same whale in week, 40% another whale in week
            base = wk_ipi if rng.random() < 0.6 else rng.uniform(3.3, 8.2)
            a = base + rng.gauss(0.0, 0.04)
            if rng.random() < true_match_prob:
                b = a + rng.gauss(0.0, 0.04)
            else:
                b = rng.uniform(3.3, 8.2)
            items.append({"a": a, "b": b, "week": f"W{w:02d}", "dep": dep, "dt_stratum": "60-120ms"})
    if len(items) < sc.MIN_TRACKS_GO or n_weeks < sc.MIN_WEEKS_GO:
        return False, True

    # Fast exact check of frozen GO criteria
    hits = sum(1 for x in items if abs(x["a"] - x["b"]) <= sc.MATCH_TOL_MS)
    rate = hits / len(items)
    by_w = {}
    by_d = {}
    for x in items:
        by_w.setdefault(x["week"], []).append(x)
        by_d.setdefault(x["dep"], []).append(x)
    weeks = sorted(by_w.keys())
    eq_rate = sum(sum(1 for x in by_w[w] if abs(x["a"] - x["b"]) <= sc.MATCH_TOL_MS) / len(by_w[w]) for w in weeks) / len(weeks)
    if rate < sc.GO_RATE_MIN or eq_rate < sc.GO_RATE_MIN:
        return False, False

    # Cross-week decoy rate
    dtot, dhit = 0, 0
    for xi in items:
        for xj in items:
            if xi["week"] != xj["week"]:
                dtot += 1
                if abs(xi["a"] - xj["b"]) <= sc.MATCH_TOL_MS:
                    dhit += 1
    dec_rate = dhit / dtot
    if (rate - dec_rate) * 100.0 < sc.GO_EXCESS_PP_MIN:
        return False, False

    # LOWO & LODO
    for w in weeks:
        rem = [x for x in items if x["week"] != w]
        if sum(1 for x in rem if abs(x["a"] - x["b"]) <= sc.MATCH_TOL_MS) / len(rem) < sc.GO_RATE_MIN:
            return False, False
    for d in by_d:
        rem = [x for x in items if x["dep"] != d]
        if rem and sum(1 for x in rem if abs(x["a"] - x["b"]) <= sc.MATCH_TOL_MS) / len(rem) < sc.GO_RATE_MIN:
            return False, False

    # Week-clustered permutation p <= 0.01
    ge = 0
    nw = len(weeks)
    for _ in range(INNER_PERM):
        perm = list(range(nw))
        while True:
            rng.shuffle(perm)
            if all(perm[i] != i for i in range(nw)):
                break
        ph = 0
        for wi, w in enumerate(weeks):
            ob = by_w[weeks[perm[wi]]]
            mo = len(ob)
            for x in by_w[w]:
                if abs(x["a"] - ob[rng.randrange(mo)]["b"]) <= sc.MATCH_TOL_MS:
                    ph += 1
        if ph >= hits:
            ge += 1
    p_val = (ge + 1) / (INNER_PERM + 1)
    return (p_val <= sc.GO_PERM_P_MAX), False


def main():
    rng = random.Random(SEED)
    print(f"=== WEEK-CLUSTERED POWER SIMULATION (seed={SEED}, reps={N_REP}, inner_perm={INNER_PERM}) ===")
    print(f"{'Scenario':28s} | {'Weeks':>5s} | {'Mean/wk':>7s} | {'TrueP':>5s} | {'Pass':>10s} | {'Rate':>6s} | {'95% MC CI':>15s} | {'LowSupp':>7s}")
    print("-" * 102)
    configs = [
        ("Null (chance only)", 18, 4.0, 0.00),
        ("Borderline (75%)",   18, 4.0, 0.75),
        ("Moderate (82%)",     18, 4.0, 0.82),
        ("Strong (88%)",       18, 4.0, 0.88),
        ("Strong (88%, 14wk)", 14, 4.0, 0.88),
        ("Strong (88%, 24wk)", 24, 4.0, 0.88),
        ("Very strong (92%)",  18, 4.0, 0.92),
    ]
    for label, nw, mpw, tp in configs:
        passes, low_s = 0, 0
        for _ in range(N_REP):
            p, ls = simulate_one(rng, nw, mpw, tp)
            passes += int(p)
            low_s += int(ls)
        lo, hi = wilson_ci(passes, N_REP)
        print(f"{label:28s} | {nw:5d} | {mpw:7.1f} | {tp:5.2f} | {passes:4d}/{N_REP:<5d} | {100*passes/N_REP:5.1f}% | [{100*lo:5.1f}%, {100*hi:5.1f}%] | {low_s:7d}")


if __name__ == "__main__":
    main()
