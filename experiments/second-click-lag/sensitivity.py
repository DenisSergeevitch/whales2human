"""Post-score checks on the fixed S19A sample. See sensitivity.md."""
import argparse
from collections import Counter, defaultdict
from dataclasses import replace
from decimal import Decimal as D
from math import isclose, sqrt
from pathlib import Path
from random import Random
from runpy import run_path
from statistics import fmean, pstdev, quantiles

study = run_path(str(Path(__file__).with_name("run.py")))
SEED = 27122026
CENTER = D("92.5")


def wilson(hits, n):
    z = 1.96
    p = hits / n
    center = hits + z**2 / 2
    half = z * sqrt(n * p * (1 - p) + z**2 / 4)
    return tuple(100 * v / (n + z**2) for v in (center - half, center + half))


def simulate(cases):
    samples = {"all": cases, "no061": [c for c in cases if c.issue.group != "061"]}
    # Selection and neighbor identities are fixed. Training outcomes change each draw.
    links = {key: study["neighbors"](rows) for key, rows in samples.items()}
    for sd in (25, 62):
        rng = Random(SEED)
        hits = Counter()
        for draw in range(1, 301):
            shifts, noise = {}, {}
            for c in cases:
                i = c.issue
                if i.group not in shifts:
                    shifts[i.group] = rng.gauss(0, 10)
                noise[i.line] = D(str(shifts[i.group] + rng.gauss(0, sd)))
            for rate in (D(0), D(".25"), D(".5")):
                for key, sample in samples.items():
                    panel = []
                    for c in sample:
                        i = c.issue
                        y = i.p + noise[i.line] - rate * (i.lag - CENTER)
                        panel.append(replace(c, y=max(1, study["clip"](y))))
                    scores = study["evaluate"](panel, links[key])
                    assert len(scores) == (8 if key == "all" else 7)
                    margins, wins = study["screen"](scores)
                    hits[key, rate] += int(margins and 2 * wins > len(scores))
                    if draw in (200, 300):
                        n = hits[key, rate]
                        low, high = wilson(n, draw)
                        print(f"{key} SD {sd} rate {rate:.2f}: {n}/{draw}, "
                              f"Monte Carlo 95% {low:.1f} to {high:.1f}%")


def slope(samples):
    # Within-tag slope of the change in B's gap, not the raw gap.
    numerator = denominator = 0.0
    for blocks in samples:
        points = [point for block in blocks for point in block]
        x, y = zip(*points)
        mx, my = fmean(x), fmean(y)
        numerator += sum((a - mx) * (b - my) for a, b in points)
        denominator += sum((a - mx)**2 for a in x)
    return numerator / denominator


def resample(cases):
    tags = defaultdict(lambda: defaultdict(list))
    for c in cases:
        i = c.issue
        tags[i.tag][i.block].append((float(i.lag), float(c.y - i.p)))
    blocks = [list(tag.values()) for tag in tags.values()]
    rng = Random(SEED)
    draws = [slope(rng.choices(tag, k=len(tag)) for tag in blocks) for _ in range(2000)]
    q = quantiles(draws, n=40, method="inclusive")
    print(f"Within-tag slope {slope(blocks):.6f}, block range {q[0]:.6f} to {q[-1]:.6f}")


def measures(cases):
    scores = study["evaluate"](cases)
    repeat, history, adjusted = study["means"](scores)
    print(f"n={len(cases)} groups={len(scores)} repeat/history/adjusted (ms): "
          f"{repeat:.6f} {history:.6f} {adjusted:.6f}")
    return scores


def analyze(root):
    _, cases, _ = study["collect"](root)
    lags = [c.issue.lag for c in cases]
    assert len(cases) == 92
    print("lag ms", min(lags), "to", max(lags), "over 180", sum(v > 180 for v in lags))
    print("SD of gap change (ms)", pstdev(float(c.y - c.issue.p) for c in cases))
    original = measures(cases)
    _, history, adjusted = study["means"](original)
    print("Injected quarter correction")
    injected = [replace(c, y=c.y - (c.issue.lag - CENTER) / 4) for c in cases]
    print("margins and wins", study["screen"](measures(injected)))

    # Refit each subset, then separately decompose the original error without refitting.
    rows = defaultdict(list)
    for c in cases:
        rows[c.issue.group].append(c)
    contributions = []
    for short in (True, False):
        print("Refit at most 150 ms" if short else "Refit above 150 ms")
        measures([c for c in cases if (c.issue.lag <= 150) == short])
        part = sum((a - h) / (len(original) * len(errors))
                   for group, errors in original.items()
                   for c, (_, h, a) in zip(rows[group], errors, strict=True)
                   if (c.issue.lag <= 150) == short)
        contributions.append(part)
        print(f"Fixed-forecast contribution {part:.6f} ms")
    assert isclose(sum(contributions), adjusted - history, abs_tol=1e-9)
    resample(cases)
    simulate(cases)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("data", type=Path)
    analyze(cli.parse_args().data)
