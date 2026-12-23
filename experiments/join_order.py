"""T02. Separate the order of two starts from their proximity. Standard library."""

import argparse
import csv
import hashlib
import math
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from itertools import accumulate, groupby, product, takewhile
from pathlib import Path
from statistics import mean, median

S = 10**16  # exact units for the recorded decimal seconds
MS, STEP = S // 1000, S // 4
CAP = 60 * S
DEV = {
    "2014-04-16",
    "2014-04-24",
    "2014-04-29",
    "2015-03-02",
    "2015-03-19",
    "2015-03-26",
    "2015-03-31",
}


def ticks(s):
    v = Decimal(s) * S
    assert v == int(v)
    return int(v)


@dataclass
class Call:
    line: int
    tag: str
    role: tuple
    wearer: bool | None
    gaps: tuple
    n: int
    times: tuple
    pulse: Decimal | None
    disputed: bool = False

    @property
    def start(self):
        return self.times[0]

    @property
    def end(self):
        return self.times[-1]

    @property
    def complete(self):
        return self.n <= 40 and self.n == len(self.times)


@dataclass
class Wait:
    b: Call
    age: int
    event: Call | None
    due: int | None

    def pace(self, age):
        return (
            2
            if self.due is not None and abs(self.b.end + age - self.due) <= S // 2
            else 1
        )


def groups(seq, key):
    for k, g in groupby(sorted(seq, key=key), key):
        yield k, list(g)


def source(root):
    pins = Path(__file__).with_name("join-order.sha256").read_text().splitlines()
    dates, by_tag = {}, defaultdict(set)
    rows = []
    for entry in pins:
        digest, path = entry.split()
        if hashlib.sha256((root / path).read_bytes()).hexdigest() != digest:
            raise ValueError("Unexpected checksum for " + path)
        with (root / path).open(encoding="utf-8-sig", newline="") as file:
            for line, r in enumerate(csv.DictReader(file), 2):
                k = r["codaNUM2018"]
                if path.startswith("S01/"):
                    d, m, y = r["Date"].replace("/", "-").split("-")
                    dates[k] = f"{int(y):04d}-{int(m):02d}-{int(d):02d}"
                    continue
                tag = r["Tag"]
                if k in dates:
                    by_tag[tag].add(dates[k])
                n = int(r["nClicks"])
                gaps = tuple(ticks(r[f"ICI{i}"]) for i in range(1, min(n, 41)))
                times = tuple(
                    accumulate(
                        takewhile(lambda v: v > 0, gaps), initial=ticks(r["TsTo"])
                    )
                )
                ipi = [Decimal(r[f"IPI{i}"] or 0) for i in range(1, 41)]
                valid = [x for x in ipi if x > 0 and x != 65535]
                w = {"1.0": True, "0.0": False, "": None}[r["Focal"].strip()]
                rows.append(
                    Call(
                        line,
                        tag,
                        (r["REC"].strip(), r["Whale"].strip()),
                        w,
                        gaps,
                        n,
                        times,
                        median(valid) if valid else None,
                    )
                )
    days = {tag: day for tag, (day,) in by_tag.items()}
    assert len(days) == 23 and len(rows) == 3933
    for _, batch in groups(rows, lambda x: (days[x.tag], x.n)):
        for a in batch:
            if a.wearer:
                for b in batch:
                    if a.tag != b.tag and all(
                        abs(u - v) <= 2 * MS for u, v in zip(a.gaps, b.gaps)
                    ):
                        a.disputed = b.disputed = True
    print(
        "source",
        len(rows),
        "tags",
        len(days),
        "dates",
        len(set(days.values())),
        "disputed",
        sum(x.disputed for x in rows),
    )
    assert sum(x.disputed for x in rows) == 457
    return days, rows


