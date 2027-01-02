"""Recompute S07 forecast and peak eligibility by a separate numerical route."""

import argparse
from collections import Counter, defaultdict
from pathlib import Path
import sys

import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from ringdown import ARMS, Outcome, evaluate, inventory


def direct_predict(channel, start, end, weights):
    history = list(channel[start - 8:start][::-1])
    forecasts = []
    for _ in range(start, end):
        next_sample = sum(a * b for a, b in zip(history, weights))
        forecasts.append(next_sample)
        history = [next_sample, *history[:-1]]
    return np.array(forecasts)


def recalculate(x, noise, clipped):
    if clipped:
        return Outcome("clipped")
    models = []
    for signal in x.T:
        columns = np.array([signal[20 - offset:84 - offset] for offset in range(1, 9)])
        penalty_scale = np.sqrt(np.sum(columns**2) * 1e-4 / 8)
        if penalty_scale == 0:
            return Outcome("unstable")
        weights = np.linalg.lstsq(
            np.vstack((columns.T, penalty_scale * np.identity(8))),
            np.r_[signal[20:84], np.zeros(8)], rcond=None
        )[0]
        system = np.eye(8, k=-1)
        system[0] = weights
        if np.max(np.abs(np.linalg.eigvals(system))) >= 1:
            return Outcome("unstable")
        models.append(weights)

    for signal, background, weights in zip(x.T, noise, models):
        early = signal[84:120]
        before = direct_predict(signal, 84, 120, weights)
        if np.mean(early**2) < (2 * background)**2 or np.sum((early - before)**2) > 0.85 * np.sum(early**2):
            return Outcome("validation")

    power = np.lib.stride_tricks.sliding_window_view(x[130:975]**2, 29, axis=0).mean(axis=-1)
    joint = np.min(power / noise**2, axis=1)
    center = 144 + int(joint.argmax())
    if joint[center - 144] < 25:
        return Outcome("weak_late")
    for signal, weights in zip(x.T, models):
        prediction = direct_predict(signal, 120, 977, weights)
        target = signal[center - 14:center + 15]
        squared = np.sum(target**2)
        for displacement in range(-2, 3):
            start = center - 14 - 120 + displacement
            future = prediction[start:start + 29]
            for multiplier in (0.5, 1.0, 2.0):
                if np.sum((target - multiplier * future)**2) < 0.80 * squared:
                    return Outcome("eligible", center)
    return Outcome("eligible", center, True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wav_dir", type=Path)
    files, components = inventory(parser.parse_args().wav_dir)
    for reverse in (False, True):
        rows, tally = evaluate(files, components, recalculate, reverse)
        print("swapped", reverse, "anchor gates", dict(tally))
        arm_rates = []
        for i, name in enumerate(ARMS):
            hits_by_group = defaultdict(Counter)
            gates = Counter()
            eligible_groups = set()
            found = 0
            for key, arms in rows.items():
                arm = arms[i]
                group = key[2]
                hits_by_group[group]["anchors"] += 1
                hits_by_group[group]["flags"] += int(arm.flag)
                if arm.state == "eligible":
                    eligible_groups.add(group)
                found += int(arm.recovered)
                gates[arm.state] += 1
            flags = sum(group["flags"] for group in hits_by_group.values())
            rate = sum(group["flags"] / group["anchors"] for group in hits_by_group.values()) / len(hits_by_group)
            arm_rates.append(rate)
            print(name, dict(sorted(gates.items())), len(eligible_groups), flags, rate,
                  found if i >= 3 else "")
        print("difference", arm_rates[0] - max(arm_rates[1:3]))


if __name__ == "__main__":
    main()
