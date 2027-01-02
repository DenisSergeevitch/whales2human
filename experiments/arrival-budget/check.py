"""T-3695. From the repository root: python3 -I experiments/arrival-budget/check.py"""
from collections import defaultdict
from hashlib import sha256
from math import comb, sqrt
from pathlib import Path
import re

import numpy as np

PANELS, BATCH, DAYS = 4096, 32, (32, 512, 2048)
SOURCE = Path(__file__).resolve().parents[1] / "listing-share" / "output.txt"
DIGEST = "d82e9ea638a151a09c53a6ec387319cbea16251a1ed428983710dab0cf96e75e"


def margins():
    data = SOURCE.read_bytes()
    if sha256(data).hexdigest() != DIGEST:
        raise ValueError("Need corrected T-1653 output")
    pattern = r"^  (\d{3}[a-z])  0-2 m (\d+)/(\d+) \((\d+)/(\d+)\)"
    rows = re.findall(pattern, data.decode(), re.M)
    tags = np.array([t for t, *_ in rows])
    counts = np.array([row[1:] for row in rows], int)
    assert len(set(tags)) == len(tags) == 11
    # Independent aggregation by date in the same source, and overall margins.
    for day, k, n in re.findall(r"^  (\d+)  0-2 m \d+ against (\d+) of (\d+)", data.decode(), re.M):
        assert tuple(counts[np.char.startswith(tags, day), :2].sum(0)) == (int(k), int(n))
    assert tuple(counts.sum(0)) == (23, 263, 6, 14)
    print("tag   listed/reference   half-listed/exchanges")
    for tag, (k, n, a, b) in zip(tags, counts):
        print(f"{tag}  {k}/{n}  {a}/{b}")
    print("unit omitted k/n extra-independent extra-max | timely per 1000: base independent max clock pooled-independent")
    for name, pos in (("calls", 0), ("exchanges", 2)):
        for drop in ("none", "078", "090+091", "119", "133"):
            keep = [t[:3] not in drop and n > 0 for t, n in zip(tags, counts[:, pos + 1])]
            k, n = counts[keep, pos:pos + 2].T
            hits, total = k.sum(), n.sum()
            extra = (k * (1 - k / n)).sum()
            best = np.minimum(k, n - k).sum()
            base = .75 * hits
            timely = [base, base + .75 * extra, base + .75 * best,
                      .99 * hits, base * (2 - hits / total)]
            print(name, drop, f"{hits}/{total}", f"{extra:.5f} {best}", "|",
                  *(f"{1000 * x / total:.3f}" for x in timely))
    return counts[counts[:, 1] > 0, :2].T


def sign_cutoffs():
    # Build upper tails by the fair coin recurrence. No rejection at zero signs.
    cutoff = [1]
    mass = np.ones(1)
    for n in range(1, max(DAYS) + 1):
        mass = np.convolve(mass, [.5, .5])
        cutoff.append(int((mass[::-1].cumsum()[::-1] > .05).sum()))
        if n <= 24:
            for k in range(n + 1):
                assert (k >= cutoff[n]) == (20 * sum(comb(n, j) for j in range(k, n + 1)) <= 2**n)
    return np.array(cutoff)


def decisions(n, contrast, gain, cutoff):
    pos = (contrast > 0).sum(1)
    votes = pos + (contrast < 0).sum(1)
    full = gain.sum(1)
    passes = ((pos >= cutoff[votes]) & (pos - 1 >= cutoff[np.maximum(votes - 1, 0)])
              & (full > 0) & (full > gain.max(1)))
    return np.column_stack((passes, n.sum(1) == 0, votes < 6, (n > 0).sum(1), votes, full))


def direct_check(mask, d, cue, quiet, result):
    """Literal forecasts and deletions for one panel, using direct binomial sums."""
    day, pair = np.where(mask)
    gains, swaps = defaultdict(float), defaultdict(float)
    for i, j in zip(day, pair):
        r = int(d[i, j]) / 10
        a, b = int(cue[i, j]), int(quiet[i, j])
        pooled = (a - .75 * r)**2 + (b - .75 * r)**2
        actual = (a - .50 * r)**2 + (b - r)**2
        swapped = (b - .50 * r)**2 + (a - r)**2
        gains[i] += (pooled - actual) / (2 * mask[i].sum())
        swaps[i] += swapped - actual

    def passed(exclude):
        signs = [v for i, v in swaps.items() if i != exclude and abs(v) > 1e-10]
        n, k = len(signs), sum(int(v > 0) for v in signs)
        gain = sum(x for i, x in gains.items() if i != exclude)
        return gain > 1e-10 and 20 * sum(comb(n, j) for j in range(k, n + 1)) <= 2**n

    assert bool(result[0]) == all(passed(i) for i in [None, *gains])
    assert abs(sum(gains.values()) - result[5] / 38400) < 1e-9