def intervals(rows, flow, frozen):
    """#548 selection at 36fade3c. Keep disputed next starts as censors in the new test."""
    for tag, tag_rows in groups(rows, lambda x: x.tag):
        if not any(x.wearer for x in tag_rows):
            flow["no wearer"] += len(tag_rows)
            continue
        assert all(x.wearer is not None for x in tag_rows)
        bad = [x for x in tag_rows if x.disputed]
        blocked = [x.end for x in tag_rows if x.wearer and not x.complete]
        clusters = []
        right = -1
        for r in sorted(tag_rows, key=lambda x: (x.start, x.line)):
            if not clusters or r.start > right + 30 * S:
                clusters.append([])
            clusters[-1].append(r)
            right = max(right, r.end)
        for calls in clusters:
            right = max(x.end for x in calls)
            for _, voice in groups(
                [x for x in calls if not x.wearer], lambda x: x.role
            ):
                pool = []
                for j, b in enumerate(voice):
                    if not b.complete:
                        flow["incomplete"] += 1
                        continue
                    target = voice[j + 1] if j + 1 < len(voice) else None
                    stop = min(b.end + CAP, right)
                    if target and target.start > stop:
                        target = None
                    if target:
                        stop = target.start
                    for t in blocked + [r.start for r in bad]:
                        if b.end < t < stop:
                            stop, target = t, None
                    if any(x.start <= b.end and x.end >= b.end - CAP for x in bad):
                        flow["disputed"] += 1
                    elif target and target.disputed and frozen:
                        flow["disputed"] += 1
                    elif target and target.start <= b.end:
                        flow["own overlap"] += 1
                    elif any(t <= b.end < t + 3 * S for t in blocked):
                        flow["blocked"] += 1
                    elif stop <= b.end:
                        flow["no follow-up"] += 1
                    else:
                        if target and target.disputed:
                            target = None
                        prior = voice[j - 1] if j else None
                        due = None
                        if (
                            prior
                            and not prior.disputed
                            and b.start - prior.start <= CAP
                        ):
                            due = 2 * b.start - prior.start
                        flow["event" if target else "censored"] += 1
                        pool.append(Wait(b, stop - b.end, target, due))
                if pool:
                    yield tag, calls, pool


def parent(rows, days, frozen):
    flow = Counter()
    data = list(intervals(rows, flow, frozen))
    print("frozen" if frozen else "target censor", dict(sorted(flow.items())))
    n = o = 0
    e = []
    by_day = defaultdict(Counter)
    for tag, batch in groups(data, lambda g: g[0]):
        ts = sorted(
            r.start for r in rows if r.tag == tag and r.wearer and not r.disputed
        )
        group = [v for _, _, waits in batch for v in waits]

        def cued(t):
            return int(bisect_right(ts, t) > bisect_right(ts, t - S))

        for v in group:
            if v.event:
                n += 1
                hit = cued(v.event.start)
                o += hit
                risk = [cued(w.b.end + v.age) for w in group if w.age >= v.age]
                e.append(sum(risk) / len(risk))
                by_day[days[tag]].update(returns=1, after=hit, expected=e[-1])
    print(
        "waits returns observed expected",
        n + flow["censored"],
        n,
        o,
        f"{math.fsum(e):.6f}",
    )
    if frozen:
        for d, c in sorted(by_day.items()):
            print("parent", d, c["returns"], c["after"], f"{c['expected']:.6f}")
    assert (n, o, flow["censored"], round(math.fsum(e), 2)) == (
        1617,
        275,
        157 if frozen else 162,
        156.35 if frozen else 156.12,
    )
    print(
        "support tags clusters local_voices voice_clusters",
        len({tag for tag, _, _ in data}),
        len({(tag, g[0].line) for tag, g, _ in data}),
        len({(tag, pool[0].b.role) for tag, _, pool in data}),
        len(data),
    )
    return data


def label(t, onsets, low, high, guard, shift):
    """Signed distance to the unique wearer onset around t, or reason for abstaining."""
    if t - S < low or t + S > high:
        return "edge"
    i = bisect_left(onsets, (t - S - shift,))
    if i == len(onsets) or onsets[i][0] + shift > t + S:
        return "none"
    if i + 1 < len(onsets) and onsets[i + 1][0] + shift <= t + S:
        return "multiple"
    s, flag = onsets[i]
    if flag:
        return "disputed"
    dt = t - s - shift
    return dt if abs(dt) > guard else "ambiguous"


