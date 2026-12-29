"""One forecast per ongoing search train, with deployment-group holdouts."""

import csv
import gzip
import hashlib
import math
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from datetime import UTC, datetime
from pathlib import Path
from statistics import mean, median
from typing import NamedTuple

BASE = Path(__file__).resolve().parents[1]
GROUPS = (
    "199a 199b 199c",
    "182a 182b",
    "186a 186b",
    "244a 245a",
    "255b 255c",
    "259a 259b",
)
TAGS = {
    f"sw{year}_{tag}"
    for year, group in zip(("05", "17", "17", "19", "19", "19"), GROUPS)
    for tag in group.split()
}


def read(name, digest):
    path = BASE / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(name)
    with gzip.open(path, "rt") as source:
        yield from csv.DictReader(source)


class Run(NamedTuple):
    start: int
    end: int
    row: int

    @property
    def length(self):
        return (self.end - self.start) / 1000


def merge(rows, counts):
    runs = []
    for (s, e), i in sorted(rows.items()):
        if runs and s <= runs[-1].end:
            counts["joined"] += 1
            prev = runs.pop()
            runs.append(
                Run(
                    prev.start,
                    max(prev.end, e),
                    min(prev.row, i) if prev.start == s else prev.row,
                )
            )
        else:
            runs.append(Run(s, e, i))
    return runs


def load():
    marks, minutes, counts = defaultdict(dict), defaultdict(dict), Counter()
    for i, row in enumerate(
        read(
            "dc-blackfish-audit/extract/s2648r_audit_rc_buzz.csv.gz",
            "68d88fb970c1ad06bb1cf91c164db3cca8798b9c39ae91916c93977f2cc6a52d",
        ),
        1,
    ):
        if row["ind"] not in TAGS:
            counts["other_tags"] += 1
            continue
        label = row["label"]
        counts[label] += 1
        try:
            s, d = (round(float(row[k]) * 1000) for k in ("GMTtime", "duration"))
        except (ValueError, OverflowError):
            counts["invalid"] += 1
            continue
        if d <= 0:
            counts["empty"] += 1
            continue
        table = marks[row["ind"][-4:], label]
        if (s, s + d) in table:
            counts["duplicates"] += 1
        table.setdefault((s, s + d), i)
    for row in read(
        "tagged-course/norway/headings.csv.gz",
        "40861bc52ad8806c68e23821bbb3bee837b227b464123b85f6d0d28b3433759b",
    ):
        if row["tag"] in TAGS:
            tag = row["tag"][-4:]
            end = (
                round(
                    datetime.fromisoformat(row["start_utc"])
                    .replace(tzinfo=UTC)
                    .timestamp()
                    * 1000
                )
                + 60000
            )
            if end in minutes[tag]:
                raise ValueError("duplicate minute")
            minutes[tag][end] = (
                float(row["least_depth_m"] or "nan"),
                int(row["sonar"] == "yes"),
            )
    runs = {key: merge(table, counts) for key, table in marks.items()}
    for tag in sorted(minutes):
        print(
            tag,
            "RC BUZZ minutes",
            len(runs[tag, "RC"]),
            len(runs[tag, "BUZZ"]),
            len(minutes[tag]),
        )
    print("input", dict(counts))
    return runs, minutes


def context(minutes, t):
    e = max((x for x in minutes if x <= t), default=None)
    if e is None or t - e >= 60000 or e - 60000 not in minutes:
        return None
    depth, sonar = minutes[e]
    previous = minutes[e - 60000][0]
    if depth >= 100 and math.isfinite(depth) and math.isfinite(previous):
        return depth / 100, (depth - previous) / 50, sonar


def history(rc, i):
    five = [x.length for x in rc[i - 5 : i]]
    return math.log2(five[-1]), math.log2(median(five))


class Case(NamedTuple):
    group: int
    b: str
    time: int
    rows: tuple
    features: tuple
    short: bool
    stale: bool
    ended: bool
    transition: bool


