"""Separate reader and explicit rotation check. Also test common time spans."""
import csv
import hashlib
import itertools
import re
from collections import defaultdict
from pathlib import Path
from statistics import fmean

HERE = Path(__file__).resolve().parent


def checked(path, digest):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(path)
    return data.decode().splitlines()


source = checked(HERE.parent / "rise-clock/results.txt",
                 "ef6972e76cc8291955548b1be08bd3adce5ac64bb4c54ccaca53c4adc6a84808")
series = defaultdict(dict)
for line in source:
    match = re.fullmatch(r"case (sw\d\d_\d{3}[a-z]) (\d+) ([01]) (-?\d) ([01]) [01] ([.\d]+) .*", line)
    if match:
        tag, tick, flag, side, low, prob = match.groups()
        series[tag][int(tick)] = (int(flag), side == "1", low == "1", float(prob))
assert sum(map(len, series.values())) == 194


def blocks(sample):
    groups = {}
    for tag, values in series.items():
        next_tick = 0
        for _, seq in itertools.groupby(enumerate(sorted(values)), lambda z: z[1] - z[0]):
            times = [t for _, t in seq]
            kept = []
            for t in times:
                if sample == "low" and not values[t][2]:
                    continue
                if sample == "spaced" and t < next_tick:
                    continue
                kept.append(values[t])
                next_tick = t + 3
            if kept:
                groups[tag, times[0], times[-1]] = kept
    return groups


def errors(values, reduction=0.2):
    losses = []
    for shift in range(len(values)):
        moved = values[shift:] + values[:shift]
        losses.append(sum((p * (1 - reduction * mark[0]) - y)**2
                          for (_, y, _, p), mark in zip(values, moved)))
    return losses[0], fmean(losses)


def compute(groups, reduction=0.2):
    by_tag = defaultdict(list)
    for k, v in groups.items():
        by_tag[k[0]].extend(v)
    by_day = defaultdict(list)
    for tag in by_tag:
        by_day[tag[:8]].append(tag)
    sums = defaultdict(float)
    contributions = {}
    for key, values in groups.items():
        tag = key[0]
        weight = 1 / (len(by_day) * len(by_day[tag[:8]]) * len(by_tag[tag]))
        actual, rotated = errors(values, reduction)
        contributions[key] = (rotated - actual) * weight
        sums["A"] += actual * weight
        sums["R"] += rotated * weight
        for flag, y, _, p in values:
            sums["H"] += weight * (p - y)**2
            sums["E"] += weight * (p * (1 - reduction) - y)**2
            sums["rate"] += weight * flag
    for tag, values in by_tag.items():
        sums["T"] += errors(values, reduction)[1] / len(values) / len(by_day[tag[:8]]) / len(by_day)
    sums["G"] = sums["H"] + sums["rate"] * (sums["E"] - sums["H"])
    return sums, contributions


def verify():
    records = iter((HERE / "results.txt").read_text().splitlines())
    for name in ("all", "low", "spaced"):
        groups = blocks(name)
        header = next(row for row in records if row.startswith(name + " dates"))
        for _ in range(13):
            row = next(records).split()
            ref = dict(zip(header.split(), row, strict=True))
            subset = {k: v for k, v in groups.items()
                      if row[0] in ("pooled", k[0][:8]) or
                      (row[0].startswith("omit-") and row[0][5:] != k[0][:8])}
            scores, gains = compute(subset)
            assert sum(map(len, subset.values())) == int(ref["ticks"])
            for key in "HGETRA":
                assert abs(float(ref[key]) - scores[key]) < 5.01e-10
            for d in (0.2, 0.5, 1):
                diff = sum(compute(subset, d)[1].values())
                polynomial = d * (float(ref["linear"]) + d * float(ref["square"]))
                assert abs(diff - polynomial) < 1.01e-9
            if row[0] == "pooled":
                print(name, "ticks", ref["ticks"], "actual, rotated, gain",
                      *(f"{v:.9f}" for v in (scores["A"], scores["R"], sum(gains.values()))))
    print("39 rows verified by explicit shifts")


def overlap():
    lines = checked(HERE.parents[1] / "tools/coda-pairs.csv",
                    "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b")
    offsets = defaultdict(list)
    for row in csv.DictReader(lines):
        if row["table"] == "S19A":
            a, b = row["tag"], row["other_tag"]
            delay = float(row["other_tag_later_s"])
            offsets[a, b].append(delay)
            offsets[b, a].append(-delay)
    groups = blocks("all")
    gains = compute(groups)[1]
    mixed = [k for k, v in groups.items() if len({x[0] for x in v}) == 2]

    def omit(*keys):
        fixed = sum(g for k, g in gains.items() if k not in keys)
        updated = compute({k: v for k, v in groups.items() if k not in keys})[1]
        print("omit", *keys, "fixed, reweighted", f"{fixed:.9f}", f"{sum(updated.values()):.9f}")

    for k in mixed:
        omit(k)
    for x, y in itertools.combinations(mixed, 2):
        a, t, u = x
        b, v, w = y
        if a == b or a[:-1] != b[:-1]:
            continue
        delays = offsets["sw" + a[-4:], "sw" + b[-4:]]
        if not delays:
            print("missing", x, y)
            continue
        spans = [min(10*u+30+d, 10*w+30) - max(10*t-10+d, 10*v-10)
                 for d in (min(delays), max(delays))]
        print("compare", x, y, len(delays), min(delays), max(delays),
              "signed overlap seconds", *(f"{s:.3f}" for s in spans))
        if min(spans) > 0:
            omit(x, y)


if __name__ == "__main__":
    verify()
    overlap()
