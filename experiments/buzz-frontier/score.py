"""First listed pursuit beyond the other tag's observed range. See plan.md."""

import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import file_digest
from itertools import pairwise, permutations
from math import isfinite
from pathlib import Path
from statistics import mean

US = 1_000_000
CLOCKS = {
    "140": ("sw18_140", {"a": 0, "b": 2093.46}, None),
    "241": ("sw19_241", {"a": 1567067565.2, "b": 1567071795.2}, (1567076211.2, 1567096936.2)),
    "255": ("sw19_255", {"b": 1568272302.4, "c": 1568275394.4}, (1568275560, 1568303940)),
    "259": ("sw19_259", {"a": 1568625922.4, "b": 1568629726.4}, (1568632547.2, 1568646983.2)),
    "215": ("sw21_215", {"a": 0, "b": 13570.05}, None),
}


def load(folder):
    import rdata

    hashes = Path(__file__).parents[1] / "towards-buzz" / "inputs.sha256"
    for line in hashes.read_text().splitlines():
        digest, name = line.split()
        if name in ("clall.txt", "Supplementary_data.Rdata"):
            with (folder / name).open("rb") as f:
                if file_digest(f, "sha256").hexdigest() != digest:
                    raise ValueError(name)
    data = rdata.read_rda(folder / "Supplementary_data.Rdata")
    table = data["mtab"]
    screens = {}
    for prefix, offsets, span in CLOCKS.values():
        windows = []
        for suffix, offset in offsets.items():
            tag = prefix + suffix
            screens[tag] = offset, span
            if span:
                use = table.ind.astype(str) == tag
                times = table.datetime[use].to_numpy(float)
                flag = data["fitBool_baseline"][use]
                start = next(i for i, good in enumerate(flag) if good)
                end = next(i for i in range(start, len(flag)) if not flag[i])
                assert all(abs(b - a - 60) < 0.001 for a, b in pairwise(times))
                windows.append((times[start], times[end]))
        if span:
            assert (max(x for x, _ in windows), min(y for _, y in windows)) == span

    rows = {tag: {} for tag in screens}
    raw = Counter()
    with (folder / "clall.txt").open() as f:
        next(f)
        for line in f:
            _, seconds, label, z = line.split()
            tag = label.strip('"')
            if tag not in screens:
                continue
            raw[tag] += 1
            offset, span = screens[tag]
            t = round(float(seconds) * US) + round(offset * US)
            assert isfinite(float(z))
            if not span or round(span[0] * US) <= t < round(span[1] * US):
                rows[tag].setdefault(t, float(z))
    traces = {}
    print("tag raw screened-unique hunts deep-trains")
    for tag, values in rows.items():
        tr = traces[tag] = Trace(sorted(values.items()))
        print(tag, raw[tag], len(tr.t), len(set(tr.run)), len(tr.buzz))
    return traces


class Trace:
    def __init__(self, rows):
        self.t = [t for t, _ in rows]
        self.z = [z for _, z in rows]
        self.run, self.short, self.rapid, self.buzz = [], [], [], []
        start = streak = 0
        for i, t in enumerate(self.t):
            gap = t - self.t[i - 1] if i else 480 * US
            if gap >= 480 * US:
                start = i
            self.run.append(start)
            streak = streak + 1 if gap < US // 10 else 0
            if streak:
                self.short.append(t)
            if streak >= 10:
                self.rapid.append(t)
            if (
                streak == 10
                and self.z[i] >= 200
                and (len(self.short) == 10 or self.t[i - 10] - self.short[-11] >= US)
            ):
                self.buzz.append(i)

    def cut(self, n):
        return Trace(list(zip(self.t[:n], self.z[:n])))


@dataclass(frozen=True)
class Forecast:
    key: str
    run: int
    time: int
    outer: bool
    full: bool
    away: bool
    depths: tuple


def issue(a, b, i, shift):
    c = a.t[i] + shift
    t = c + 5 * US
    old = bisect_right(a.t, a.t[i] - 60 * US) - 1
    if old < a.run[i] or a.t[i] - a.t[old] > 70 * US:
        return "A history"
    j, k = (bisect_left(b.t, t - lag * US) - 1 for lag in (0, 60))
    if (
        k < 0
        or b.run[k] != b.run[j]
        or b.t[b.run[j]] > c - 60 * US
        or t - b.t[j] > 10 * US
        or t - b.t[k] > 70 * US
        or min(b.z[k], b.z[j]) < 200
    ):
        return "B history"
    if bisect_left(b.rapid, c - 2500000) < bisect_right(b.rapid, c + 2500000):
        return "copy"
    if bisect_left(b.short, t - 2 * US) < bisect_left(b.short, t):
        return "active"
    start = b.run[j]
    prior = b.buzz[bisect_left(b.buzz, start) : bisect_right(b.buzz, j)]
    if not prior:
        return "no prior"
    x = a.z[i]
    h = min((b.z[p] for p in prior), key=lambda v: abs(x - v))
    if abs(x - h) < 30:
        return "familiar"
    seen = b.z[start : j + 1]
    edge = min(seen, key=lambda v: abs(x - v))
    outer = x <= min(seen) - 30 or x >= max(seen) + 30
    full = outer and (x <= min(b.z[: j + 1]) - 30 or x >= max(b.z[: j + 1]) + 30)
    d = b.z[j]
    delta = d - b.z[k]
    return start, t, outer, full, delta * (x - d) <= 0, (x, edge, h, a.z[old], d, d + delta)


