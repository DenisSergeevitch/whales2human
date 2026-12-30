"""Compare two scores on the same T-2648 late windows under both decision rules."""

from collections import defaultdict
from itertools import product
from pathlib import Path
import sys

import numpy as np

EXP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXP / "trained-shift"))
import replay
from replay import order, reversed_gaps, shift, vector


def random_switch(d1, d2):
    """Fraction of directions giving opposite signs, by symmetry in the two-vector plane."""
    scale = np.linalg.norm(d1) * np.linalg.norm(d2)
    if scale == 0:
        return 0.0
    return np.arccos(np.clip((d1 @ d2) / scale, -1, 1)) / np.pi


def untrained(diff, rate, t):
    common = reversed_gaps(t)
    blocks = []
    for x, f in ((t[:-1], common[1:]), (t[1:], common[:-1])):
        blocks.append([vector(diff, z, rate)[:3] for z in (x, reversed_gaps(x), f)])
    # start, time shift, alternative, coordinate
    v = np.swapaxes(blocks, 1, 2)
    if not np.isfinite(v).all():
        raise ValueError("nonfinite vector")
    return np.square(v).sum(axis=-1), random_switch(*(v[:, 0, 0] - v[:, 0, 1]))


def switches(values):
    return np.abs(values[:, 1] - values[:, 0]) == 1


def parents(root):
    previous = shift.collect(root)
    clear = {(r["tag"], r["rank"]): r for r in previous if r["ok"]}
    flips = np.array([shift.metrics(r["A"])[6:8] for r in clear.values()])
    np.testing.assert_array_equal([len(clear), *flips.sum(axis=0)], [1466, 195, 126])
    days = grouped(clear.values(), flips, replay.date)
    print("#4628 clear, R and F switches", len(clear), *flips.sum(axis=0),
          "equal date", np.mean(list(days.values()), axis=0))

    records = replay.collect(root)
    primary = [r for r in records if r["primary"]]
    if len({(r["tag"], r["rank"]) for r in records}) != len(records):
        raise ValueError("duplicate trained pair")
    sizes = [len(records), sum(r["wear"] for r in records), len(primary),
             sum(replay.other(r["tag"]) is not None for r in primary)]
    np.testing.assert_array_equal(sizes, [2426, 940, 784, 545])
    for part, expected in ((primary, [191, 79]), (records, [515, 220])):
        votes = replay.credit(np.stack([r["A"] for r in part]))
        np.testing.assert_array_equal(switches(votes[:, :, 0]).sum(axis=0), expected)
    print("#4639 broad, wear, primary, other", *sizes)
    return records, clear


def collect(root):
    records, clear = parents(root)
    inputs = order.inputs(root / "S429C/clall.txt")
    by_tag = defaultdict(list)
    for r in records:
        by_tag[r["tag"]].append(r)
    rows = []
    for tag, part in by_tag.items():
        raw, rate, _, _ = order.record(tag, root / "S06", *inputs)
        diffs = {s: np.diff(raw[s].astype(float), 2, axis=0) for s in ("A", "M")}
        for record in part:
            i = record["rank"] - 1
            t = inputs[0][tag][i:i + 49]
            if len(t) != 49:
                raise ValueError("incomplete pair")
            row = {k: record[k] for k in ("tag", "rank", "primary", "wear")}
            row["T"], row["U"] = {}, {}
            for s, diff in diffs.items():
                row["T"][s] = record[s]
                u, angle = untrained(diff, rate, t)
                row["U"][s] = u
                if s == "A":
                    row["angle"] = angle
                if row["primary"]:
                    old = clear[tag, i + 1][s]
                    np.testing.assert_allclose(np.column_stack([u[:, :, 0], u[:, 0, 1:]]),
                                               old, rtol=0, atol=1e-12)
            rows.append(row)
    return rows


def decisions(scores):
    """Direct at all shifts. Extra threshold compares the actual zero-shift score to three rivals."""
    direct = replay.credit(scores)
    rival = scores[:, :, 0, 1:]
    shifted = scores[:, :, 1:, 0].max(axis=-1, keepdims=True)
    gated = scores[:, :, 0, :1] > np.maximum(rival, shifted)
    return direct, gated.astype(float)


