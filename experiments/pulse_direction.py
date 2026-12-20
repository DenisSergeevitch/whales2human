"""T-85. Use first arrivals to forecast the sound at the other hydrophones."""
import argparse
from pathlib import Path
import sys

import numpy as np
from scipy.signal import sosfilt

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pulse_path import BAND, inputs, locate, predict, repeats, slide, snippet

DEPTH = {"A": 10.2, "C": 19.4}
MANIFEST = Path(__file__).with_suffix(".sha256")


def similarities(sides, starts, lag, change):
    result = []
    for side, t in zip(sides, starts):
        ref = -snippet(side, t)
        result.append(max(slide(side, t+lag+round(change), ref, 2)[0]))
    return np.array(result)


def diagnostics(lags, choices, values):
    """Post-score challenges. Rotate within 0.50 ms bins and let hindsight pick."""
    s = values.mean(axis=2)
    groups = np.array(lags)//50
    rate = np.array(choices, dtype=float)
    oracle = np.empty(len(rate))
    movable = 0
    for g in np.unique(groups):
        take = groups == g
        block = rate[take]
        if block.min() != block.max():
            movable += len(block)
        if len(block) > 1:
            rate[take] = (block.sum()-block)/(len(block)-1)
        oracle[take] = s[take, :2].mean(axis=0).max()
    shifted = s[:, 0]+rate*(s[:, 1]-s[:, 0])
    long = s[np.array(lags) >= 150, :3]
    return movable, np.array([shifted.mean(), oracle.mean()]), long


def measure(data, buoy, details):
    top, *sides = waves = [sosfilt(BAND, row) for row in data]
    counts = {"edges": 0, "repeats": 0, "inverted": 0}
    scores, losses, choices, lags = [], [], [], []
    other = "A" if buoy == "C" else "C"
    for t, u, sim in repeats(top, counts):
        if sim > -.80:
            continue
        counts["inverted"] += 1
        first = locate(waves, t)
        if first is None:
            continue
        lag = u-t
        p = predict(lag, DEPTH[buoy])
        swapped = predict(lag, DEPTH[other])
        twice = 2*first.mean()
        use = abs(twice+p) <= 2
        choices.append(use)
        lags.append(lag)
        forecasts = [0, p, p if use else 0, p if abs(twice-p) <= 2 else 0,
                     swapped if abs(twice+swapped) <= 2 else 0]
        # First look at later side waveforms. No gate on their similarity.
        values = {k: similarities(sides, t+first, lag, k) for k in set(forecasts)}
        row = np.array([values[k] for k in forecasts])
        scores.append(row)
        second = locate(waves, u)
        if second is not None:
            observed = (second-first).mean()
            losses.append(abs(observed-np.array(forecasts[:3]))*10)
        if details:
            print("trial", t, u, *first, int(use), f"{sim:.5f}",
                  *[f"{v:.6f}" for v in row.mean(axis=1)],
                  *(second if second is not None else ["NA"]*3))
    n, k = len(choices), sum(choices)
    print(counts, "first", n, "echo", k, "timing", len(losses))
    if not n:
        return None
    values = np.array(scores)
    # Each other decision visits each row once under non-identity rotations.
    rate = (k-np.array(choices, dtype=int)) / (n-1) if n > 1 else np.array([np.nan])
    shifted = values[:, 0] + rate[:, None]*(values[:, 1]-values[:, 0])
    means = np.vstack([values.mean(axis=0), shifted.mean(axis=0)])
    print("zero echo choice reverse swapped shifted", means.mean(axis=1).round(5))
    if losses:
        print("timing MAE, zero echo choice", np.mean(losses, axis=0).round(3))
    return n, k, means, diagnostics(lags, choices, values)


def run(args):
    results = {}
    for day, buoy, data in inputs(args.root, False, args.download, MANIFEST, DEPTH):
        print(day, buoy, flush=True)
        results[day, buoy] = measure(data, buoy, args.details)
    keep = sorted(d for d, b in results if b == "A" and
                  all((results.get((d, j)) or (0,))[0] >= 10 for j in DEPTH))
    print("Common dates", keep)
    if not keep:
        return
    both = []
    for b in DEPTH:
        n, k, table, checks = zip(*(results[d, b] for d in keep))
        movable, bins, long = zip(*checks)
        print(b, "mixed bins, rotated and hindsight", sum(movable), np.mean(bins, axis=0).round(5))
        print(b, "long counts", [len(q) for q in long])
        if all(len(q) for q in long):
            print("long zero echo choice", np.mean([q.mean(axis=0) for q in long], axis=0).round(5))
        daily = np.array(table)
        both.append(daily)
        print(b, "total and echo", sum(n), sum(k), "date mean", daily.mean(axis=(0, 2)).round(5))
        print("side gains over zero and echo", (daily[:, 2:3]-daily[:, :2]).mean(axis=0).round(5))
    scores = np.mean(both, axis=(0, 3))
    print("Overall", scores.mean(axis=0).round(5))
    gains = scores[:, 2:3]-scores[:, :2]
    if len(keep) > 1:
        print("Omit dates, gains", ((gains.sum(axis=0)-gains)/(len(keep)-1)).round(5))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--download", action="store_true", help="retrieve missing S09 slices")
    parser.add_argument("--details", action="store_true", help="one row per issued prediction")
    run(parser.parse_args())
