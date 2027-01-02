"""Compare four training and late reads on whole and split artificial pulses."""

from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "readout-stages"))
import stages
from stages import base, readout

# Index of the listed arm. Its unrelated control follows it. All share noise at zero.
ARMS = {"split": 5, "whole": 1, "lower": 3, "matched": 7}
WHOLE_H = {10: [[8.41471, 13.11849], [7.84505, 11.68620]],
           12.5: [[9.50521, 14.42057], [9.27734, 12.25586]]}


def pulse_levels(times, rate):
    sites, u = readout.parent.locations(times, rate)
    left, right = .5 * (1 - u), .5 * u
    energy = left**2 + right**2
    matched = np.sqrt(energy)
    np.testing.assert_allclose(matched**2, energy, rtol=0, atol=1e-15)
    stats = {"split": (energy.mean(), np.maximum(left, right).mean()),
             "matched": ((matched**2).mean(), matched.mean())}
    for name, amp in zip(("whole", "lower"), readout.parent.LEVELS, strict=True):
        stats[name] = (amp**2, amp)
    return sites, matched, np.array([stats[name] for name in ARMS])


def records(rep, rate, listed):
    original = readout.records(rep, rate)
    noise = next(original)
    schedules = listed, base.schedule(rep, 1)
    levels = [pulse_levels(times, rate) for times in schedules]
    split = [base.plant(noise, times, rate) for times in schedules]
    matched = [readout.parent.plant(noise, sites, amp) for sites, amp, _ in levels]
    return [noise, *original, *split, *matched], levels[0][2]


def simulate(rate):
    runs, stats = [], []
    for rep in range(base.REPEATS):
        early, late = base.schedule(rep, 0)
        raw, summary = records(rep, rate, (early, late))
        stats.append(summary)
        trains, tests, _ = readout.indices(early, late, rate)
        # Form the reversal and both 17 second backgrounds before rounding.
        inputs = rate, early, late, trains[0], tests[:, :, :2]
        scores = np.stack([[stages.grid(d, *inputs) for d in readout.operators(record)]
                           for record in raw])
        runs.append(np.moveaxis(scores, 2, 0))
    # run, method, arm, operator, fit, test, block, start, alternative
    out = np.stack(runs)
    if not np.isfinite(out).all():
        raise ValueError("nonfinite projection")
    return out, np.mean(stats, axis=0)


def measures(counts):
    center = counts[..., 0, 0]
    shifted = counts[..., 1:, 0].mean(axis=-1)
    return {"D": center - shifted, "E": base.lead(counts.swapaxes(-1, -2)),
            "center": center, "shifted": shifted}


def gap(values):
    return values[:, 2] - values[:, 1]  # LN minus NL in credit counts


def replay(rate, votes):
    # Only LL was observed for split pulses in #4653.
    ll = votes[:, 0, [0, 5, 6]]
    m, d = base.summarize(ll)
    np.testing.assert_allclose(100 * d[:, 1].mean(axis=0), readout.parent.PARENT_D[rate],
                               rtol=0, atol=1e-5)
    if (ll == .5).any() or any(base.decide(m[:, :, j], d[:, :, j]) != ("yes", "yes")
                               for j in range(2)):
        raise ValueError("split LL differs from #4653")
    if (votes[:, :, :5] == .5).any():
        raise ValueError("unexpected #4682 tie")
    stages.check_endpoints(rate, votes[:, :, :5])
    n = votes.shape[-2] * votes.shape[-1]
    for i, expected in zip((1, 3), WHOLE_H[rate], strict=True):
        h = gap(base.lead(votes[:, :, i].sum(axis=(-2, -1))))
        np.testing.assert_allclose(100 * h.mean(axis=0) / n, expected, rtol=0, atol=1e-5)
        for k, name in enumerate(stages.METHODS):
            m, d = base.summarize(votes[:, k, [0, i, i + 1]])
            for j in range(2):
                miss = rate == 12.5 and name == "LN" and j == 0
                if base.decide(m[:, :, j], d[:, :, j]) != ("yes", "no" if miss else "yes"):
                    raise ValueError("whole pulse verdict differs from #4682")


def placement(interval, neutral):
    if not neutral:
        return "inconclusive"
    if interval[2] < 0:
        return "smaller"
    if interval[1] > 0:
        return "larger"
    return "unresolved"


def compare(votes):
    n = votes.shape[-2] * votes.shape[-1]
    counts = votes.sum(axis=(-2, -1))
    scores = measures(counts)
    neutral = {name: all(base.neutral(p) for arm in (0, i + 1)
                         for p in counts[:, :, arm].mean(axis=0) / n)
               for name, i in ARMS.items()}
    split = ARMS["split"]
    for name, i in ARMS.items():
        if name == "split":
            continue
        print("split minus", name)
        for metric, values in scores.items():
            diff = values[:, :, split] - values[:, :, i]
            ci = base.interval(gap(diff) / n)
            print(metric, "H", stages.points(ci))
            if metric == "D":
                print("gap", placement(ci, neutral["split"] and neutral[name]))
                for k, method in enumerate(stages.METHODS):
                    print("D", method, stages.points(base.interval(diff[:, k] / n)))


def run():
    results = {}
    for rate in readout.parent.RATES:
        scores, stats = simulate(rate)
        votes = base.credit(scores)
        replay(rate, votes)
        results[rate] = votes, stats
    print("#4653 LL and #4682 whole pulses checked. LL NL LN NN, training first.")
    print("Matrices in percent, row order, fit and test 0 -1 +1. Contrasts in points, mean and 95% interval.")
    for rate, (votes, stats) in results.items():
        for name, (energy, peak) in zip(ARMS, stats, strict=True):
            print("Hz", rate, name, "listed mean energy and peak", f"{energy:.8f}", f"{peak:.8f}")
        for j, op in enumerate(("D2", "I")):
            for name, i in ARMS.items():
                print("Hz", rate, op, name)
                stages.report(votes[:, :, [0, i, i + 1], j])
            print("Hz", rate, op, "paired placements")
            compare(votes[:, :, :, j])


if __name__ == "__main__":
    run()
