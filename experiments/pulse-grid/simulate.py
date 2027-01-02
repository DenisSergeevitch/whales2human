"""Artificial early and late rhythms under the nine placements of T-2648."""

from pathlib import Path
import sys

import numpy as np
from scipy.stats import t

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "click-imprint"))
from score import reversed_gaps, template, vector

REPEATS = 32
EARLY, LATE = 32, 48
STEPS = (0, -1, 1)
ARMS = ("noise", "listed", "unrelated")


def schedule(rep, stream):
    rng = np.random.default_rng([4652, rep, stream])
    row = np.arange(EARLY + LATE)
    starts = 120 * (row + (row >= EARLY)) + 30 + rng.random(len(row))
    gaps = rng.uniform(.3, .8, (len(row), 48))
    marks = np.column_stack([starts, starts[:, None] + gaps.cumsum(axis=1)])
    return marks[:EARLY, :48], marks[EARLY:]


def plant(noise, times, rate):
    raw = noise.copy()
    at = np.concatenate([block.ravel() for block in times]) * rate
    i = np.floor(at).astype(int)
    u = at - i
    np.add.at(raw[:, 0], i, .5 * (1 - u))
    np.add.at(raw[:, 0], i + 1, .5 * u)
    return raw


def views(d):
    # Changing the integer index preserves each fractional interpolation weight.
    padded = np.pad(d, ((1, 1), (0, 0)), constant_values=np.nan)
    return [padded[1 + step:1 + step + len(d)] for step in STEPS]


def grid(series, rate, early, late):
    traces = views(series)
    weights = np.column_stack([template(np.stack([vector(d, x, rate) for x in early]))
                               for d in traces])
    # Fit and test indices are independent. The 49th pulse stays in the raw
    # record even when the first start only reads marks 1 through 48.
    alternatives = [(x, reversed_gaps(x)) for block in late for x in (block[:-1], block[1:])]
    out = []
    for d in traces:
        v = np.stack([vector(d, x, rate)[0] for pair in alternatives for x in pair])
        out.append((v @ weights).reshape(len(late), 2, 2, len(STEPS)))
    return np.moveaxis(np.stack(out), -1, 0)  # fit, test, block, start, listed/reversed


def simulate(rep, rate):
    listed = schedule(rep, 0)
    rng = np.random.default_rng([28122026, rep, int(2 * rate)])
    noise = rng.standard_normal((int(81 * 120 * rate), 3))
    arms = noise, plant(noise, listed, rate), plant(noise, schedule(rep, 1), rate)
    # Both arrays are centered on raw sample i at array index i-1.
    scores = np.stack([[grid(d, rate, *listed) for d in (np.diff(raw, 2, axis=0), raw[1:-1])]
                       for raw in arms])
    if not np.isfinite(scores).all():
        raise ValueError("nonfinite projection")
    return scores


def credit(scores):
    return .5 + .5 * np.sign(scores[..., 0] - scores[..., 1])


def lead(p):
    return p[..., 0, 0] - p[..., 1:, 0].mean(axis=-1)


def summarize(votes):
    # Subtract before dividing. For example, 46 wins ties the mean of 44 and 48
    # exactly, but their fractions out of 96 can give a tiny positive lead.
    counts = votes.sum(axis=(-2, -1))
    n = votes.shape[-2] * votes.shape[-1]
    return counts / n, lead(counts) / n


def interval(x):
    half = t.ppf(.975, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x))
    return np.array([x.mean(), x.mean() - half, x.mean() + half])


def neutral(p):
    return np.all((p >= .45) & (p <= .55)) and abs(lead(p)) < .05


def aligned(p):
    return (p[0, 0] >= .55 and lead(p) >= .05 and np.all(p[0, 0] > p[1:, 0])
            and all(p[i, i] > max(p[i, 0], p[0, i]) and abs(p[i, i] - p[0, 0]) <= .05
                    for i in (1, 2)))


def decide(matrices, d):
    """One 3 by 3 matrix per independent record and arm."""
    noise, listed, unrelated = matrices.mean(axis=0)
    if not (neutral(noise) and neutral(unrelated)):
        return "inconclusive", "inconclusive"
    advantage = all(interval(d[:, 1] - d[:, arm])[1] > 0 for arm in (0, 2))
    corners = all(listed[i, j] <= .45 and listed[i, j] < min(noise[i, j], unrelated[i, j])
                  for i, j in ((1, 2), (2, 1)))
    return ("yes" if aligned(listed) and advantage else "no", "yes" if corners else "no")


def changes(votes):
    for i, step in enumerate(STEPS[1:], 1):
        diff = votes[:, i, i] - votes[:, 0, 0]
        gains, losses = np.argwhere(diff == 1), np.argwhere(diff == -1)
        print("matched", step, "changed %", round(100 * np.mean(diff != 0), 5),
              "gains losses total", len(gains), len(losses), diff.size,
              "first gain/loss", gains[:1].tolist(), losses[:1].tolist())


def report(rate, scores):
    votes = credit(scores)
    matrices, leads = summarize(votes)
    print("Hz", rate, "shape", scores.shape, "ties", (votes == .5).sum())
    for j, operator in enumerate(("D2", "I")):
        print(operator, "fit rows, test columns 0 -1 +1, percent")
        m = matrices[:, :, j]
        for arm, name in enumerate(ARMS):
            p = m[:, arm].mean(axis=0)
            d = leads[:, arm, j]
            leave = (d.sum() - d) / (len(d) - 1)
            print(name, "neutral", neutral(p))
            print(np.round(100 * p, 5))
            print("D and 95% pp", np.round(100 * interval(d), 5), "positive", (d > 0).sum(),
                  "omit", np.round(100 * np.array([leave.min(), leave.max()]), 5))
            changes(votes[:, arm, j])
        for control in (0, 2):
            delta = leads[:, 1, j] - leads[:, control, j]
            print("D listed minus", ARMS[control], "pp", np.round(100 * interval(delta), 5))
        print("alignment, opposite corners", *decide(m, leads[:, :, j]))
    delta = leads[:, 1, 0] - leads[:, 1, 1]
    print("D listed D2 minus I pp", np.round(100 * interval(delta), 5))


if __name__ == "__main__":
    for hz in (10, 12.5):
        report(hz, np.stack([simulate(r, hz) for r in range(REPEATS)]))
