"""Post hoc. Could any smaller common odds increase have helped these forecasts?"""

import math
import runpy
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from pathlib import Path
from random import Random
from statistics import mean, median, quantiles

jo = runpy.run_path(str(Path(__file__).with_name("join_order.py")))
S, MS, Q = jo["S"], jo["MS"], jo["STEP"]
NAMES = ("first", "first+100", "second", "second+100", "reset")


def visible(calls, t):
    on = [x for x in calls if x.wearer and not x.disputed and t - S <= x.start < t]
    return (
        bool(on),
        any(x.start + 100 * MS < t for x in on),
        any(len(x.times) > 1 and x.times[1] < t for x in on),
        any(len(x.times) > 1 and x.times[1] + 100 * MS < t for x in on),
        any(
            x.wearer
            and not x.disputed
            and len(x.times) > 1
            and t - S <= x.times[1] + 100 * MS < t
            for x in calls
        ),
    )


def subsets(weights, k):
    """Coefficients of product (1 + w x), up to degree k."""
    v = [1.0] + [0.0] * k
    for w in weights:
        v = [1.0] + [b + w * a for a, b in zip(v, v[1:])]
    return v


def distribution(weights, flags, k):
    yes, no = [
        subsets([w for w, z in zip(weights, flags) if z == val], k)
        for val in (True, False)
    ]
    masses = [x * y for x, y in zip(yes, reversed(no))]
    scale = sum(masses)
    return [(j, m / scale) for j, m in enumerate(masses) if m]