def acquisition(rng, k, n):
    def draw(pairs=1):
        return rng.random((BATCH, max(DAYS), pairs))

    index = np.searchsorted(n.cumsum(), draw() * n.sum(), side="right")
    p, pooled = (k / n)[index], k.sum() / n.sum()
    context = draw() < .5
    shock = np.where(draw() < .5, .05, -.05)
    d = 2 + context + (draw(4) < .5)
    u, v, wait, resolved, wrong = draw(4), draw(4), draw(4), draw(4) >= .1, draw(4) < .1
    listed = u < p
    arms = {"base": (listed, .25), "backup": (listed | (v < p), .25),
            "max": (listed | (u >= 1 - p), .25), "clock": (listed, .01),
            "pool2": ((u < pooled) | (v < pooled), .25), "pool1clock": (u < pooled, .01)}
    gates = {}
    for arm, (seen, width) in arms.items():
        timely = seen & (wait + width <= 1)
        gates[arm] = seen, timely, timely & resolved
    return d, d / 10 + shock, wrong, gates, (draw(4), draw(4), draw(4), draw(4))


def run():
    k, n = margins()
    rng = np.random.default_rng(26913601)
    cutoff = sign_cutoffs()
    scores, flow = defaultdict(list), defaultdict(lambda: np.zeros(9, np.int64))
    for batch in range(PANELS // BATCH):
        d, risk, wrong, gates, (x, y, a, b) = acquisition(rng, k, n)
        quiet = (y < risk).astype(int)
        observed = b < np.where(quiet, .75, .95)
        for label, ratio in (("null", 1), ("R67", .67), ("R50", .50), ("select", 1)):
            cue = (x < risk * np.where(wrong, 1, ratio)).astype(int)
            retained = a < np.where(cue, .40 if label == "select" else .75, .95)
            contrast = d * (quiet - cue)
            # Pooled minus cue Brier, averaged over two arms, in units of 1/3200.
            gain = 80 * contrast - 2 * d**2
            for arm, (listed, timely, issued) in gates.items():
                complete = issued & retained & observed
                count = complete.sum(2)
                sign = (complete * contrast).sum(2)
                # Factor 12 makes all daily averages exact for 1 to 4 pairs.
                daily = (complete * gain).sum(2) * (12 // np.maximum(1, count))
                stages = [listed, timely, issued, issued & wrong, issued & ~retained,
                          issued & ~observed, complete, complete & (cue == 1), complete & (quiet == 1)]
                for size in DAYS:
                    key = size, label, arm
                    result = decisions(count[:, :size], sign[:, :size], daily[:, :size], cutoff)
                    scores[key].append(result)
                    flow[key] += [z[:, :size].sum() for z in stages]
                    if batch == 0:
                        for i in {0, result[:, 0].argmax()}:
                            direct_check(*(z[i, :size] for z in (complete, d, cue, quiet)), result[i])
    report({key: np.vstack(value) for key, value in scores.items()}, flow)


def report(scores, flow):
    print("days effect arm passes/4096 95% Wilson (%) empty <6votes scoredDays votes dayWeightedBrierGain"
          " | listed timely issued wrong cueLost quietLost complete cueDives quietDives")
    for key in sorted(scores):
        passed, empty, short, days, votes, gain = scores[key].sum(0)
        rate, z = passed / PANELS, 1.96
        center = rate + z*z / (2 * PANELS)
        radius = z * sqrt((rate * (1-rate) + z*z / (4 * PANELS)) / PANELS)
        scale = 100 / (1 + z*z / PANELS)
        print(*key, passed, f"{scale*(center-radius):.2f} {scale*(center+radius):.2f}",
              empty, short, days, votes, f"{gain/(38400*days):+.6f}" if days else "NA", "|", *flow[key])
    print("512 days R50 gains vs corresponding clock: wins losses difference and 95% interval (pp)")
    for arm, ref in [("backup", "clock"), ("max", "clock"), ("pool2", "pool1clock")]:
        diff = scores[512, "R50", arm][:, 0] - scores[512, "R50", ref][:, 0]
        avg, half = diff.mean(), 1.96 * diff.std(ddof=1) / sqrt(PANELS)
        print(arm, (diff > 0).sum(), (diff < 0).sum(),
              *(f"{100*x:+.3f}" for x in (avg, avg-half, avg+half)))


if __name__ == "__main__":
    run()
