"""Repeat the frozen motion check on the other eligible train from file 43."""

import csv
from pathlib import Path
import sys

import numpy as np

EXP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXP / "shared-run"))
import check as first
from check import START, TAG, match, order


def sections(lengths):
    ends = lengths.cumsum()
    eligible = lengths >= 48
    if lengths[eligible].tolist() != [55, 52]:
        raise ValueError(("unexpected shared trains", lengths))
    return [slice(end - n, end) for n, end in zip(lengths[eligible], ends[eligible])]


def recover(boat, marks):
    with match.checked(EXP / "labels-use/dives.csv").open() as f:
        ends = [int(r["end_s"]) for r in csv.DictReader(f)
                if r["tag"] == TAG and int(r["start_s"]) == START]
    if len(ends) != 1 or ends[0] < START + 600:
        raise ValueError("check dive bounds")
    tag = match.train(marks[(marks >= START) & (marks < START + 600)])
    rel = boat[0] - boat[0][0]
    ticks = match.ticks(tag[0] - START * 1000)
    fit = match.fit(rel, ticks)["main"]
    if len(rel) != 308 or fit != (307, -3, 53715):
        raise ValueError(("check file 43", len(rel), fit))
    hits, step, offset = fit
    mapped = match.ticks(rel, step) + offset
    # The first study returns only the longest indices but all the break lengths.
    _, _, lengths = first.longest(boat, tag, mapped, ticks, hits)
    old, new = sections(lengths)
    i, j = np.where(np.abs(mapped[:, None] - ticks) <= 6)
    a, b = tag[1][j], START + mapped[i] / 200
    print("fit, runs >=48", fit, lengths[lengths >= 48])
    print("tag gap s", round(float(a[new][0] - a[old][-1]), 6))
    print("retained ranks (boat, opening)", i[new][[0, -1]] + 1, j[new][[0, -1]] + 1)
    print("original ranks (boat, full tag)", boat[2][i[new][[0, -1]]] + 1,
          np.searchsorted(marks, a[new][[0, -1]]) + 1)
    print("spans s (tag, boat mapped)", np.ptp(a[new]), np.ptp(b[new]))
    print("max error ms (grid, original tag)", 5 * abs(mapped[i[new]] - ticks[j[new]]).max(),
          1000 * abs(a[new] - b[new]).max())
    return (a[old], b[old]), (a[new], b[new]), boat[1][i[new]]


def windows(pair):
    a, b = pair
    if len(a) != len(b) or len(a) < 48:
        raise ValueError("need complete paired windows")
    for start in range(len(a) - 47):
        yield a[start:start + 48], b[start:start + 48]


def samples(t):
    # Second differences read three raw rows. Keep both interpolation endpoints.
    i = np.floor(10 * t).astype(int)
    return set((i[:, None] + np.arange(-3, 5)).ravel())


def footprint(pair, include_unused=False):
    rows = set()
    for window in windows(pair):
        for t in window:
            for times in (t, first.reversed_gaps(t), order.adjacent(t)):
                # scores() discards nonzero shifts for the two reordered trains.
                for shift in first.SHIFTS if times is t or include_unused else (0,):
                    rows.update(samples(times + shift))
    return rows


def reuse(old, new):
    a, b = next(windows(new))
    actual = samples(a) | samples(b)
    for shift in (-17, 17):
        shifted = samples(a + shift) | samples(b + shift)
        print("shift, primary rows, shifted rows, shared", shift, len(actual), len(shifted),
              len(actual & shifted))
    for unused in (False, True):
        prev, curr = footprint(old, unused), footprint(new, unused)
        print("including discarded shifts", unused, "old, new, primary & old, new & old",
              len(prev), len(curr), len(actual & prev), len(curr & prev))


def summarize(rows):
    wins = [i for i, pair in enumerate(rows, 1) if all(first.passes(r) for r in pair)]
    repeat = all(r[5] > r[0] for r in rows[0]) and 2 in wins
    return wins, repeat


def compare(raw, pair, ok):
    if first.SHIFTS != (0, -17, 17, -0.25, 0.25):
        raise ValueError("check shift order")
    print("sensor start clock actual -17 +17 -0.25 +0.25 reversal adjacent margin")
    for sensor in ("A", "M"):
        diff = np.diff(raw[sensor].astype(float), 2, axis=0)
        rows = []
        for i, window in enumerate(windows(pair), 1):
            scores = [first.scores(diff, t) for t in window]
            if not np.isfinite(scores).all():
                raise ValueError("nonfinite trace")
            for name, row in zip(("tag", "boat"), scores):
                margin = row[0] - max(row[1], row[2], row[5])
                print(sensor, i, name, *(f"{v:.12f}" for v in (*row, margin)))
            rows.append(scores)
        wins, repeat = summarize(rows)
        print(sensor, "joint wins", len(wins), wins)
        if sensor == "A":
            if ok:
                print("primary pass", 1 in wins, "same change as #4621", repeat)
            else:
                print("abstain on both questions")


def main(root):
    clicks, bounds, pins = order.inputs(root / "S429C/clall.txt")
    if bounds[TAG] != (0, 33917) or bounds["sw15_100a"][1] != 20510:
        raise ValueError("check wear times")
    boat, pulses = first.boat_file(root)
    old, new, observed = recover(boat, clicks[TAG])
    reuse(old, new)
    print("IPI rule vs proposed wearer 5979", first.pulse_check([pulses[t] for t in observed]))
    a, b = new
    since_removal = (54 * 60 + 27 + a[0]) - (8 * 60 + 36 + bounds["sw15_100a"][1])
    print("first tag mark minus 100a removal s", f"{since_removal:.3f}")
    raw, _, early, late = order.record(TAG, root / "S06", clicks, bounds, pins)
    first.overlap(a, early, late)
    labels = EXP / "behaviour-labels"
    rows = first.checked_lines(labels / "bouts.csv", (labels / "bouts.sha256").read_text().split()[0])
    ok, phases = first.coverage(a, b, csv.DictReader(rows))
    print("position ok", ok, "depth phases", dict(phases))
    compare(raw, new, ok)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
