"""Move the late T-2648 window by one mark without changing its calibration."""

from collections import defaultdict
from itertools import product
from pathlib import Path
import sys

import numpy as np

EXP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXP / "one-click-shift"))
import check as shift
from check import order
from score import SHIFTS, reversed_gaps, template, vector


def date(tag):
    return tag[:-1]


def other(tag):
    who = shift.WEARERS.get(tag)
    return None if who in shift.APRIL.values() else who


def parent(root, inputs):
    records, means = {}, {}
    for day in order.DAYS:
        for tag in day:
            raw, rate, early, late = order.record(tag, root / "S06", *inputs)
            if min(len(early), len(late)) < 20:
                print(tag, "abstain")
                continue
            if late[0][0] - 17.4 <= early[-1][-1] + 17.4:
                raise ValueError("overlapping training and test samples")
            votes = {s: order.compare(raw[s], rate, early, late) for s in ("A", "M")}
            means[tag] = np.column_stack(list(votes.values())).mean(axis=0)
            records[tag] = raw, rate, early, late, votes
    pooled = np.vstack([np.column_stack(list(r[-1].values())) for r in records.values()])
    days = shift.grouped(means, date)
    mean = np.mean(list(days.values()), axis=0)
    print("parent", len(pooled), pooled.sum(axis=0), "equal date", mean)
    if len(days) != 9 or len(pooled) != 2445:
        raise ValueError("parent inventory")
    np.testing.assert_array_equal(pooled.sum(axis=0), [1610, 1193, 1232, 1431, 1246, 1209])
    np.testing.assert_allclose(mean, [.65258311, .49369676, .50335085, .63505153, .52291161, .49303170],
                               rtol=0, atol=1e-8)
    return records


def eligible(times, late, off):
    """Append only the immediate successor on the unfiltered list."""
    for block, x in enumerate(late):
        i = int(np.searchsorted(times, x[0]))
        if not np.array_equal(times[i:i + 48], x):
            raise ValueError("late block differs from original marks")
        t = times[i:i + 49]
        if len(t) == 49 and .25 <= t[-1] - t[-2] <= 1.5 and t[-1] <= off - 48:
            yield block, i + 1, t


def scores(d, rate, w, t):
    def project(x):
        return vector(d, x, rate)[:3] @ w

    # Each alternative uses the same three shifts, in the same order as X.
    common = reversed_gaps(t)
    rows = [np.column_stack([project(x), project(reversed_gaps(x)), project(f)])
            for x, f in ((t[:-1], common[1:]), (t[1:], common[:-1]))]
    if not np.isfinite(rows).all():
        raise ValueError("nonfinite projection")
    return np.array(rows)


def credit(x):
    # Last axis is original, separate reversal, common reversal.
    return .5 + .5 * np.sign(x[..., :1] - x[..., 1:])


def collect(root):
    assert SHIFTS[:3] == (0, -17, 17)
    shift.identities(root / "S19A/dswp-2014-2016-retagged-maor-2025.csv")
    clear = shift.positions()
    inputs = order.inputs(root / "S429C/clall.txt")
    records = parent(root, inputs)
    clicks, bounds, _ = inputs
    rows = []
    print("tag late no-successor-or-edge broad wear primary")
    for tag, (raw, rate, early, late, votes) in records.items():
        first = {}
        if tag not in shift.APRIL:
            _, _, starts = shift.pairs(clicks[tag], bounds[tag], clear[tag])
            first = {rank: ok for rank, ok, _ in starts}
        samples = list(eligible(clicks[tag], late, bounds[tag][1]))
        part = [dict(tag=tag, rank=r, wear=r in first, primary=first.get(r, False))
                for _, r, _ in samples]
        print(tag, len(late), len(late) - len(part), len(part),
              sum(r["wear"] for r in part), sum(r["primary"] for r in part))
        for sensor in ("A", "M"):
            d = np.diff(raw[sensor].astype(float), 2, axis=0)
            w = template(np.stack([vector(d, t, rate) for t in early]))
            for row, (block, _, t) in zip(part, samples, strict=True):
                x = scores(d, rate, w, t)
                np.testing.assert_array_equal(credit(x)[0, :, 0], votes[sensor][block])
                row[sensor] = x
        rows.extend(part)
    return rows


