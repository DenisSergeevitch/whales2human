"""Win counts of useless cues on seven dates. See seven-date-null-plan.md.

python -I experiments/seven_date_null.py PATH/sperm-whale-dialogues.csv [--draws 1000] [--jobs 8]
Needs NumPy. Imports the 19 published screen scripts unchanged. Writes nothing.
"""
import os
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import argparse
import importlib.util
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from math import comb
from pathlib import Path

import numpy as np

# script -> PR and its published corrected win count (2026-12-22)
SCREENS = dict(change_following=(250, 5), cross_transition=(252, 4), ending_following=(253, 5),
               fast_invites=(254, 5), floor_holding=(255, 4), interrupted_yields=(256, 5),
               matched_repeats=(257, 5), opener_invites=(258, 1), opening_pause_invites=(259, 4),
               quick_answer_quick_return=(260, 4), rare_answers_rare=(261, 6), rare_invites=(262, 2),
               regular_invites=(263, 1), regularity_following=(264, 5), speedup_invites=(265, 4),
               stereotyped_run=(267, 2), switch_contagion=(268, 1), tempo_following=(269, 7),
               long_coda_long_pause=(274, 5))
CONTROLS = ("shuffle", "rotate")
COIN = 29 / 128


def run(job):
    name, path, draws = job
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(name + ".py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    recs = m.read(Path(path))
    freq = m.frequencies(recs)
    dev = m.collect(recs, m.DEV, freq, Counter())
    fs = m.folds(m.views_of(recs, freq, dev))

    def gains(order=None):
        return np.array([b - a for b, a, _, _ in m.lodo(fs, order).values()])
    real = gains()
    rng = np.random.default_rng(1597 + SCREENS[name][0])
    null = {c: np.array([gains(getattr(m, c)(dev, rng)) for _ in range(draws)]) for c in CONTROLS}
    return name, len(dev), real, null


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv")
    ap.add_argument("--draws", type=int, default=1000)
    ap.add_argument("--jobs", type=int, default=8)
    a = ap.parse_args()
    with ProcessPoolExecutor(a.jobs) as pool:
        out = list(pool.map(run, [(n, a.csv, a.draws) for n in SCREENS]))
    bad = [n for n, _, real, _ in out if len(real) != 7 or (real > 0).sum() != SCREENS[n][1]]
    if bad:
        raise SystemExit(f"Published win counts not reproduced: {bad}")
    print(f"{len(out)} published win counts reproduced, {a.draws} draws per control")
    print("PR   cases real  shuffle>=5 mean  rotate>=5 mean")
    for n, cases, real, null in out:
        w = [(null[c] > 0).sum(1) for c in CONTROLS]
        print(f"{SCREENS[n][0]:4} {cases:5} {(real > 0).sum():4}  "
              + "  ".join(f"{(x >= 5).mean():9.1%} {x.mean():4.2f}" for x in w))
    observed = sum((real > 0).sum() >= 5 for _, _, real, _ in out)
    for c in CONTROLS:
        wins = np.array([(null[c] > 0).sum(1) for *_, null in out])
        mean_gain = np.array([null[c].mean(2) if null[c].ndim == 3 else null[c].mean(1) for *_, null in out])
        rate = (wins >= 5).mean(1)
        pick = np.random.default_rng(7).integers(len(rate), size=(10_000, len(rate)))
        lo, hi = np.quantile(rate[pick].mean(1), [.025, .975])
        print(f"\n{c}: at least five wins {rate.mean():.1%}, screen interval {lo:.1%} to {hi:.1%},"
              f" range {rate.min():.1%} to {rate.max():.1%}, coin {COIN:.1%}")
        print("  wins        " + " ".join(f"{k:6}" for k in range(8)))
        print("  useless cue " + " ".join(f"{(wins == k).mean():6.1%}" for k in range(8)))
        print("  coin        " + " ".join(f"{comb(7, k) / 128:6.1%}" for k in range(8)))
        for label, f in (("average", np.mean), ("worst screen", np.max)):
            tail = {k: float(f((wins >= k).mean(1))) for k in range(5, 8)}
            print(f"  {label}: " + ", ".join(f">={k} {v:.1%}" for k, v in tail.items())
                  + f"; lowest count at 5%: {next((k for k, v in tail.items() if v <= .05), 'none')}")
        both = ((wins >= 5) & (mean_gain > 0)).mean(1)
        print(f"  five wins and positive average gain: {both.mean():.1%}, worst screen {both.max():.1%}")
        total = np.zeros(1)
        for r in rate:
            total = np.convolve(total if total.any() else [1.0], [1 - r, r])
        print(f"  real screens at five or more {observed}/{len(out)}, expected {rate.sum():.2f},"
              f" tail if independent {total[observed:].sum():.3f}")
        if c == "shuffle":
            print("  verdict on the coin:", "too lenient" if lo > COIN else "too strict" if hi < COIN else "not distinguished")


if __name__ == "__main__":
    main()
