from collections import Counter, defaultdict
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import alignment as source


def wrap(angle):
    return (angle + 180) % 360 - 180


def predict(a, b, shift):
    features = []
    turns = []
    for call, delay in ((a, 20), (b, 0)):
        axis, pitch, depth = data[call.tag]
        ticks = int(10 * call.fifth) - delay - shift - np.r_[0, 100:1801:50]

        def heading(offset):
            x, y, _ = axis[ticks + offset].T
            return np.degrees(np.arctan2(y, x))

        turn = wrap(heading(0) - heading(-50))
        turns.append(turn[0])
        starts = np.array([float(c.clicks[0]) for c in calls[call.tag]])
        elapsed = ticks[:, None] / 10 - starts
        counts = ((elapsed >= 0) & (elapsed < 10)).sum(axis=1)
        features.extend([turn / 10, wrap(heading(-50) - heading(-100)) / 10,
                         depth[ticks] / 20, (depth[ticks] - depth[ticks-50]) / 2.5,
                         pitch[ticks] / 15, counts / 3])
    states = np.column_stack(features)
    distance = ((states[1:] - states[0]) ** 2).sum(axis=1)
    neighbors = 1 + np.argsort(distance, kind="stable")[:5]
    changes = wrap(heading(50) - heading(0))
    history = np.median(changes[neighbors])
    first, second, third, fourth = b.gaps
    stretch = float((second + third - first - fourth) / sum(b.gaps))
    updated = history + stretch * np.clip(turns[0], -20, 20)
    errors = abs(wrap(changes[0] - np.array([0, turns[1], history, updated])))
    return np.array([stretch, *turns, changes[0], history, updated, *errors])


def report(name, subset):
    groups = defaultdict(list)
    for day, result in subset:
        groups[day].append(result[-4:])
    scores = []
    for day, rows in sorted(groups.items()):
        mean = np.mean(rows, axis=0)
        scores.append(mean)
        print(name, day, len(rows), mean, "saved", round(mean[2]-mean[3], 6))
    if scores:
        mean = np.mean(scores, axis=0)
        print(name, "macro", mean, "saved", round(mean[2]-mean[3], 6))
    if len(scores) > 1:
        savings = np.array([s[2]-s[3] for s in scores])
        print("omit in order", (savings.sum()-savings)/(len(scores)-1))


root = Path(sys.argv[1])
calls, pairs = source.links(root, source.DATES)
data = {c.tag: source.sensors(root, c.tag, source.DATES[c.tag[:3]])
        for pair in pairs for c in pair}
pairs.sort(key=lambda pair: min(pair, key=lambda c: c.tag).fifth)
resume = defaultdict(int)
audit = Counter()
results = []
print("date A B pulse stretch priorA priorB observed history updated errors(zero repeat history updated)")
for pair, (state, _) in zip(pairs, source.pulse_check(root, pairs), strict=True):
    a, b = pair
    if state == "unmatched":
        audit[state] += 1
    elif any(int(10*c.fifth) < 2220 for c in pair):
        audit["history"] += 1
    elif any(int(10*c.fifth)+60 >= len(data[c.tag][0]) for c in pair):
        audit["followup"] += 1
    elif any(c.fifth < resume[c.tag] for c in pair):
        audit["overlap"] += 1
    elif any(abs(data[c.tag][1][int(10*c.fifth)-delay]) > 60
             for c, delay in ((a, 20), (b, 0))):
        audit["steep"] += 1
    else:
        audit[state] += 1
        for c in pair:
            resume[c.tag] = c.fifth + 5
        day = source.DATES[a.tag[:3]]
        row = predict(a, b, 0)
        results.append((day, row, predict(a, b, 150), state))
        print(day, a.row, b.row, state, *(f"{x:.8f}" for x in row))
print(audit)
np.set_printoptions(precision=6)
print("wins", sum(r[-1] < r[-2] for _, r, _, _ in results), "of", len(results))
report("main", [(d, r) for d, r, _, _ in results])
report("early", [(d, e) for d, _, e, _ in results])
report("support", [(d, r) for d, r, _, s in results if s == "support"])
for same in (True, False):
    report(f"same={same}", [(d, r) for d, r, _, _ in results if (r[1]*r[2] > 0) == same])
