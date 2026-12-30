"""Cross three fixed early and late sample placements on the same T-2648 pairs."""

from collections import defaultdict
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "training-time"))
import compare as parent
from compare import credit, order, replay, shift, template, vector

STEPS = (0, -1, 1)


def views(d):
    """Change only the sample index. NaN guards make edge use fail in vector()."""
    return (d, np.pad(d[:-1], ((1, 0), (0, 0)), constant_values=np.nan),
            np.pad(d[1:], ((0, 1), (0, 0)), constant_values=np.nan))


def impulse():
    raw = np.zeros((600, 3))
    raw[300, 0] = 1
    v = np.stack([vector(d, np.array([30.]), 10)[0] for d in views(np.diff(raw, 2, axis=0))])
    np.testing.assert_allclose(v @ v.T, [[1, -2/3, -2/3], [-2/3, 1, 1/6], [-2/3, 1/6, 1]],
                               rtol=0, atol=1e-12)


def coverage(early, start, end, on, off):
    if early[0][0] - 17.5 < on or end + 17.5 > off or early[-1][-1] + 17.5 >= start - 17.5:
        raise ValueError("insufficient padding or overlapping samples")


def grid(traces, weights, rate, times):
    # Reuse each set of late vectors across all three fits. The three columns
    # per alternative are projections onto the three early weight vectors.
    scores = [replay.scores(d, rate, weights, times).reshape(2, 3, 3, 3) for d in traces]
    return np.stack(scores).transpose(4, 0, 1, 2, 3)  # fit, test, start, background, X/R/F


def collect(root):
    impulse()
    rows = replay.collect(root)
    parent.check_parent(rows)
    by_tag = defaultdict(list)
    for row in rows:
        by_tag[row["tag"]].append(row)
    inputs = order.inputs(root / "S429C/clall.txt")
    if set(by_tag) != {tag for day in order.DAYS for tag in day}:
        raise ValueError("missing deployment")
    for tag, part in by_tag.items():
        raw, rate, early, _ = order.record(tag, root / "S06", *inputs)
        times = inputs[0][tag]
        pairs = [times[r["rank"] - 1:r["rank"] + 48] for r in part]
        coverage(early, pairs[0][0], pairs[-1][-1], *inputs[1][tag])
        for sensor in ("A", "M"):
            traces = views(np.diff(raw[sensor].astype(float), 2, axis=0))
            weights = np.column_stack([template(np.stack([vector(d, t, rate) for t in early]))
                                       for d in traces])
            for row, t in zip(part, pairs, strict=True):
                x = grid(traces, weights, rate, t)
                np.testing.assert_allclose(x[0, 0], row[sensor], atol=1e-10, rtol=0)
                np.testing.assert_array_equal(credit(x[0, 0]), credit(row[sensor]))
                row[sensor] = x
    return rows


def tag_means(rows, values):
    tags = defaultdict(list)
    for r, v in zip(rows, values, strict=True):
        tags[r["tag"]].append(v)
    return {tag: np.mean(v, axis=0) for tag, v in tags.items()}


def upper_bound(matrix):
    """Allow one hindsight sign per tag and direction, only for displaced fits."""
    p = matrix[1:, 0]
    return np.maximum(p, 1 - p).mean()


def recovery(matrix):
    return all(matrix[i, i] > max(matrix[i, 0], matrix[0, i])
               and abs(matrix[i, i] - matrix[0, 0]) <= .05 for i in (1, 2))


def alignment(tags, key):
    matrix = np.mean(list(shift.grouped(tags, key).values()), axis=0)
    bounds = {tag: upper_bound(m) for tag, m in tags.items()}
    bound = np.mean(list(shift.grouped(bounds, key).values()))
    recovered = recovery(matrix)
    print(key.__name__, "fit rows, late columns (0, -1, +1) %")
    print(np.round(100 * matrix, 5))
    print("sign bound %, remaining lead pp", *np.round(100 * np.array(
        [bound, matrix[0, 0] - bound]), 5), "recovery", recovered)
    return recovered


def matched_changes(votes):
    """Descriptive follow-up. Similar averages need not mean the same votes."""
    for i, step in enumerate(STEPS[1:], 1):
        diff = votes[:, i, i] - votes[:, 0, 0]
        print("matched shift, gains, losses, choices", step,
              (diff == 1).sum(), (diff == -1).sum(), diff.size)


def counts(rows, votes):
    for i, step in enumerate(STEPS[1:], 1):
        for start in range(2):
            zero, moved = votes[:, 0, start], votes[:, i, start]
            cells = [((zero == a) & (moved == b)).sum()
                     for a, b in ((1, 0), (0, 1), (1, 1), (0, 0))]
            print("fit, start, zero only, shifted only, both, neither, tie",
                  step, start + 1, *cells, len(rows) - sum(cells))
    zero, minus, plus = votes[:, :, 0].T
    for win in (1, 0):
        indices = np.flatnonzero((zero == win) & (minus == 1 - win) & (plus == 1 - win))
        if len(indices):
            r = rows[indices[0]]
            print("original", win, "opposite to both", len(indices), "first", r["tag"], r["rank"])
    diff = votes[:, :, 1] - votes[:, :, 0]
    print("pooled gains, losses", (diff == 1).sum(axis=0), (diff == -1).sum(axis=0))


def ten_hz(tag):
    return None if tag == "sw16_134a" else replay.date(tag)


def main(root):
    rows = collect(root)
    passed, restored = [], []
    for which in ("primary", "wear", "broad"):
        part = [r for r in rows if which == "broad" or r[which]]
        for sensor in ("A", "M"):
            scores = np.stack([r[sensor] for r in part])
            fixed = parent.summarize(scores[:, :, 0])
            for j, reversal in enumerate(("R", "F")):
                print(which, len(part), sensor, reversal)
                tags = tag_means(part, fixed[..., j])
                main_test = (which, sensor, reversal) == ("primary", "A", "R")
                for key, minimum in ((replay.date, 5), (replay.other, 4)):
                    print(key.__name__)
                    ok = parent.report(shift.grouped(tags, key), minimum)
                    if main_test:
                        passed.append(ok)
                if main_test:
                    for key in (parent.joined, parent.named, ten_hz):
                        print(key.__name__)
                        parent.report(shift.grouped(tags, key), 4)
            if which == "primary":
                print("placement", sensor)
                votes = credit(scores)[:, :, :, :, 0, 0]
                counts(part, votes[:, :, 0])
                matched_changes(votes)
                matrices = tag_means(part, votes.mean(axis=-1))
                for key in (replay.date, replay.other):
                    ok = alignment(matrices, key)
                    if sensor == "A":
                        restored.append(ok)
    print("primary date, other wearer", passed, "supported", passed == [True, True])
    print("matched recovery date, other wearer", restored, "consistent", restored == [True, True])


if __name__ == "__main__":
    main(Path(sys.argv[1]))