def issues(data, shift):
    runs, minutes = data
    for g, group in enumerate(GROUPS):
        tags = group.split()
        counts = Counter()
        for a, b in zip(tags, tags[1:] + tags[:1]):
            ar, br = runs[a, "RC"], runs[b, "RC"]
            az, bz = runs[a, "BUZZ"], runs[b, "BUZZ"]
            starts = [z.start for z in bz]
            used = set()
            for i, rc in enumerate(ar):
                r = rc.start
                u = r + 5000
                t = u + shift
                k = bisect_left(az, r, key=lambda x: x.start) - 1
                if (
                    k < 0
                    or not r - 30000 <= az[k].end <= r
                    or (i and ar[i - 1].start > az[k].start)
                ):
                    counts["no_return"] += 1
                    continue
                z = az[k]
                if k < 6 or i < 5:
                    counts["A_history"] += 1
                    continue
                if k + 1 < len(az) and az[k + 1].start < u:
                    counts["new_buzz"] += 1
                    continue
                s = z.start + shift
                if bisect_left(starts, s - 1000) < bisect_right(starts, s + 1000):
                    counts["copy"] += 1
                    continue
                j = bisect_left(br, t, key=lambda x: x.start) - 1
                if j < 0 or br[j].end < t or t - br[j].start < 15000:
                    counts["B_inactive_or_young"] += 1
                    continue
                if j < 5 or bisect_left(starts, br[j].start) < bisect_left(starts, t):
                    counts["B_history_or_buzz"] += 1
                    continue
                ac, bc = context(minutes[a], u), context(minutes[b], t)
                if ac is None or bc is None:
                    counts["depth_or_minute"] += 1
                    continue
                if j in used:
                    counts["reuse"] += 1
                    continue
                used.add(j)
                lengths = [x.length for x in az[k - 6 : k + 1]]
                short = lengths[-1] < min(lengths[1:6])
                stale = lengths[-2] < min(lengths[:5])
                x = (
                    math.log2((t - br[j].start) / 1000),
                    *history(br, j),
                    *bc,
                    *history(ar, i),
                    *ac,
                    math.log2(z.length),
                    math.log2(median(lengths[1:6])),
                    math.log2(1 + (r - z.end) / 1000),
                )
                if max(minutes[a]) < u + 15000 or max(minutes[b]) < t + 15000:
                    counts[f"censored_short_{int(short)}"] += 1
                    continue
                end = br[j].end
                y = end <= t + 15000
                transition = y and bisect_left(starts, end - 1000) < bisect_right(
                    starts, end + 1000
                )
                counts["scored"] += 1
                yield Case(
                    g, b, t, (z.row, rc.row, br[j].row), x, short, stale, y, transition
                )
        print(group[:3], dict(counts))


def forecast(cases):
    for c in cases:
        train = [v for v in cases if v.group != c.group]
        if len(train) < 25:
            print("abstain", c.rows)
            continue

        yield c, predict(c, train)


def predict(c, train):
    def nearest(n):
        def distance(v):
            return math.fsum(abs(x - y) for x, y in zip(c.features[:n], v.features))

        return sorted(train, key=distance)[:25]

    def risk(rows):
        return (1 + sum(v.ended for v in rows)) / 27

    near = nearest(14)
    p = risk(near)

    def adjust(key):
        residual = getattr(c, key) - mean(getattr(v, key) for v in near)
        return min(1, max(0, p + 0.1 * residual))

    return (risk(nearest(6)), p, adjust("short"), adjust("stale"))


def losses(rows):
    return [mean((p[i] - c.ended) ** 2 for c, p in rows) for i in range(4)]


def summary(rows, detail=False):
    bygroup = []
    for g, group in enumerate(GROUPS):
        part = [(c, p) for c, p in rows if c.group == g]
        if not part:
            continue
        errors = losses(part)
        bygroup.append(errors)
        if detail:
            cases = [c for c, _ in part]
            print(
                group[:3],
                "N short shortEnds ends transitions",
                len(part),
                sum(c.short for c in cases),
                sum(c.short and c.ended for c in cases),
                sum(c.ended for c in cases),
                sum(c.transition for c in cases),
                *(f"{x:.8f}" for x in errors),
            )
    avg = list(map(mean, zip(*bygroup)))
    print(
        "N",
        len(rows),
        "errors",
        *(f"{x:.8f}" for x in avg),
        "gain",
        f"{avg[1] - avg[2]:+.8f}",
        "wins",
        sum(x[1] > x[2] for x in bygroup),
    )


def main():
    data = load()
    for offset in (0, -5000, 5000, -60000):
        print("A shift ms", offset)
        rows = list(forecast(sorted(issues(data, offset))))
        summary(rows, True)
        if offset:
            continue
        for flag in (False, True):
            subset = [(c, p) for c, p in rows if c.short == flag]
            print(
                "short",
                flag,
                "N",
                len(subset),
                "ends transitions",
                sum(c.ended for c, p in subset),
                sum(c.transition for c, p in subset),
                "residual",
                mean(c.ended - p[1] for c, p in subset),
            )
        for g, group in enumerate(GROUPS):
            print("omit", group[:3], end=" ")
            summary([(c, p) for c, p in rows if c.group != g])
        print("no sonar", end=" ")
        summary([(c, p) for c, p in rows if not (c.features[5] or c.features[10])])
        for j, name in enumerate(("own", "shared", "short", "stale")):
            print(
                name,
                "FN FP",
                sum(c.ended and p[j] < 0.5 for c, p in rows),
                sum(not c.ended and p[j] >= 0.5 for c, p in rows),
            )
        if "--cases" in sys.argv:
            for c, p in rows:
                print(
                    "case",
                    *c.rows,
                    int(c.short),
                    int(c.stale),
                    int(c.ended),
                    *p,
                    "".join("X" if (v >= 0.5) != c.ended else "." for v in p),
                )


if __name__ == "__main__":
    main()
