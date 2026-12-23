"""T-798. Does regular spacing predict B following A's earlier depth?"""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import recipient_sex as pair


def run(group, root):
    calls, ipis = pair.read_calls(root, group)
    traces = {t: pair.trace(root, t) for t in group}
    starts = {t: sorted(x.start for x in calls[t]) for t in group}

    def depth(x, offset):
        end = x.k + offset
        return max(0, np.median(traces[x.tag][end-9:end+1, 0]))

    def predict(a, b, pulse):
        t = pair.forecast((a, b, pulse), traces, starts)
        g, h = b.gaps[:2]
        even = 20*abs(g-h) <= g+h
        target = depth(a, -50)
        prior = abs(depth(b, 0)-target) < abs(depth(b, -50)-target)
        full = all(len(x.gaps) >= 4 for x in (a, b)) and pair.matches(a, b, 4)
        return [even, prior, full, target, depth(a, 0), t.h, t.hold, t.linear, t.actual]

    rows, swapped = [], []
    for a, b, pulse in pair.select(group, calls, ipis, traces, True):
        rows.append(predict(a, b, pulse))
        swapped.append(predict(b, a, pulse))
        print("trial", a.tag, b.tag, a.line, b.line, a.k, b.k, pulse, *rows[-1])
    print("date", group[0][:3])
    def bounds(records):
        even, _, _, old, _, h, _, _, truth = np.array(records).T
        step = .1*even*(old-h)
        slope = np.where(h == truth, abs(step), np.sign(h-truth)*step)
        return abs(h+step-truth)-abs(h-truth), slope

    cost, slope = bounds(rows)
    reverse, _ = bounds(swapped)
    print("slope and best reassignment cost", slope.mean(), np.minimum(cost, reverse).mean())
    report(swapped, "swap")
    return report(rows, "main")


def report(rows, label):
    even, prior, full, old, now, h, hold, velocity, truth = np.array(rows).T
    def loss(flags, target=old):
        return abs(h+.1*flags*(target-h)-truth)
    rotations = [loss(np.roll(even, i)) for i in range(1, len(rows))]
    shifted = np.mean(rotations, axis=0) if rotations else loss(even)  # singleton identity
    errors = np.array([abs(h-truth), loss(even), loss(1), loss(even, now), shifted,
                       abs(hold-truth), abs(velocity-truth)])
    if label == "main":
        # Cheapest k changes give the best possible subset of size k.
        added = np.sort(errors[2] - errors[0])
        curve = errors[0].mean() + np.r_[0, added.cumsum()] / len(rows)
        k = int(even.sum())
        better = np.flatnonzero(curve < curve[0])
        print("hindsight", k, curve[k], curve.min(), better[-1] if better.size else "none")
    for name, mask in [('all', even >= 0), ('five', full > 0),
                       ('approach', prior > 0), ('other', prior == 0)]:
        diff = errors[0, mask]-errors[1, mask]
        if len(diff):
            print(label, name, len(diff), int(sum(even[mask])), int(sum(diff > 0)),
                  int(sum(diff < 0)), errors[:, mask].mean(axis=1).round(6).tolist())
    if label == "main":
        return np.r_[errors.mean(axis=1), curve[k], curve.min()]


if __name__ == "__main__":
    groups = [("091a", "091b")] if "--spent" in sys.argv else [
        ("119a", "119b"), ("078a", "078c"), ("090a", "090b")]
    values = np.array([run(group, Path(sys.argv[1])) for group in groups])
    print("equal dates", values.mean(axis=0))
    if len(groups) > 1:
        for i, group in enumerate(groups):
            print("omit", group, np.delete(values, i, axis=0).mean(axis=0))