def paired(t, u):
    """Summaries per pair. A direct tie is retained but cannot be a strict switch."""
    def stats(v):
        a, b = v.T
        return a, b, b - a == 1, a - b == 1, (a == .5) | (b == .5)
    x, y = switches(t), switches(u)
    return np.column_stack([*stats(t), *stats(u), x, y, x & y, x & ~y, ~x & y, ~x & ~y])


LABELS = "T1 T2 gainT lossT tieT U1 U2 gainU lossU tieU switchT switchU both onlyT onlyU neither".split()


def compare(rows, sensor):
    (t, tg), (u, ug) = [decisions(np.stack([r[k][sensor] for r in rows])) for k in ("T", "U")]
    result = {}
    for j, name in enumerate(("R", "F")):
        result[name] = paired(t[:, :, 0, j], u[:, :, 0, j])
        result["extra-" + name] = paired(tg[:, :, j], ug[:, :, j])
        result["background-" + name] = np.mean(
            [paired(t[:, :, k, j], u[:, :, k, j]) for k in (1, 2)], axis=0)
    return result


def grouped(rows, values, key):
    tags = defaultdict(list)
    for row, value in zip(rows, values, strict=True):
        tags[row["tag"]].append(value)
    return shift.grouped({t: np.mean(v, axis=0) for t, v in tags.items()}, key)


def gap(x):
    return x[..., LABELS.index("switchT")] - x[..., LABELS.index("switchU")]


def contrast(groups, minimum):
    if len(groups) < 2:
        print("insufficient groups")
        return False
    x = gap(np.stack(list(groups.values())))
    positive = int((x > 0).sum())
    leave = replay.omit(x)
    signs = np.array(list(product((-1, 1), repeat=len(x))))
    tail = int(((signs * x).mean(axis=1) >= x.mean() - 1e-12).sum())
    print("gap pp, positive, groups, omission pp, signs", round(100 * x.mean(), 6),
          positive, len(x), round(100 * leave.min(), 6), round(100 * leave.max(), 6), tail, len(signs))
    return len(x) >= minimum and 2 * positive > len(x) and leave.min() > 0


def primary(rows, metrics):
    for field in ("onlyT", "onlyU"):
        indices = np.flatnonzero(metrics["R"][:, LABELS.index(field)])
        if len(indices):
            r = rows[indices[0]]
            print(field, r["tag"], r["rank"], "X,R at starts 1,2",
                  *(r[k]["A"][:, 0, :2].tolist() for k in ("T", "U")))
    keys = {"date": replay.date, "wearer": replay.other,
            "joined": lambda t: "May" if t in ("sw16_133a", "sw16_134a") else replay.date(t),
            "named": lambda t: replay.other(t) if t in shift.NAMED else None}
    passed = {}
    for name, key in keys.items():
        groups = grouped(rows, metrics["R"], key)
        angles = grouped(rows, [r["angle"] for r in rows], key)
        print("primary", name)
        for k, v in groups.items():
            print(k, *np.round(v, 8), "random", round(angles[k], 8))
        passed[name] = contrast(groups, 5 if name in ("date", "joined") else 4)
        if groups:
            print("random mean", np.mean(list(angles.values())))
    print("Primary supported", passed["date"] and passed["wearer"])


def report(rows, subset):
    part = [r for r in rows if subset == "broad" or r[subset]]
    print(subset, len(part), *LABELS)
    if not part:
        print("abstain")
        return
    for sensor in ("A", "M"):
        metrics = compare(part, sensor)
        means = {}
        for name, values in metrics.items():
            groups = grouped(part, values, replay.date)
            means[name] = np.mean(list(groups.values()), axis=0)
            print(sensor, name, "date", *np.round(means[name], 8))
            if not name.startswith("background"):
                print(sensor, name, "pooled", *values.sum(axis=0))
        print(sensor, "extra minus direct R, direct R minus F (gap pp)",
              100 * (gap(means["extra-R"]) - gap(means["R"])),
              100 * (gap(means["R"]) - gap(means["F"])))
        if subset == "primary" and sensor == "A":
            primary(part, metrics)


if __name__ == "__main__":
    data = collect(Path(sys.argv[1]))
    for subset in ("primary", "wear", "broad"):
        report(data, subset)
