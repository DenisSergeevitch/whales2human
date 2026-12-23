import runpy
import sys
from collections import Counter, defaultdict
from itertools import permutations
from pathlib import Path

import numpy as np


def history(tag, end, caller):
    window = slice(end - 5, end)
    depth, strokes, marks = tag.depth[window], tag.strokes[window], tag.buzz[window]
    if end < 5 or not tag.use[window].all() or not np.isfinite([depth, strokes, marks]).all():
        return None
    return [*depth, *np.diff(depth), *strokes, np.ptp(strokes), *(marks[:-1] if caller else marks)]


def sample(tags, names):
    screen = Counter()
    rows = []
    for a, b in permutations(names):
        caller, wearer = tags[a], tags[b]
        for i, time in enumerate(wearer.time):
            j = caller.time.searchsorted(time - 90, side="right") - 1
            own = history(wearer, i, False)
            other = history(caller, j + 1, True)
            lag = time - caller.time[j] - 60
            future = wearer.strokes[i:i+3]
            if own is None or not np.isfinite(wearer.depth[i]):
                screen["B history"] += 1
            elif wearer.depth[i] < 100:
                screen["shallow"] += 1
            elif other is None or not 30 <= lag < 90:
                screen["A history"] += 1
            elif caller.buzz[j-2:j].any():
                screen["recent start"] += 1
            elif len(future) < 3 or not wearer.use[i:i+3].all() or not np.isfinite(future).all():
                screen["follow-up"] += 1
            else:
                z = wearer.depth[i]
                x = [*own, *other, z, z - wearer.depth[i-1], abs(z - caller.depth[j]), lag, caller.buzz[j]]
                stable = np.ptp(wearer.strokes[i-3:i]) <= 2
                rows.append((a, caller.row[j], b, wearer.row[i], int(time // 3600), stable, np.ptp(future), x))
    print("screen", names, screen, len(rows))
    return rows


def fit(train, test, cue):
    stop = None if cue else -1
    x = np.array([r[-1][:stop] for r in train])
    y = np.array([r[-2] for r in train])
    scale = x.std(axis=0)
    scale[scale == 0] = 1
    centered = (x - x.mean(axis=0)) / scale
    weights = np.linalg.solve(centered.T @ centered + 20 * np.eye(len(scale)),
                              centered.T @ (y - y.mean())) / scale
    return (test[:, :stop] - x.mean(axis=0)) @ weights + y.mean(), weights[-1]


def evaluate(group, rows, train, rng):
    x = np.array([r[-1] for r in rows])
    y = np.array([r[-2] for r in rows])
    stable = np.array([r[5] for r in rows])
    cue = x[:, -1]
    base, _ = fit(train, x, False)
    updated, slope = fit(train, x, True)
    errors = np.column_stack((base - y, updated - y))
    loss = errors ** 2
    blocks = defaultdict(list)
    for i, (a, ar, b, br, hour, steady, target, _) in enumerate(rows):
        blocks[b, hour].append(i)
        print("case", group, a, ar, b, br, int(cue[i]), int(steady), target, base[i], updated[i], *errors[i])
    shifted = np.empty((999, len(rows)))
    for ids in blocks.values():
        offsets = rng.integers(len(ids), size=(999, 1))
        shifted[:, ids] = cue[ids][(np.arange(len(ids)) - offsets) % len(ids)]
    placebo = ((updated + slope * (shifted - cue) - y) ** 2).mean(axis=1)
    print("pair", group, len(y), cue.sum(), slope, loss.mean(axis=0),
          "steady", stable.sum(), cue[stable].sum(), loss[stable].mean(axis=0),
          "improved", (loss[:, 1] < loss[:, 0]).sum(), "swapped", (shifted != cue).mean())
    return loss.mean(axis=0), loss[stable].mean(axis=0), placebo


def main(folder):
    reader = runpy.run_path(str(Path(__file__).with_name("repeated_buzz.py")))
    tags = reader["load"](folder, True)
    groups = {g: sample(tags, names) for g, names in reader["TEST"].items()}
    rng = np.random.default_rng(481)
    scores = []
    for group, rows in groups.items():
        train = [row for g, other in groups.items() if g != group for row in other]
        scores.append(evaluate(group, rows, train, rng))
    losses, stable, placebo = map(np.array, zip(*scores))
    mean = losses.mean(axis=0)
    print("overall", mean, "steady", stable.mean(axis=0), "shifts", (placebo.mean(axis=0) <= mean[1]).sum())
    for i, group in enumerate(groups):
        base, updated = np.delete(losses, i, axis=0).mean(axis=0)
        print("omit", group, 100 * (1 - updated / base))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
