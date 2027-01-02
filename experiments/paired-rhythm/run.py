"""Paired search rhythms, T-2648 follow-up. See plan.md for the frozen rules."""
import argparse
import csv
import hashlib
import sys
from collections import Counter
from itertools import product
from pathlib import Path

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "click-imprint"))
from score import native, source, template, vector

# Counts by half and listing tag from T-2648. The last date has no two-way fit.
COUNTS = [
    [[249, 116], [303, 272]], [[172, 199], [99, 202]], [[148, 202], [203, 209]],
    [[148, 152], [192, 203]], [[31, 0], [173, 211]],
]
ANCHORS = [0, 16, 32, 47]
OFFSETS = (0, -.25, -.10, .10, .25)


def blocks(times, spans, mid, tags, offsets, wear):
    halves = [[], []]
    lost = Counter()
    gaps = np.diff(times)
    for run in np.split(times, np.flatnonzero((gaps < .25) | (gaps > 1.5)) + 1):
        n, tail = divmod(len(run), 48)
        lost["tail"] += tail
        for t in run[:48*n].reshape(n, 48):
            if any(t[0] <= hi and t[-1] >= lo for lo, hi in spans):
                lost["shared"] += 1
                continue
            for tag, offset in zip(tags, offsets, strict=True):
                u = native(tag, t - offset)
                if u is None:
                    lost["skip"] += 1
                    break
                on, off = wear[tag]
                if u[0] < on + 48 or u[-1] > off - 48:
                    lost["wear"] += 1
                    break
            else:
                if t[-1] < mid - 60:
                    halves[0].append(t)
                elif t[0] > mid + 60:
                    halves[1].append(t)
                else:
                    lost["buffer"] += 1
    assert len(times) == lost["tail"] + 48 * (
        sum(map(len, halves)) + sum(lost[k] for k in ("shared", "wear", "skip", "buffer")))
    return [np.asarray(rows) for rows in halves], lost


def match(rows):
    """Adapt the chronological, one-use exchange in #4268 to a single list and half."""
    lengths = np.diff(rows[:, ANCHORS], axis=1)
    duration = rows[:, -1] - rows[:, 0]
    free = np.ones(len(rows), bool)
    pairs = []
    for i, t in enumerate(rows):
        if not free[i]:
            continue
        options = np.flatnonzero(free & (rows[:, 0] - t[-1] >= 36))
        if not len(options):
            continue
        a, b = lengths[options], lengths[i]
        worst = (np.maximum(a, b) / np.minimum(a, b)).max(axis=1)
        x, y = duration[options], duration[i]
        valid = (worst <= 1.10) & (np.maximum(x, y) / np.minimum(x, y) <= 1.05)
        if valid.any():
            j = options[np.argmin(np.where(valid, worst, np.inf))]
            free[[i, j]] = False
            pairs.append((i, j))
    return np.array(pairs, dtype=int).reshape(-1, 2)


def exchange(t, donor):
    """Rescale the donor between the four fixed clicks of t."""
    return np.interp(donor, donor[ANCHORS], t[ANCHORS])


def prepare(index, marks, wear):
    first, second, dt = source.PAIRS[index]
    tags, offsets = (first, second), (0, dt)
    streams = marks[first], marks[second] + dt
    chains = source.edge.bouts(*streams)
    assert len(chains) == (1, 2, 3, 3, 0)[index]
    spans = [(x[0, 0] - 60, x[-1, 0] + 60) for x in chains]
    start, end = wear[first]
    if first == "sw15_091a":
        end += 11.23
    mid = (max(start, wear[second][0] + dt) + min(end, wear[second][1] + dt)) / 2
    panel = []
    for tag, stream in zip(tags, streams, strict=True):
        parts, lost = blocks(stream, spans, mid, tags, offsets, wear)
        print(tag, "marks", len(stream), dict(lost), "early/late", *map(len, parts))
        panel.append(parts)
    counts = np.array([[len(side) for side in tag] for tag in panel]).T
    assert np.array_equal(counts, COUNTS[index])
    return tags, offsets, panel