def batches(days, data, complete):
    for tag, calls, pool in data:
        end = max(x.end for x in calls)
        barriers = [x.start for x in calls if x.disputed] + [
            x.end for x in calls if x.wearer and not x.complete
        ]
        times = sorted({(v.age - 1) // Q * Q for v in pool if v.event and v.age > Q})
        for a in times:
            sample = []
            for v in pool:
                if v.age <= a or (v.event is None and v.age < a + Q):
                    continue
                t = v.b.end + a
                if complete and (
                    t + Q >= end or any(v.b.end < u <= t + Q for u in barriers)
                ):
                    continue
                w = jo["weights"](calls, v, a)
                flags = visible(calls, t)
                assert flags[0] == (w[5] > w[2]) and flags[3] == (w[3] > w[2])
                sample.append((v.age <= a + Q, w[2], flags))
            k = sum(r[0] for r in sample)
            if not k:
                continue
            for base in ("flat", "history"):
                weights = [1.0 if base == "flat" else r[1] for r in sample]
                for i, name in enumerate(NAMES):
                    z = [r[2][i] for r in sample]
                    hits = sum(r[0] and b for r, b in zip(sample, z))
                    yield days[tag], base, name, k, hits, distribution(weights, z, k)


def score(rows, b):
    # ln E exp(b H) and its derivative. No fitted weight is used for prediction.
    gain = slope = 0.0
    for factor, h, dist in rows:
        terms = [(j, p * math.exp(b * j)) for j, p in dist]
        total = sum(p for j, p in terms)
        gain += factor * (b * h - math.log(total))
        slope += factor * (h - sum(p * j for j, p in terms) / total)
    return gain, slope


def ceiling(rows):
    if score(rows, 0)[1] <= 0:
        return 0.0
    if all(h == dist[-1][0] for _, h, dist in rows):
        return sum(-f * math.log(dist[-1][1]) for f, h, dist in rows)
    lo, hi = 0.0, 1.0
    while score(rows, hi)[1] > 0:
        hi *= 2
    for _ in range(38):
        mid = (lo + hi) / 2
        if score(rows, mid)[1] > 0:
            lo = mid
        else:
            hi = mid
    g, s = score(rows, lo)
    return g + (hi - lo) * s  # upper tangent, up to rounding


def report(data):
    print(
        "panel base flag returns informative hits expected slope gain2 ceiling minSlopeOmit maxSlopeOmit"
    )
    for panel in ("earlier", "later"):
        for base in ("flat", "history"):
            for name in NAMES:
                rows = defaultdict(list)
                for d, r, n, k, h, dist in data:
                    if (d in jo["DEV"]) == (panel == "earlier") and (r, n) == (
                        base,
                        name,
                    ):
                        rows[d].append((k, h, dist))
                terms = []
                actual = opportunities = informative = 0
                expected = 0.0
                slopes = []
                for d, batch in sorted(rows.items()):
                    events = sum(k for k, _, _ in batch)
                    hits = sum(h for _, h, _ in batch)
                    e = sum(j * p for _, _, dist in batch for j, p in dist)
                    slopes.append((hits - e) / events)
                    terms.extend(
                        (1 / (events * len(rows)), h, dist)
                        for _, h, dist in batch
                        if len(dist) > 1
                    )
                    actual += hits
                    expected += e
                    opportunities += events
                    informative += sum(k for k, _, dist in batch if len(dist) > 1)
                    if name == "second+100" and base == "flat":
                        print("day", d, events, hits, f"{e:.6f}", f"{slopes[-1]:+.7f}")
                if name == "second+100":
                    pooled = [(1 / opportunities, h, dist) for _, h, dist in terms]
                    print(
                        "pooled",
                        panel,
                        base,
                        *(
                            f"{z:+.8f}"
                            for z in (
                                score(pooled, 0)[1],
                                score(pooled, math.log(2))[0],
                                ceiling(pooled),
                            )
                        ),
                    )
                omits = [mean(slopes[:i] + slopes[i + 1 :]) for i in range(len(rows))]
                assert abs(mean(slopes) - score(terms, 0)[1]) < 1e-10
                print(
                    panel,
                    base,
                    name,
                    opportunities,
                    informative,
                    actual,
                    f"{expected:.6f}",
                    *(
                        f"{x:+.8f}"
                        for x in (
                            mean(slopes),
                            score(terms, math.log(2))[0],
                            ceiling(terms),
                            min(omits),
                            max(omits),
                        )
                    ),
                )


def timing_reference(rows, days, data):
    """Post hoc split of the censored parent's tag-level expectation."""
    counts = defaultdict(Counter)
    gaps, lags = [], []
    for tag, batches in jo["groups"](data, lambda part: part[0]):
        day = counts[days[tag]]
        waits = [w for _, _, pool in batches for w in pool]
        calls = sorted(
            (c for c in rows if c.tag == tag and c.wearer and not c.disputed),
            key=lambda c: (c.start, c.line),
        )
        onsets = [c.start for c in calls]

        def cue(t):
            j = bisect_right(onsets, t)
            if not j or onsets[j - 1] <= t - S:
                return None
            if j > 1 and onsets[j - 2] > t - S:
                day["multiple"] += 1
            return calls[j - 1]

        for w in waits:
            if not w.event:
                continue
            # Include the event's own wait. Every eligible wait has equal weight.
            size = present = before = 0
            for other in waits:
                if other.age < w.age:
                    continue
                size += 1
                t = other.b.end + w.age
                a = cue(t)
                if a:
                    present += 1
                    before += a.times[1] > t + 2 * MS
            day["expected"] += present / size
            day["early_expected"] += before / size
            b = w.event
            a = cue(b.start)
            if not a:
                continue
            early = a.times[1] > b.start + 2 * MS
            tie = abs(a.times[1] - b.start) <= 2 * MS
            lag = b.start - a.start
            lags.append(lag)
            gaps.append(a.times[1] - a.start)
            shared = any(abs(s - u) <= MS for s in b.times for u in a.times)
            day.update(
                cued=1,
                early=early,
                shared=shared,
                early_shared=early and shared,
                tie_shared=tie and shared,
                coincident=lag == 0,
            )
            for limit in (10, 50, 100):
                day[limit] += early and lag <= limit * MS

    def show(label, c):
        e = c["expected"]
        before = c["early_expected"]
        scaled = c["cued"] * before / e if e else 0
        print(
            "reference",
            label,
            c["cued"],
            c["early"],
            f"{e:.6f}",
            f"{before:.6f}",
            f"{scaled:.6f}",
        )
        return c["early"] / c["cued"] - before / e if c["cued"] else 0

    print("reference date cued early expected_cued expected_early scaled_early")
    for d, c in sorted(counts.items()):
        show(d, c)
    all_days = sum(counts.values(), Counter())
    show("all", all_days)
    omissions = [show("omit-" + d, all_days - counts[d]) for d in sorted(counts)]
    print("omit range, observed minus expected share", min(omissions), max(omissions))
    print(
        "multiple comparisons, ties at onset, shared, early shared, ambiguous shared, early <=10/50/100 ms",
        *(
            all_days[k]
            for k in [
                "multiple",
                "coincident",
                "shared",
                "early_shared",
                "tie_shared",
                10,
                50,
                100,
            ]
        ),
    )
    # Descriptive whole-date resampling of the pooled share contrast.
    rng = Random(564)
    dates = [counts[d] for d in sorted(counts)]
    draws = []
    for _ in range(20000):
        batch = rng.choices(dates, k=len(dates))
        if not any(c["cued"] for c in batch):
            continue
        observed = sum(c["early"] for c in batch) / sum(c["cued"] for c in batch)
        reference = sum(c["early_expected"] for c in batch) / sum(
            c["expected"] for c in batch
        )
        draws.append(observed - reference)
    cuts = quantiles(draws, n=40, method="inclusive")
    print("date bootstrap", len(dates), len(draws), cuts[0], cuts[-1])
    # Each onset delay is equally likely at each first gap under permutation.
    ordered = sorted(lags)
    print("permutation mean", mean(bisect_left(ordered, g - 2 * MS) for g in gaps))


def clocks(rows, days, data):
    """Keep the actual A of the parent event fixed when moving to grid time."""
    tally = defaultdict(Counter)
    bounds = defaultdict(Counter)
    for tag, group in jo["groups"](data, lambda x: x[0]):
        a = [x for x in rows if x.tag == tag and x.wearer and not x.disputed]
        pulses = [x.pulse for x in a if x.pulse is not None]
        ref = median(pulses) if len(pulses) >= 10 else None
        clicks = sorted(t for x in a for t in x.times)
        day = tally["earlier" if days[tag] in jo["DEV"] else "later"]
        for _, calls, pool in group:
            for v in pool:
                if not v.event:
                    continue
                t = v.event.start
                issue = v.b.end + (v.age - 1) // Q * Q
                assert issue > v.b.end
                on = [x for x in a if t - S < x.start <= t]
                delayed = visible(calls, issue)[3]
                if not on:
                    day["grid only"] += delayed
                    continue
                last = max(on, key=lambda x: x.start)
                first = last.start < issue
                second = len(last.times) > 1 and last.times[1] < issue
                timely = second and last.times[1] + 100 * MS < issue
                clean = not jo["marker"](v.event, ref, clicks)
                assert len(on) == 1 and len(last.times) > 1
                lead = t - last.times[1]
                for sample in ["all", "screen"] if clean else ["all"]:
                    bounds[sample, days[tag]].update(
                        n=1,
                        before=lead < -2 * MS,
                        tie=abs(lead) <= 2 * MS,
                        after=lead > 2 * MS,
                        positive=lead > 0,
                        ready=lead > 100 * MS,
                        grid=timely,
                    )
                if v.event.line in (1692, 3217, 3703):
                    print(
                        "example",
                        v.b.line,
                        last.line,
                        v.event.line,
                        "ms before return, issue A1 A2",
                        *(
                            f"{(t - u) / MS:.3f}"
                            for u in (issue, last.start, last.times[1])
                        ),
                    )
                day.update(
                    {
                        "parent": 1,
                        "multiple": int(len(on) > 1),
                        "first": first,
                        "second": second,
                        "confirmed": timely,
                        "any confirmed": delayed,
                        "screened": clean,
                        "screened confirmed": clean and timely,
                    }
                )
    print(
        "bound sample date n B_before_A2 ambiguous B_after_A2 A2_visible A2_plus_100_visible scheduled"
    )
    for sample in ("all", "screen"):
        by_date = {d: c for (s, d), c in bounds.items() if s == sample}
        for key in ("earlier", "later", "all", "without061"):
            by_date[key] = sum(
                (
                    c
                    for (s, d), c in bounds.items()
                    if s == sample
                    and (
                        key == "all"
                        or (key == "earlier" and d in jo["DEV"])
                        or (key == "later" and d not in jo["DEV"])
                        or (key == "without061" and d != "2015-03-02")
                    )
                ),
                Counter(),
            )
        for d, c in sorted(by_date.items()):
            print(
                "bound",
                sample,
                d,
                *(c[k] for k in "n before tie after positive ready grid".split()),
            )
    for name, counts in sorted(tally.items()):
        print("timing", name, dict(sorted(counts.items())))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    days, rows = jo["source"](Path(sys.argv[1]))
    data = jo["parent"](rows, days, False)
    clocks(rows, days, data)
    timing_reference(rows, days, data)
    for complete in (False, True):
        print("Require full span", complete)
        report(list(batches(days, data, complete)))
