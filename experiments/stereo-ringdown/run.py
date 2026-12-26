"""Score the frozen S07 passive-decay test and its paired controls."""

import argparse
from collections import Counter, defaultdict
from pathlib import Path
import sys

import numpy as np
from scipy.signal import lfiltic, lfilter

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from ringdown import ARMS, Outcome, evaluate, inventory, rms


def forecast(channel, noise):
    design = np.lib.stride_tricks.sliding_window_view(channel[12:83], 8)[:, ::-1]
    gram = design.T @ design
    penalty = 1e-4 * np.trace(gram) / 8
    if penalty == 0:
        return "unstable", None
    coeff = np.linalg.solve(gram + np.eye(8) * penalty, design.T @ channel[20:84])
    if max(abs(np.roots(np.r_[1, -coeff]))) >= 1:
        return "unstable", None

    polynomial = np.r_[1, -coeff]

    def project(start, stop):
        state = lfiltic([1], polynomial, channel[start - 8:start][::-1])
        return lfilter([1], polynomial, np.zeros(stop - start), zi=state)[0]

    validation = channel[84:120]
    if rms(validation) < 2 * noise or np.sum((validation - project(84, 120))**2) > 0.85 * (validation @ validation):
        return "validation", None
    return "ok", project(120, 977)


def score(samples, noise, clipped):
    if clipped:
        return Outcome("clipped")
    fitted = [forecast(samples[:, i], noise[i]) for i in range(2)]
    states = [state for state, _ in fitted]
    for failure in ("unstable", "validation"):
        if failure in states:
            return Outcome(failure)

    energy = np.cumsum(np.vstack((np.zeros((1, 2)), samples[:977]**2)), axis=0)
    powers = (energy[159:976] - energy[130:947]) / 29
    stereo = np.min(np.sqrt(np.maximum(0, powers)) / noise, axis=1)
    center = 144 + int(stereo.argmax())
    if stereo[center - 144] < 5:
        return Outcome("weak_late")
    flags = []
    for i, (_, predicted) in enumerate(fitted):
        observed = samples[center - 14:center + 15, i]
        min_error = min(
            np.sum((observed - gain * predicted[center - 134 + shift:center - 105 + shift])**2)
            for shift in range(-2, 3) for gain in (0.5, 1, 2)
        )
        flags.append(min_error >= 0.80 * (observed @ observed))
    return Outcome("eligible", center, all(flags))


def rates(rows, predicate, eligible=lambda arm: True):
    components = defaultdict(list)
    for group, arm in rows:
        if eligible(arm):
            components[group].append(predicate(arm))
    if not components:
        return float("nan")
    return float(np.mean([np.mean(items) for items in components.values()]))


def difference(array):
    means = array.mean(axis=-2)
    return means[..., 0] - np.maximum(means[..., 1], means[..., 2])


def summarize(rows):
    grouped = defaultdict(list)
    for key, arms in rows.items():
        grouped[key[2]].append([arm.flag for arm in arms[:3]])
    counts = sorted((len(group), number) for number, group in grouped.items())
    matrix = np.array([np.mean(grouped[number], axis=0) for number in sorted(grouped)])
    rng = np.random.Generator(np.random.PCG64(56))
    bootstrap = matrix[rng.integers(len(matrix), size=(2000, len(matrix)))]
    estimates = [difference(np.delete(matrix, i, axis=0)) for i in range(len(matrix))]
    biggest = [value for value, size in zip(estimates, (len(grouped[n]) for n in sorted(grouped))) if size == counts[-1][0]]
    print("components and largest size", len(matrix), counts[-1][0])
    for index, name in enumerate(ARMS):
        arms = [(key[2], result[index]) for key, result in rows.items()]
        gates = Counter(arm.state for _, arm in arms)
        component_count = len({group for group, arm in arms if arm.state == "eligible"})
        flags = sum(arm.flag for _, arm in arms)
        print(name, dict(sorted(gates.items())), "eligible components", component_count, "flags", flags)
        print("   per-anchor", rates(arms, lambda arm: arm.flag),
              "eligible-only", rates(arms, lambda arm: arm.flag, lambda arm: arm.state == "eligible"))
        if index >= 3:
            print("   plant hits and validation denominator", sum(arm.recovered for _, arm in arms),
                  sum(arm.early for _, arm in arms), "equal-component recovery",
                  rates(arms, lambda arm: arm.recovered, lambda arm: arm.early))
    print("flag difference", difference(matrix), "95% component interval",
          np.quantile(difference(bootstrap), [0.025, 0.975]).tolist(),
          "component omission", [min(estimates), max(estimates)], "omit largest", biggest)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wav_dir", type=Path)
    parser.add_argument("--details", action="store_true", help="locators and misses for private review")
    options = parser.parse_args()
    files, groups = inventory(options.wav_dir)
    print("archive components", len(set(groups.values())))
    for swapped in (False, True):
        rows, tally = evaluate(files, groups, score, swapped)
        print("swapped", swapped, "anchor gates", dict(tally))
        summarize(rows)
        if options.details:
            for key, results in rows.items():
                print(key, results)


if __name__ == "__main__":
    main()