def outcome(b, f):
    end = f.time + 180 * US
    p = bisect_left(b.buzz, bisect_left(b.t, f.time))
    if p < len(b.buzz):
        q = b.buzz[p]
        if b.run[q] == f.run and b.t[q] <= end:
            if b.t[q - 10] < f.time:
                return "early", ()
            return q, tuple(abs(z - b.z[q]) for z in f.depths)
    return ("short" if b.t[-1] < end else "missing"), ()


def forecasts(traces, shift):
    for date, (prefix, offsets, _) in CLOCKS.items():
        for u, v in permutations(offsets):
            a, b = traces[prefix + u], traces[prefix + v]
            counts = Counter()
            bands = set()
            for i in a.buzz:
                key = a.run[i], int(a.z[i] // 50)
                if key in bands:
                    counts["repeat"] += 1
                    continue
                bands.add(key)
                decision = issue(a, b, i, shift)
                if isinstance(decision, str):
                    counts[decision] += 1
                    continue
                counts["issued"] += 1
                f = Forecast(f"{date}{u}{v}/{key[0]}/{key[1]}", *decision)
                n = bisect_left(b.t, f.time)
                a_prefix = a.cut(i + 1)
                assert i in a_prefix.buzz
                assert issue(a_prefix, b.cut(n), i, shift) == decision
                # A putative first click exactly at the decision must stay out of B history.
                extra = Trace([*zip(b.t[:n], b.z[:n]), (f.time, 3000.0)])
                assert issue(a_prefix, extra, i, shift) == decision
                yield f, *outcome(b, f)
            if not shift:
                print(date + u + v, dict(counts))


def unique(rows, key):
    seen = set()
    for row in rows:
        k = key(*row)
        if k not in seen:
            seen.add(k)
            yield row


def fmt(values):
    return " ".join(f"{z:.4f}" for z in values)


def report(label, rows, details=False):
    by_date = defaultdict(list)
    losses = Counter()
    for f, q, errors in rows:
        if errors:
            by_date[f.key[:3]].append(errors)
        else:
            losses[q] += 1
    flat = [row for group in by_date.values() for row in group]
    print(label, "scored", len(flat), "excluded", dict(losses))
    if not flat:
        return
    dates = []
    for day, group in by_date.items():
        dates.append(tuple(map(mean, zip(*group))))
        if details:
            print(day, len(group), fmt(dates[-1]))
    pooled = tuple(map(mean, zip(*dates)))
    print(
        "dates", len(dates), "MAE", fmt(pooled), "savings", fmt(x - pooled[0] for x in pooled[1:])
    )
    if details:
        for i in [1, 2]:
            print(
                "W/T/L vs",
                "EH"[i - 1],
                *(sum((x[0] > x[i]) - (x[0] < x[i]) == j for x in flat) for j in (-1, 0, 1)),
            )
        print("within 20", sum(row[0] <= 20 for row in flat))
        if len(dates) > 1:
            for day, dropped in zip(by_date, dates):
                print(
                    "omit",
                    day,
                    fmt(mean(x[i] - x[0] for x in dates if x is not dropped) for i in range(1, 6)),
                )


def main(folder):
    traces = load(folder)
    for seconds in (0, -10, 10):
        rows = list(forecasts(traces, seconds * US))
        print("clock", seconds, "prefix checks", len(rows))
        print("key outer full away outcome errors X E H earlier D trend")
        for f, q, errors in rows:
            print(f.key, int(f.outer), int(f.full), int(f.away), q, fmt(errors) or "-")
        for label, panel in (("primary", [r for r in rows if r[0].outer]), ("pursuit", rows)):
            report(label, panel, not seconds)
            if not seconds:
                report("full", [r for r in panel if r[0].full])
                report("away", [r for r in panel if r[0].away])
                report("first", unique(panel, lambda f, q, e: (f.key[:5], f.run)))
                report(
                    "distinct", unique((r for r in panel if r[2]), lambda f, q, e: (f.key[:5], q))
                )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
