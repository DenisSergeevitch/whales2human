"""Post hoc control: change only the interval used as the phase denominator."""
import argparse
import csv
import sys
from copy import copy
from pathlib import Path
from runpy import run_path

import numpy as np

run = run_path(str(Path(__file__).with_name("run.py")))


def periods(a):
    """Use the preceding seven completed lengths. NaN separates tracked runs."""
    out = a.beat.copy()
    if len(out) > 7:
        history = np.lib.stride_tricks.sliding_window_view(a.beat[:-1], 7)
        ok = np.isfinite(history).all(axis=1) & np.isfinite(out[7:])
        out[7:] = np.where(ok, np.median(history, axis=1), out[7:])
    return out


def generator(h, prior):
    """All-neighbour, one-interval branch of heard.pushed with a separate divisor."""
    def position(track, m, error, course, s):
        scale = 1 + h.WRONG * error
        drift = h.DRIFT * (60 * track.age[m] + s)
        return (track.at[m] * np.array([scale, scale, 1])
                + drift * np.array([np.cos(course), np.sin(course), 0]))

    def push(b, others, size, who, lasting, rng):
        if who != "all" or lasting:
            raise ValueError("This control covers one interval from every neighbour")
        eb, wb = rng.normal(), rng.uniform(0, 2 * np.pi)
        sources = []
        for a in others:
            ea, wa, angle = rng.normal(), rng.uniform(0, 2 * np.pi), rng.uniform(0, 2 * np.pi)
            delays = {}
            for m in a.at.keys() & b.at.keys():
                first, last = (h.way(position(a, m, ea, wa, s), position(b, m, eb, wb, s))[1]
                               for s in (-30, 30))
                delays[m] = first, (last - first) / 60
            sources.append((a, prior.get(a, a.beat), delays, angle))
        changed = b.t.copy()
        movement = 0.
        for k, t in enumerate(b.t):
            m = int(t // 60)
            changed[k] = t + movement
            effects = []
            for a, divisor, delays, angle in sources:
                if m not in delays:
                    continue
                start, drift = delays[m]
                u = changed[k] - start - drift * (t - 60 * m)
                j = int(np.searchsorted(a.beats, u, "right")) - 1
                if j >= 0 and u - a.beats[j] < a.beat[j]:
                    effects.append(np.cos(2 * np.pi * (u - a.beats[j]) / divisor[j] - angle))
            movement += size / 1000 * sum(effects)
        return changed
    return push


def check(h, sample):
    """Demand identical B times throughout one donor draw when the change is off."""
    rng = np.random.default_rng(351400)
    donors = h.strangers(sample, rng)
    reference = generator(h, {})
    twin = np.random.default_rng()
    twin.bit_generator.state = rng.bit_generator.state
    count = 0
    for (_, _, tracks), sources in zip(sample, donors):
        for b in tracks.values():
            if not sources or not b.minutes:
                continue
            args = b, list(sources.values()), 2.06, "all", False
            np.testing.assert_array_equal(h.pushed(*args, rng), reference(*args, twin))
            count += 1
    print("identical displaced tracks with replacement off:", count, file=sys.stderr, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--seed", type=int, default=351400)
    parser.add_argument("--last", type=int)
    args = parser.parse_args()
    h, sample = run["inputs"](args.folder)
    check(h, sample)
    rho = h.hang(sample)
    alternate = copy(h)
    alternate.pushed = generator(h, {a: periods(a) for _, _, w in sample for a in w.values()})
    out = csv.writer(sys.stdout, lineterminator="\n")
    keys = ["minutes", "estimate", "sd", "p", "limit"]
    out.writerow(["seed", "clock", "ms", "heaviest", *keys, *["omit_" + k for k in keys]])
    for seed in range(args.seed, (args.last or args.seed) + 1):
        rng = np.random.default_rng(seed)
        donors = h.strangers(sample, rng)
        scores = run["plant"](alternate, sample, donors, rho, {}, 2.06, rng)
        sets, top = h.views(sample, scores)
        slides = np.random.default_rng(seed + 1000000)
        whole = run["result"](h, scores, slides)
        minus = run["result"](h, sets["all, without the heaviest encounter"], slides)
        out.writerow([seed, "divisor", 2.2, top, *whole, *minus])
        sys.stdout.flush()


if __name__ == "__main__":
    main()