def measures(x):
    """One row per shift, with strict switches and half credit for ties."""
    a, b = credit(x)
    gain = (a == 0) & (b == 1)
    loss = (a == 1) & (b == 0)
    r, f = (gain | loss).T
    return np.column_stack([a[:, 0], b[:, 0], a[:, 1], b[:, 1], gain, loss,
                            (a == .5) | (b == .5), r, f, r & f, r & ~f, ~r & f, ~r & ~f])


LABELS = "R1 R2 F1 F2 gainR gainF lossR lossF tieR tieF flipR flipF both onlyR onlyF neither".split()


def omit(x):
    return (x.sum(axis=0) - x) / (len(x) - 1)


def contrast(groups, minimum):
    if len(groups) < 2:
        print("insufficient groups")
        return False
    x = np.stack(list(groups.values()))
    gap = x[:, 0, LABELS.index("flipR")] - x[:, 0, LABELS.index("flipF")]
    positive = int((gap > 0).sum())
    leave = omit(gap)
    signs = np.array(list(product((-1, 1), repeat=len(gap))))
    tail = int(((signs * gap).mean(axis=1) >= gap.mean() - 1e-12).sum())
    print("mean", *np.round(x[:, 0].mean(axis=0), 8))
    print("background", *np.round(x[:, 1:].mean(axis=(0, 1)), 8))
    print("gap pp, positive, n, omission pp, signs", round(100 * gap.mean(), 6), positive,
          len(gap), round(100 * leave.min(), 6), round(100 * leave.max(), 6), tail, len(signs))
    return len(gap) >= minimum and 2 * positive > len(gap) and leave.min() > 0


def parent_criteria(a, m):
    """Date x shift for one start, using separate reversals."""
    if len(a) < 6:
        print("too few dates")
        return False
    points = a[:, 0]
    margins = points - a[:, 1:].mean(axis=1)
    above = int((margins > 0).sum())
    magnetic = points.mean() - m[:, 0].mean()
    low = np.minimum([points.mean(), margins.mean()], [omit(points).min(), omit(margins).min()])
    print("A shifts", a.mean(axis=0), "positive", above, "of", len(a), "min credit and margin", low,
          "A minus M", magnetic, "specific", magnetic >= .05)
    return low[0] >= .55 and low[1] >= .05 and 4 * above >= 3 * len(a)


def report(rows, subset):
    selected = [r for r in rows if subset == "broad" or r[subset]]
    print(subset, len(selected), *LABELS)
    if not selected:
        print("abstain, no eligible pairs")
        return
    dates = {}
    for sensor in ("A", "M"):
        by_tag = defaultdict(list)
        for r in selected:
            by_tag[r["tag"]].append(measures(r[sensor]))
        total = np.sum([np.sum(v, axis=0) for v in by_tag.values()], axis=0)
        print(sensor, "pooled", *total[0])
        tags = {t: np.mean(v, axis=0) for t, v in by_tag.items()}
        dates[sensor] = shift.grouped(tags, date)
        tests = {"date": dates[sensor]}
        if subset != "broad":
            tests["wearer"] = shift.grouped(tags, other)
        if subset == "primary":
            tests["joined"] = shift.grouped(tags, lambda t: "May" if t in ("sw16_133a", "sw16_134a") else date(t))
            tests["named"] = shift.grouped({t: v for t, v in tags.items() if t in shift.NAMED}, other)
        decisions = {}
        for name, groups in tests.items():
            print(sensor, name)
            if name in ("date", "wearer"):
                for k, v in groups.items():
                    print(k, *np.round(v[0], 8))
            decisions[name] = contrast(groups, 4 if name in ("wearer", "named") else 5)
        if sensor == "A" and subset == "primary":
            print("Primary supported", decisions["date"] and decisions["wearer"])
            for label in ("gainR", "lossR"):
                example = next((r for r in selected if measures(r["A"])[0, LABELS.index(label)]), None)
                if example:
                    print(label, example["tag"], example["rank"], example["A"][:, 0])
    if subset == "broad":
        for start in range(2):
            a, m = (np.stack(list(dates[s].values()))[:, :, start] for s in ("A", "M"))
            print("start", start + 1, "parent order criteria", parent_criteria(a, m))


if __name__ == "__main__":
    data = collect(Path(sys.argv[1]))
    for subset in ("primary", "wear", "broad"):
        report(data, subset)
