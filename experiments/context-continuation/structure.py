"""Exploratory H06–H08 checks from the owner's local log. Only the shape encoding is used here."""

import argparse
from bisect import bisect_right
from collections import Counter
import csv
from dataclasses import dataclass
from math import log, log2
from pathlib import Path
from statistics import mean
import sys

sys.path[:0] = [str(Path(__file__).resolve().parent)] + [str(Path(__file__).resolve().parents[1] / d) for d in ("anticipated-ending", "second-gap-surprise")]
import forecast as fc
import surprise as h2


def shape(gaps):
    return "".join(
        "+" if 4 * b >= 5 * a else "-" if 4 * a >= 5 * b else "=" for a, b in zip(gaps, gaps[1:])
    )


def within(rows, key, x, y):
    """Fixed block intercepts by centering. Report only blocks with x variation."""
    num = den = 0.0
    n = blocks = 0
    for block in h2.group(rows, key).values():
        if len({r[x] for r in block}) < 2:
            continue
        x0, y0 = mean(r[x] for r in block), mean(r[y] for r in block)
        num += sum((r[x] - x0) * (r[y] - y0) for r in block)
        den += sum((r[x] - x0) ** 2 for r in block)
        n += len(block)
        blocks += 1
    return (num / den if den else None), n, blocks