def marker(x, reference, clicks):
    if reference is None or x.pulse is None:
        return "unknown pulse"
    if abs(x.pulse - reference) <= Decimal(".10"):
        return "similar pulse"
    if any(bisect_left(clicks, t - MS) < bisect_right(clicks, t + MS) for t in x.times):
        return "shared mark"
    return ""


def direction(days, rows, data, mode):
    records = []
    dropped = Counter()
    guard = 100 * MS if mode == "guard" else 2 * MS
    shift = {"early": -50 * MS, "late": 50 * MS}.get(mode, 0)
    for tag, pools in groups(data, lambda g: g[0]):
        a = [x for x in rows if x.tag == tag and x.wearer]
        starts = sorted((x.start, x.disputed) for x in a)
        clicks = sorted(t for x in a if not x.disputed for t in x.times)
        pulses = [x.pulse for x in a if not x.disputed and x.pulse is not None]
        signature = median(pulses) if len(pulses) >= 10 else None
        for _, calls, pool in pools:
            low, high = calls[0].start, max(r.end for r in calls)
            for v in pool:
                if not v.event:
                    continue
                dt = label(v.event.start, starts, low, high, guard, shift)
                if isinstance(dt, str):
                    dropped[dt] += 1
                    continue
                if mode == "screen":
                    reason = marker(v.event, signature, clicks)
                    if reason:
                        dropped[reason] += 1
                        continue
                counts = Counter()
                for w in pool:
                    if w.age < v.age:
                        continue
                    delta = label(w.b.end + v.age, starts, low, high, guard, shift)
                    if isinstance(delta, str):
                        continue
                    if (
                        mode == "distance"
                        and (abs(delta) - 1) // STEP != (abs(dt) - 1) // STEP
                    ):
                        continue
                    counts[delta > 0] += 1 if mode == "flat" else w.pace(v.age)
                if len(counts) < 2:
                    dropped["one order"] += 1
                    continue
                y = int(dt > 0)
                p = counts[True] / counts.total()
                gain = y * math.log(2) - math.log1p(p)
                records.append((days[tag], v.b.line, v.event.line, y, p, gain))
    assert len(records) + dropped.total() == 1617
    return records, dict(sorted(dropped.items()))


def sign_tail(values):
    total = sum(values)
    return sum(
        sum(v * s for v, s in zip(values, signs)) >= total - 1e-12
        for signs in product((-1, 1), repeat=len(values))
    ), 2 ** len(values)


def direction_report(records, mode):
    for dev in [True, False]:
        block = [r for r in records if (r[0] in DEV) == dev]
        by_date = []
        for day, items in groups(block, lambda r: r[0]):
            n = len(items)
            obs = sum(r[3] for r in items)
            expect = sum(r[4] for r in items)
            value = mean(r[-1] for r in items)
            by_date.append(((obs - expect) / n, value))
            if mode == "main":
                print("date", day, n, obs, f"{expect:.6f}", f"{value:+.7f}")
        panel = "earlier" if dev else "later"
        if not block:
            print(mode, panel, 0)
            continue
        slopes, gains = zip(*by_date)
        omissions = (
            [mean(gains[:i] + gains[i + 1 :]) for i in range(len(gains))]
            if len(gains) > 1
            else [math.nan]
        )
        print(
            mode,
            panel,
            len(block),
            len(gains),
            sum(g > 0 for g in gains),
            f"{mean(slopes):+.7f} {mean(gains):+.7f} {min(omissions):+.7f} {max(omissions):+.7f}",
            *sign_tail(gains),
        )
        if mode == "main":
            print("miss", min(block, key=lambda r: r[-1]))


