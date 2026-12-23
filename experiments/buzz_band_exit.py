"""T-1596. Frozen depth band exit test, using #339's verified minute inputs."""
from collections import Counter
from itertools import permutations
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from buzz_copy import DATES, load


def opportunities(tags, dates, shift=0):
    counts = Counter()
    for date, _, names, _ in dates:
        for caller, recipient in permutations(names[-2:] if date.startswith("2019") else names, 2):
            a, b = tags[caller][1], tags[recipient][1]
            rows = []
            for i, t in enumerate(b.t):
                j = np.searchsorted(a.t, t - 75 - shift, side="right") - 1
                if i < 3 or i+1 >= b.n:
                    counts["B edge"] += 1
                elif j < 1 or t - a.t[j] - shift >= 135:
                    counts["A edge"] += 1
                elif not (all(b.base[i-3:i+2]) and all(a.base[j-1:j+1])):
                    counts["outside baseline"] += 1
                else:
                    z = b.z[i-3:i+1]
                    x = [z[-1]/200, a.z[j]/200, *(np.diff(z)/50),
                         (a.z[j]-a.z[j-1])/50, b.b[i-1]]
                    y = b.z[i+1]
                    if not np.isfinite([*x, y, a.b[j]]).all():
                        counts["missing"] += 1
                        continue
                    rows.append((x, int(y < min(z) or y > max(z)), a.b[j], i, j))
            if rows:
                yield date, caller, recipient, rows
    print("excluded", counts)


def evaluate(tags, train, shift):
    features = np.array([r[0] for r in train])
    labels = np.array([r[1] for r in train])
    losses = {}
    ongoing = Counter()
    for date, a, b, rows in opportunities(tags, DATES[3:], shift):
        x, y, cue, ii, jj = map(np.array, zip(*rows))
        p = np.array([labels[np.argsort(((features-v)**2).sum(1),
                                        kind="stable")[:50]].mean() for v in x])
        forecasts = np.array([p, np.maximum(0, p-.05*cue),
                              np.maximum(0, p-.05*np.roll(cue, 1))])
        errors = (forecasts-y)**2
        losses.setdefault(date, []).extend(errors.T)
        if not shift:
            print(a, b, "n, exits, cues, cued exits, changes",
                  len(y), sum(y), int(sum(cue)), int(y@cue), sum(cue != np.roll(cue, 1)))
            # Descriptive only. Was the last B step already outside
            # the range of the preceding three samples?
            z = tags[b][1].z
            for i, flag, exit_bit in zip(ii, cue, y):
                moving = not min(z[i-3:i]) <= z[i] <= max(z[i-3:i])
                ongoing[bool(flag), moving, int(exit_bit)] += 1
            bad = np.flatnonzero((y == 1) & (cue == 1) & (p > .05))
            if bad.size:
                k = bad[0]
                print("miss A/B indices, p", jj[k], ii[k], p[k])
    if not shift:
        print("cue, prior exit, exit", ongoing)
    scores = []
    for date, values in losses.items():
        scores.append(np.mean(values, axis=0))
        print(shift, date, len(values), scores[-1])
    largest = np.argmax(list(map(len, losses.values())))
    print("mean", np.mean(scores, axis=0), "omit largest",
          np.delete(scores, largest, axis=0).mean(0))


if __name__ == "__main__":
    tags = load(sys.argv[1])
    train = []
    for date, a, b, rows in opportunities(tags, DATES[:3]):
        print(date, a, b, len(rows))
        train.extend(rows)
    for shift in (0, -15, 15):
        evaluate(tags, train, shift)