def shortening(calls, disputed, path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        sizes = {i: int(r["nClicks"]) - 1 for i, r in enumerate(csv.DictReader(f), 2)}
    keep = []
    counts = Counter()
    for c in calls:
        if c.role != 1 or c.tag not in h2.DEV + h2.TEST:
            continue
        if fc.released(c):
            reason = "release"
        elif c.row in disputed:
            reason = "dispute"
        elif len(c.gaps) < 2 or len(c.gaps) != sizes[c.row]:
            reason = "short or incomplete"
        elif not all(15000 <= x <= 600000 for x in c.gaps):
            reason = "range"
        else:
            reason = "kept"
            keep.append(c)
        counts[fc.panel(c), reason] += 1
    print("H06 screening", counts)
    rows = []
    for tag in h2.DEV + h2.TEST:
        freq = Counter(shape(c.gaps) for c in h2.training(keep, tag))
        for c in keep:
            if c.tag != tag:
                continue
            g = c.gaps
            count = freq[shape(g)]
            rows.append(
                dict(
                    tag=tag,
                    rec=c.rec,
                    row=c.row,
                    gaps=len(g),
                    size=log(len(g)),
                    average=mean(map(log, g)),
                    first=log(g[0]),
                    last=log(g[-1] / g[0]),
                    shape=shape(g),
                    reference=count,
                    duration=log(sum(g)),
                    frequency=log(count) if count >= 5 else None,
                )
            )
    for label, tags in fc.PANELS:
        part = [r for r in rows if r["tag"] in tags]
        print(
            label,
            "H06 calls",
            len(part),
            "segments",
            len({r["rec"] for r in part}),
            "last/first mean log",
            fc.equal(part, lambda r: r["last"]),
        )
        for y in ("average", "first", "duration"):
            key = (lambda r: (r["rec"], r["gaps"])) if y == "duration" else (lambda r: r["rec"])
            x = "frequency" if y == "duration" else "size"
            eligible = [r for r in part if r[x] is not None]
            values = []
            n = blocks = 0
            for tag, group in fc.by_date(eligible).items():
                slope, k, b = within(group, key, x, y)
                print(tag, y, len(group), "informative", k, b, "slope", slope)
                if slope is not None:
                    values.append(slope)
                    n += k
                    blocks += b
            print(
                label,
                y,
                "eligible",
                len(eligible),
                len(h2.group(eligible, key)),
                "informative",
                n,
                blocks,
                "negative",
                sum(v < 0 for v in values),
                "of",
                len(values),
                fc.describe(values),
            )
    return rows


def fourth(a):
    return a.t + a.gaps[2]


def bins(a):
    return tuple(bisect_right(h2.EDGES, g) for g in a.gaps[:3])


def transitions(openings):
    counts, totals = Counter(), Counter()
    for a in openings:
        x, y, z = bins(a)
        counts.update([(x, y), (y, z)])
        totals.update([x, y])

    def probability(i, j):
        return (counts[i, j] + 0.5) / (totals[i] + 4)

    return probability


@dataclass(frozen=True)
class Window:
    a: h2.Call
    last: h2.Call
    target: h2.Call
    activity: tuple

    @property
    def tag(self):
        return self.a.tag

    @property
    def outcome(self):
        return int(self.target.role == 1)

    @property
    def lead(self):
        return (self.target.start - fourth(self.a)) / h2.SEC

    def extra(self):
        return {}

    def encode(self, probability):
        x, y, z = bins(self.a)
        first, second = probability(x, y), probability(y, z)
        gaps = self.a.gaps[:3]
        base = (
            log((fourth(self.a) - self.last.start) / h2.SEC),
            *self.activity,
            *(log(g / h2.SEC) for g in gaps),
            sum(gaps) / h2.SEC,
            -log2(first),
            -log2(second),
        )
        return base, int(2 * second < first), float


def select(seq, disputed, counts):
    clean, windows = [], []
    for a in h2.openings(seq, counts):
        if len(a.gaps) < 3 or not 15000 <= a.gaps[2] <= 600000:
            counts["fourth gap"] += 1
            continue
        t = fourth(a)
        others = [c for c in seq if c.row != a.row]
        if any(t - h2.TOL <= m <= t for c in others for m in c.marks):
            counts["collision at four"] += 1
            continue
        if fc.released(a):
            counts["release A"] += 1
            continue
        if any(a.start <= c.start <= t for c in others):
            counts["overlap start"] += 1
            continue
        if any(a.start <= m <= t for c in seq if c.role == 1 for m in c.marks):
            counts["B active"] += 1
            continue
        clean.append(a)
        recent = [c for c in seq if a.start - 10 * h2.SEC <= c.start < a.start]
        past = sorted((c for c in recent if c.role == 1), key=lambda c: c.start)
        future = sorted((c for c in seq if c.start > t), key=lambda c: c.start)
        if not past or (len(past) > 1 and past[-1].start == past[-2].start):
            reason = "no unique recent B"
        elif past[-1].row in disputed or fc.released(past[-1]):
            reason = "B history QC"
        elif not future or future[0].start > t + 5 * h2.SEC:
            reason = "no recorded target in time"
        elif future[0].start <= t + h2.SEC // 10:
            reason = "early"
        elif len(future) > 1 and future[0].start == future[1].start:
            reason = "tie"
        elif future[0].row in disputed or fc.released(future[0]):
            reason = "target QC"
        else:
            reason = "kept"
            windows.append(Window(a, past[-1], future[0], (len(past), len(recent) - len(past))))
        counts[reason] += 1
    return clean, windows


def boundary(calls, disputed):
    clean, rows = [], []
    for title, tags in fc.PANELS:
        counts = Counter()
        part = [c for c in calls if c.tag in tags]
        for seq in h2.group(part, lambda c: c.rec).values():
            openings, windows = select(seq, disputed, counts)
            clean.extend(openings)
            rows.extend(windows)
        assert sum(counts.values()) == sum(c.role > 1 for c in part)
        print("H07", title, counts, "clean openings", sum(a.tag in tags for a in clean))
    assert len({r.target.row for r in rows}) == len(rows)

    def design(tags):
        prob = transitions(c for c in clean if c.tag in tags)
        return lambda r: r.encode(prob)

    scores = fc.run(rows, design, binary=True)
    for title, tags in fc.PANELS:
        print(
            "H07",
            title,
            "(flag, wearer next)",
            Counter((r["cue"], r["y"]) for r in scores if r["tag"] in tags),
        )
    return scores


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    path = args.inputs / "retag.csv"
    calls = h2.read(path)
    disputed = h2.disputes(calls)
    shapes = shortening(calls, disputed, path)
    turns = boundary(calls, disputed)
    if args.out:
        fc.write(args.out / "shapes.csv", shapes)
        fc.write(args.out / "boundary.csv", turns)


if __name__ == "__main__":
    main()