def synthetic(index, tags, offsets, panel, wear, both):
    """Generate on the same native clocks and reuse identical noise in both controls."""
    sensors = []
    for j, tag in enumerate(tags):
        gen = np.random.default_rng(28122028 + 2 * index + j)
        raw = gen.standard_normal(((wear[tag][1] + 50) * 10, 3))
        for k in range(2):
            if both or k == j:
                for half in panel[k]:
                    for block in half:
                        t = native(tag, block - offsets[j])
                        np.add.at(raw[:, 0], np.floor(t * 10 + .5).astype(int), .5)
        sensors.append(np.diff(raw, 2, axis=0))
    return sensors


def credit(x):
    return .5 + .5 * np.sign(x)


def votes(listing, companion):
    # Last axes: actual/substitute, nominal/early/late clocks.
    a, b = np.broadcast_arrays(listing[..., 0, :] - listing[..., 1, :],
                               companion[..., 0, :] - companion[..., 1, :])
    return credit(np.stack((a, b, a - b, listing[..., 0, :] - companion[..., 0, :]), axis=-2))


def lift(x):
    return x[..., 0] - x[..., 1:].mean(axis=-1)


def contrast(x):
    return lift(x[..., 0, :]) - lift(x[..., 1, :])


def sensor_scores(d, tag, offset, calibration, schedules, delays):
    """Fit once on this sensor's other half. Only test times move."""
    def features(t, delay=0):
        return vector(d, native(tag, t - offset) + delay)

    w = template(np.stack([features(t) for t in calibration]))
    flat = schedules.reshape(-1, 48)
    scores = [[features(t, delay)[:3] @ w for t in flat] for delay in delays]
    return np.asarray(scores).reshape(len(delays), len(schedules), 2, 3)


def direction(j, tags, offsets, panel, pairs, sensors, shifts, label):
    all_votes = []
    for half in range(2):
        rows = panel[j][half]
        ij = pairs[half]
        if not len(ij):
            continue
        # Each block is scored twice on each sensor, once per candidate schedule.
        ids = ij.ravel()
        actual = rows[ids]
        other = rows[ij[:, ::-1].ravel()]
        swapped = np.stack([exchange(t, u) for t, u in zip(actual, other, strict=True)])
        schedules = np.stack((actual, swapped), axis=1)
        k = 1 - j
        listing = sensor_scores(sensors[j], tags[j], offsets[j], panel[j][1-half], schedules, (0,))
        companion = sensor_scores(sensors[k], tags[k], offsets[k], panel[k][1-half], schedules, shifts)
        ballots = votes(listing, companion)
        all_votes.append(ballots)
        if label == "A":
            margin, raw = ballots[0, :, 2:, 0].T
            for value, result in ((1, "margin only"), (0, "raw only")):
                where = np.flatnonzero((margin == value) & (raw == 1-value))
                if len(where):
                    q = where[0]
                    print(tags[j], ("early", "late")[half], result,
                          "receiver/donor blocks", ids[q] + 1, ids[q ^ 1] + 1)
    # The two exchanges of every pair have the same weight.
    ballots = np.concatenate(all_votes, axis=1)
    if label == "A":
        l, c, f, b = ballots[0, :, :, 0].T
        for names, x, y in (("list/companion", l, c), ("margin/raw", f, b)):
            joint = [int(((x == a) & (y == d)).sum()) for a, d in product((1, 0), repeat=2)]
            print(tags[j], "joint both/" + names + "/neither", *joint, "ties", len(x)-sum(joint))
    return ballots.mean(axis=1)


