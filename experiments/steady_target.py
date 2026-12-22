import argparse
from collections import Counter
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from repeated_buzz import TEST, load


def forecast(train, test, outcomes):
    scale = train.std(axis=0)
    scale[scale == 0] = 1

    def design(rows):
        return np.column_stack([np.ones(len(rows)), (rows - train.mean(axis=0)) / scale])

    x = design(train)
    penalty = np.diag([0] + [10] * train.shape[1])
    beta = np.zeros(x.shape[1])
    for _ in range(50):
        p = 1 / (1 + np.exp(-x @ beta))
        curvature = (x.T * (p * (1 - p))) @ x + penalty
        step = np.linalg.solve(curvature, x.T @ (p - outcomes) + penalty @ beta)
        beta -= step
        if np.linalg.norm(step) < 1e-9:
            return 1 / (1 + np.exp(-design(test) @ beta))
    raise ArithmeticError("fit did not converge")


def windows(a, b, dropped):
    for i, t in enumerate(b.time):
        j = a.time.searchsorted(t - 90, side="right")
        if i < 5 or j < 5 or t - a.time[j-1] >= 150:
            dropped["history bounds"] += 1
            continue
        features = []
        for tag, end in [(a, j), (b, i)]:
            history = slice(end-5, end)
            if not tag.use[history].all():
                break
            depth = tag.depth[history]
            features.extend([*tag.strokes[history], *depth, depth[-1] - depth[-2]])
        else:
            features.extend([abs(a.depth[j-1] - b.depth[i-1]), *b.buzz[i-5:i], *a.buzz[j-5:j-1]])
            cue = a.buzz[j-1]
            if np.isfinite([*features, cue]).all():
                target = a.strokes[j-1]
                gap = b.strokes[i-1] - target
                prior = abs(b.strokes[i-2] - target)
                if abs(target - a.strokes[j-2]) > 2:
                    dropped["unstable"] += 1
                elif abs(gap) < max(4, prior):
                    dropped["close or closing"] += 1
                elif not b.use[i] or not np.isfinite(b.strokes[i]):
                    dropped["follow-up"] += 1
                else:
                    hit = abs(b.strokes[i] - target) <= 2
                    yield a.row[j-1], b.row[i], cue, hit, features + [gap, abs(gap), prior]
                continue
        dropped["coverage"] += 1


parser = argparse.ArgumentParser()
parser.add_argument("source", type=Path)
parser.add_argument("--cases", action="store_true")
args = parser.parse_args()
assert args.source.name == "Supplementary_data.Rdata"
tags = load(args.source.parent, True)
rows = []
for pair, (a, b) in TEST.items():
    dropped = Counter()
    for caller, listener in [(a, b), (b, a)]:
        rows.extend((pair, caller, *w) for w in windows(tags[caller], tags[listener], dropped))
    print(pair, dropped)

groups, callers, _, _, cues, hits, features = map(np.array, zip(*rows))
rng = np.random.default_rng(9155)
gains = []
controls = []
for pair, names in TEST.items():
    test = groups == pair
    y = hits[test].astype(float)
    cue = cues[test]
    base = forecast(features[~test], features[test], hits[~test])
    raised = 1.5 * base / (1 + .5 * base)
    prediction = np.where(cue, raised, base)
    loss = (y - base)**2
    benefit = loss - (y - raised)**2
    gains.append(benefit @ cue / len(y))
    shifted = np.zeros(999)
    for name in names:
        mask = callers[test] == name
        values = cue[mask]
        if len(values):
            shifted += [benefit[mask] @ np.roll(values, k) for k in rng.integers(len(values), size=999)]
    controls.append(shifted / len(y))
    print(pair, len(y), y.sum(), cue.sum(), cue @ y, loss.mean(),
          np.mean((prediction - y)**2), gains[-1], np.sum((prediction >= .5) != y))
    if args.cases:
        for row, p, q in zip((r for r in rows if r[0] == pair), base, prediction):
            print("case", *row[:5], int(row[5]), p, q)

print("gain", np.mean(gains), "omit", (sum(gains) - np.array(gains)) / 3)
null = np.mean(controls, axis=0)
print("shift median and p95", np.quantile(null, [.5, .95]), "at least observed", sum(null >= np.mean(gains)))
