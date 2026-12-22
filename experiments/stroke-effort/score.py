import argparse
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from repeated_buzz import TRAIN, TEST, load


def sample(tags, groups):
    rows, features = [], []
    for group, names in groups.items():
        counts = Counter()
        for a, b in zip(names, names[1:] + names[:1]):
            A, B = tags[a], tags[b]
            for i, t in enumerate(B.time):
                if not B.covered(i):
                    counts["history"] += 1
                    continue
                if B.depth[i] < 100:
                    counts["shallow"] += 1
                    continue
                j = A.time.searchsorted(t - 60, side="right") - 1
                if not A.covered(j) or t - A.time[j] >= 120:
                    counts["caller"] += 1
                    continue
                if not A.buzz[j-2]:
                    counts["anchor"] += 1
                    continue
                future = B.strokes[i:i+3]
                if i+3 >= len(B.time) or not B.use[i:i+4].all() or not np.isfinite(future).all():
                    counts["censored"] += 1
                    continue
                counts["used"] += 1
                rows.append(dict(group=group, caller=a, recipient=b, cue=A.row[j-1],
                                 start=B.row[i], delay=t-A.time[j], repeat=A.buzz[j-1],
                                 trend=B.strokes[i-1]-B.strokes[i-2], total=future.sum()))
                features.append(B.history(i) + A.history(j, donor=True)
                                + [abs(B.depth[i]-A.depth[j]), *B.strokes[i-3:i-1]])
        print(group, counts.total(), dict(counts))
    return pd.DataFrame(rows), np.array(features)


def check(tags, frame):
    expected = []
    for a, b in frame[["caller", "recipient"]].drop_duplicates().values:
        A, B = tags[a], tags[b]

        def valid(tag):
            good = tag.use & np.isfinite(tag.depth)
            complete = good & np.isfinite(tag.buzz) & np.isfinite(tag.strokes)
            return good & (pd.Series(complete).shift().rolling(5).sum().values == 5)

        starts = np.flatnonzero(valid(B) & (B.depth >= 100))
        for j in np.flatnonzero(valid(A) & (np.roll(A.buzz, 2) == 1)):
            gaps = B.time[starts] - A.time[j]
            for i in starts[(gaps >= 60) & (gaps < 120)]:
                if i+3 < len(B.use) and all(B.use[i:i+4]):
                    y = sum(B.strokes[i+k] for k in range(3))
                    if np.isfinite(y):
                        expected.append((B.row[i], A.row[j-1], A.buzz[j-1], y))
    assert sorted(expected) == sorted(map(tuple, frame[["start", "cue", "repeat", "total"]].values))
    print("forward check", len(expected), frame.repeat.sum(), frame.total.sum())


def losses(frame):
    return frame.groupby("recipient")[["base", "updated"]].mean().mean().values


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    tags = load(args.folder, False)
    train, x = sample(tags, TRAIN)
    check(tags, train)
    center, scale = x.mean(0), x.std(0)
    scale[scale == 0] = 1
    z = (x-center)/scale
    targets = train[["total", "repeat"]].values
    intercept = targets.mean(0)
    slopes = np.linalg.solve(z.T @ z + 10*np.eye(z.shape[1]), z.T @ (targets-intercept))
    tags = load(args.folder, True)
    test, x = sample(tags, TEST)
    check(tags, test)
    test["forecast"], q = (intercept + ((x-center)/scale) @ slopes).T
    test["q"] = q.clip(0, 1)
    test["update"] = test.forecast + test.repeat - test.q
    test["base"] = (test.total-test.forecast)**2
    test["updated"] = (test.total-test["update"])**2
    print(test.groupby(["group", "repeat"]).total.agg(["size", "mean"]))
    print("delay", test.delay.min(), test.delay.max())
    assert set(test.recipient) == set(tags)
    for group, part in test.groupby("group"):
        other = losses(test[test.group != group])
        print(group, losses(part), "worse", sum(part.updated > part.base),
              "delete %", 100*(1-other[1]/other[0]))
    stable = test[test.trend <= 0]
    print("nonrising", len(stable), stable.recipient.nunique(), losses(stable))
    base, updated = losses(test)
    print("all", base, updated, "gain %", 100*(1-updated/base))
    rng = np.random.default_rng(909)
    controls = []
    for _, part in test.groupby("recipient"):
        offsets = rng.integers(1, len(part), size=(999, 1))
        shifted = part.repeat.values[(np.arange(len(part))-offsets) % len(part)]
        controls.append(((part.total.values-part.forecast.values+part.q.values-shifted)**2).mean(1))
    print("shifts matching or better", sum(np.mean(controls, axis=0) <= updated))
    print(test.loc[(test.updated-test.base).idxmax()])
    if args.details:
        print(test.to_csv(index=False))


if __name__ == "__main__":
    main()