def weights(calls, v, age):
    issue = v.b.end + age
    recent = old = seen = False
    short = long = 0
    for c in calls:
        lag = issue - c.start
        if c.disputed or not 0 < lag <= 30 * S or (not c.wearer and c.role == v.b.role):
            continue
        if c.wearer and lag <= S:
            seen = True
        if len(c.times) < 2 or c.times[1] + 100 * MS >= issue:
            continue
        long += 1
        short += lag <= 5 * S
        if c.wearer:
            recent |= lag <= S
            old |= 2 * S < lag <= 3 * S
    history = v.pace(age) * (1 + short) / (1 + long)
    return (
        1,
        v.pace(age),
        history,
        history * (1 + recent),
        history * (1 + old),
        history * (1 + seen),
    )


def loss(weight, hits):
    """Log loss for the observed subset conditional on how many waits end."""
    k = sum(hits)
    if k == len(hits):
        return 0.0
    den = [1.0] + [0.0] * k
    for w in weight:
        for j in range(k, 0, -1):
            den[j] += w * den[j - 1]
    return math.log(den[k]) - sum(math.log(w) for w, y in zip(weight, hits) if y)


def grid(days, data):
    records = []
    flow = Counter()
    for tag, calls, pool in data:
        for v in pool:
            last = (v.age - (1 if v.event else STEP)) // STEP
            flow["positions"] += max(0, last)
            if v.event and not last:
                flow["too early"] += 1
        bins = sorted({(v.age - 1) // STEP for v in pool if v.event and v.age > STEP})
        for j in bins:
            a = j * STEP
            risk = [v for v in pool if v.age > a and (v.event or v.age >= a + STEP)]
            hits = [v.age <= a + STEP and v.event is not None for v in risk]
            k = sum(hits)
            assert k > 0
            flow["sets"] += 1
            flow["tied sets"] += int(k > 1)
            vals = [weights(calls, v, a) for v in risk]
            scores = tuple(loss(w, hits) for w in zip(*vals))
            contrast = (
                k if k < len(risk) and len({w[3] > w[2] for w in vals}) > 1 else 0
            )
            lines = tuple(v.event.line for v, y in zip(risk, hits) if y)
            records.append((days[tag], lines, j, len(risk), k, contrast, *scores))
    assert sum(r[4] for r in records) + flow["too early"] == 1617
    print("grid", dict(flow))
    return records


def grid_report(recs):
    print(
        "grid date returns contrast flat pace history recent old immediate | pace gain activity gain recent gain old gain immediate gain"
    )
    for dev in [True, False]:
        block = [r for r in recs if (r[0] in DEV) == dev]
        table = []
        for day, items in groups(block, lambda r: r[0]):
            n = sum(x[4] for x in items)
            scores = [sum(col) / n for col in zip(*(r[6:] for r in items))]
            b, p, h, r, o, s = scores
            vals = scores + [b - p, p - h, h - r, h - o, h - s]
            table.append((day, vals))
            print("grid", day, n, sum(x[5] for x in items), *(f"{v:.7f}" for v in vals))
        for omit in [False, True] if dev else [False]:
            means = [
                mean(col)
                for col in zip(
                    *(v for day, v in table if not (omit and day == "2015-03-02"))
                )
            ]
            print(
                "grid",
                "omit March 2" if omit else "earlier" if dev else "later",
                *(f"{s:.7f}" for s in means),
            )
        print("grid miss", min(block, key=lambda r: r[8] - r[9]))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("data", type=Path)
    ap.add_argument(
        "--cases", type=Path, help="New private file for the independent check"
    )
    args = ap.parse_args()
    days, rows = source(args.data)
    parent(rows, days, True)
    data = parent(rows, days, False)
    print(
        "order panel returns dates positive_dates mean_slope gain omission_min omission_max tail denominator"
    )
    sets = {}
    for mode in ("main", "flat", "distance", "guard", "early", "late", "screen"):
        records, dropped = direction(days, rows, data, mode)
        print("abstain", mode, dropped)
        direction_report(records, mode)
        sets[mode] = records
    sets["grid"] = grid(days, data)
    grid_report(sets["grid"])
    if args.cases:
        with args.cases.open("x", newline="") as file:
            writer = csv.writer(file)
            for mode, records in sets.items():
                for rec in records:
                    writer.writerow((mode, *rec))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    main()