def report(label, scores):
    # date x listing direction x companion lag x comparison x clock
    nominal = np.array(scores)[:, :, 0].mean(axis=1)
    avg = nominal.mean(axis=0)
    print(label, "listed/shift companion/shift D margin/shift raw/shift margin-raw (points)")
    names = [p[0] for p in source.PAIRS[:len(nominal)]]
    for name, row in zip([*names, "mean"], [*nominal, avg], strict=True):
        values = np.column_stack((row[:, 0], row[:, 1:].mean(axis=1)))
        print(name, *(f"{v*100:.4f}" for v in
              (*values[:2].ravel(), contrast(row), *values[2:].ravel(), row[2, 0]-row[3, 0])))
    if label != "A":
        return
    delta = contrast(np.array(scores))
    adverse = delta.min(axis=2).mean()
    for offset, effect in zip(OFFSETS, delta.mean(axis=(0, 1)), strict=True):
        print(f"companion {offset:+.2f} s, D {effect:.4%}")
    print(f"adverse D {adverse:.4%}")
    d = contrast(nominal)
    grouped = np.mean([d[0], d[1], d[2:].mean()])
    flips = np.array(list(product((-1, 1), repeat=len(d))))
    print(f"group 090/091 D {grouped:.4%}, signs {((flips*d).sum(axis=1) >= d.sum()).sum()}/{len(flips)}")
    for i, (tag, _, _) in enumerate(source.PAIRS[:len(d)]):
        row = np.delete(nominal, i, axis=0).mean(axis=0)
        print(f"omit {tag} list lift {lift(row[0]):.4%} D {contrast(row):.4%} "
              f"margin lift {lift(row[2]):.4%} margin-raw {row[2,0]-row[3,0]:.4%}")


def main(table, folder):
    if not __debug__:
        raise RuntimeError("Enable assertions for integrity checks")
    with table.open("rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == source.edge.SHA256
    path = source.LABELS / "deployments.csv"
    assert hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest() == source.WEAR
    with path.open(encoding="utf8") as f:
        wear = {r["tag"]: (int(r["on_whale_s"]), int(r["off_whale_s"]))
                for r in csv.DictReader(f)}
    tags = [tag for pair in source.PAIRS for tag in pair[:2]]
    marks = source.next_click.read(table, tags)
    records = source.sensors(folder) if folder else None
    results = {label: [] for label in (("A", "M") if folder else ("own", "equal"))}
    for i in range(len(source.PAIRS)):
        tags, offsets, panel = prepare(i, marks, wear)
        if np.min(COUNTS[i]) < 20:
            print(tags, "no two-way fit")
            continue
        pairs = [[match(side) for side in halves] for halves in panel]
        for tag, sides, indices in zip(tags, panel, pairs, strict=True):
            n = sum(map(len, indices))
            print(tag, "early/late pairs", *map(len, indices),
                  "unmatched", sum(map(len, sides))-2*n)
            if n < 20:
                raise ValueError("Inconclusive: fewer than 20 pairs for " + tag)
        for label, rows in results.items():
            if folder:
                sensors = [records[t][2] for t in tags]
                if label == "M":
                    sensors = [np.diff(loadmat(folder / f"{t}prh10.mat",
                                               variable_names=["M"])["M"].astype(float), 2, axis=0)
                               for t in tags]
                    assert all(d.shape == records[t][2].shape for t, d in zip(tags, sensors))
            else:
                sensors = synthetic(i, tags, offsets, panel, wear, label == "equal")
            shifts = OFFSETS if label == "A" else (0,)
            rows.append([direction(j, tags, offsets, panel, pairs[j], sensors, shifts, label)
                         for j in range(2)])
    for label, rows in results.items():
        assert len(rows) == 4
        report(label, rows)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("table", type=Path)
    mode = cli.add_mutually_exclusive_group(required=True)
    mode.add_argument("--control", action="store_true")
    mode.add_argument("folder", nargs="?", type=Path)
    args = cli.parse_args()
    main(args.table, args.folder)
