"""Check T-119's peak counts against the released bins, then replay its forecast."""

import argparse
import csv
import io
import math
import sys
import zipfile
from bisect import bisect_left
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from itertools import groupby, pairwise
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))  # Sibling in isolated mode.
import buzz_peaks as parent

EPS = 1e-6  # Seconds at a shared edge, e.g. btab rows 1253 and 1254.


@dataclass(frozen=True)
class Bin:
    row: int
    start: float
    width: float
    rate: float
    good: bool


@dataclass(frozen=True)
class Reading:
    peaks: int          # A rise and fall, complete half-seconds only.
    maximum: float      # Largest rate in a complete half-second.
    one_click: bool     # The published maximum comes from one click in 10 ms.
    steps: int          # Falls after a flat stretch in a decline.
    edge: int           # A fall from the initial full-bin level.


def rows(archive, table):
    with archive.open(f"IsojunnoMiller_2018_{table}.csv") as f:
        yield from enumerate(csv.DictReader(io.TextIOWrapper(f, newline="")), 2)


def near(a, b):
    return abs(a - b) <= EPS


def exclude(row, bins, uses):
    if not bins:
        return "absent"
    if any(uses[b.row] > 1 for b in bins):
        return "ambiguous"
    start = float(row["sfromtot"])
    end = start + float(row["duration"]) + .01
    if (not near(bins[0].start, start) or not near(bins[-1].start + bins[-1].width, end)
            or any(not near(a.start + a.width, b.start) for a, b in pairwise(bins))):
        return "incomplete"
    if not 0 < bins[0].width <= .5 + EPS or any(not near(b.width, .5) for b in bins[1:]):
        return "width"
    if sum(near(b.width, .5) for b in bins) < 3:
        return "short"
    if (row["rMax"] == "NA" or row["repChange"] == "NA"
            or any(not math.isfinite(b.rate) or b.rate < 0 for b in bins)):
        return "missing"
    return None


def triples(x):
    return zip(x, x[1:], x[2:])


def peaks(x):
    """A plateau counts once, only if lower values bracket the entire run."""
    levels = [a for a, _ in groupby(x)]
    return sum(a < b > c for a, b, c in triples(levels))


def falls(x):
    """First decline after a rise OR tie. A step down can count even without a rise."""
    return sum(a <= b > c for a, b, c in triples(x))


def measure(row, bins, stats):
    z = [b.rate for b in bins]
    x = [b.rate for b in bins if near(b.width, .5)]
    count, rate = int(row["repChange"]), float(row["rMax"])
    top, interior = max(x), peaks(x)
    # Any extra fall either starts on the first level or follows a level
    # reached by a decline. Only the latter has a higher full bin on its left.
    runs = [(level, len(list(group))) for level, group in groupby(x)]
    step = sum(a > b > c and length > 1 for (a, _), (b, length), (c, _) in triples(runs))
    edge = int(len(runs) > 1 and runs[0][0] > runs[1][0]
               and (runs[0][1] > 1 or (len(z) > len(x) and z[0] <= x[0])))
    if falls(z) != interior + edge + step:
        raise ValueError(f"Unaccounted peak at {row['']}")
    one = (rate > top and near(bins[0].width, .01) and near(z[0], rate)
           and near(z[0] * bins[0].width, 1))
    clean = all(b.good for b in bins)
    stats.update(
        reported=count, peaks=interior, edge=edge, steps=step, with_steps=step > 0,
        all_good=clean, good_steps=clean and step > 0, good_agree=clean and count == interior,
        agree=count == interior, higher=count > interior, bound=count > (len(z)+1)//2,
        strict=count == sum(a < b > c for a, b, c in triples(x)),
        endpoints=count == peaks([-1, *x, -1]), partial=count == peaks(z),
        falls=count == falls(z), full_falls=count == falls(x),
        rises=count == falls(z[::-1]), full_rises=count == falls(x[::-1]),
        no_rise=count > 0 and all(a >= b for a, b in pairwise(z)),
        same_max=near(rate, top), above=rate > top, below=rate < top,
        from_partial=rate > top and near(rate, z[0]), one_click=one,
        fine_one=one and row["filtBool1"] == "TRUE",
        good_above=any(b.good and b.rate > rate + EPS for b in bins),
        all_bad_lower=rate < top and not any(b.good for b in bins),
        clean_max=clean and near(rate, max(z)), clean_full=clean and near(rate, top),
        bins_used=len(bins), clicks=sum(round(b.width*b.rate) for b in bins))
    return Reading(interior, top, one, step, edge)


def audit(path, details):
    # parent.read checked the release digest. Read only the two CSVs.
    streams, events = defaultdict(list), defaultdict(list)
    skipped = 0
    with zipfile.ZipFile(path) as archive:
        for i, r in rows(archive, "ltab"):
            rate = math.nan if r["clickrate"] == "NA" else float(r["clickrate"])
            streams[r["ind"]].append(Bin(i, float(r["sfromtot"]), float(r["duration"]),
                                         rate, r["filtBool1"] == "TRUE"))
        for i, r in rows(archive, "btab"):
            if r["ind"] == "NA":
                if any(value != "NA" for key, value in r.items() if key):
                    raise ValueError(f"Unidentified buzz at {i}")
                skipped += 1
            else:
                events[r["ind"]].append((i, r))
    print("btab empty rows", skipped)
    if streams.keys() != events.keys():
        raise ValueError("Different tag inventories")
    if details:
        print("check btab id ltab_first ltab_last reported peaks falls rMax full_max "
              "one_click steps edge all_good no_rise")
    print("tag buzzes bins absent short missing checked agree falls same_max above below")
    readings = {}
    totals = defaultdict(Counter)
    for tag in sorted(events):
        paired = tag in parent.CORRECTION
        bins = sorted(streams[tag], key=lambda b: b.start)
        times = [b.start for b in bins]
        links, uses = [], Counter()
        for i, row in sorted(events[tag], key=lambda pair: float(pair[1]["sfromtot"])):
            start = float(row["sfromtot"])
            # Assign by start in [start,end). The extra 10 ms is for coverage only.
            end = start + float(row["duration"])
            series = bins[bisect_left(times, start-EPS):bisect_left(times, end-EPS)]
            links.append((i, row, series))
            uses.update(b.row for b in series)
        stats = Counter(tags=1, buzzes=len(links), bins=len(bins),
                        unused=len(bins)-len(uses), reused=sum(n > 1 for n in uses.values()))
        shifted = []
        for i, row, series in links:
            key = row[""]
            reason = exclude(row, series, uses)
            if reason:
                stats[reason] += 1
                if details:
                    print("omit", i, key, reason, *[b.row for b in series if uses[b.row] > 1])
                continue
            z = [b.rate for b in series]
            reported = int(row["repChange"])
            stats["checked"] += 1
            if falls(z) != reported:
                print("formula exception", i, key, reported, falls(z))
            if not paired:
                stats["falls"] += falls(z) == reported
                continue
            if any(not near(b.width*b.rate, round(b.width*b.rate)) for b in series):
                raise ValueError(f"Nonintegral detection count at {i}")
            if key in readings:
                raise ValueError(f"Repeated buzz ID at {i}")
            m = readings[key] = measure(row, series, stats)
            shifted.append((reported, falls(z), float(row["rMax"]), m.maximum))
            if details:
                print("check", i, key, series[0].row, series[-1].row, reported, m.peaks,
                      falls(z), f"{float(row['rMax']):.4f}", m.maximum, int(m.one_click),
                      m.steps, m.edge, int(all(b.good for b in series)),
                      int(all(a >= b for a, b in pairwise(z))))
        for a, b in zip(shifted, shifted[1:] + shifted[:1]):
            stats["decoy_count"] += a[0] == b[1]
            stats["decoy_max"] += near(a[2], b[3])
        if paired:
            print(tag, *(stats[k] for k in ("buzzes", "bins", "absent", "short", "missing",
                                           "checked", "agree", "falls", "same_max", "above", "below")))
        totals["paired" if paired else "other"].update(stats)
    for label, stats in totals.items():
        print(label, dict(stats))
    return readings


def shared(cases, readings):
    """Require both previous series. Never request the target's recount."""
    kept = []
    for c in cases:
        missing = [b.key for b in (c.p, c.a) if b.key not in readings]
        if missing:
            print("omit forecast", c.b.key, "no recount for", *missing)
        else:
            kept.append(c)
    return kept


def usage(cases, readings):
    print("usage day role uses unique (each following pair also shows uses and unique buzzes)")
    for day in sorted({c.b.day for c in cases}):
        group = [c for c in cases if c.b.day == day]
        for role, marks in [("A", [c.a for c in group]), ("P", [c.p for c in group])]:
            counts = Counter(b.key for b in marks)
            print("usage", day, role, len(marks), len(counts), end="")
            for label, condition in [
                ("peaks", lambda b, m: b.peaks != m.peaks),
                ("steps", lambda b, m: m.steps > 0),
                ("max", lambda b, m: b.rate != m.maximum),
                ("above", lambda b, m: b.rate > m.maximum),
                ("one_click", lambda b, m: m.one_click),
            ]:
                keys = {b.key for b in marks if condition(b, readings[b.key])}
                print("", label, sum(counts[k] for k in keys), len(keys), end="")
            print()
        both = sum(c.a.peaks != readings[c.a.key].peaks and c.p.peaks != readings[c.p.key].peaks
                   for c in group)
        print("both counts changed", day, both)


def challenge(cases, models, losses):
    for day in (parent.JUL1, parent.JUL5):
        group = [c for c in cases if c.b.day == day]
        uses = Counter(c.a.key for c in group)
        for key, n in uses.items():
            if n == max(uses.values()):
                parent.report(f"omit {key} x{n}", cases, losses, lambda c: c.a.key != key)
        for tag in parent.ON[day]:
            parent.report("omit " + tag, cases, losses, lambda c: c.b.tag != tag)
        # Reflect the *unclipped* update around the context forecast.
        x = np.array([c.x() for c in group])
        base, full = [a + x[:, :len(b)] @ b for a, b in models[1:]]
        target = np.sqrt([c.b.pitch for c in group])
        error = np.clip(2*base - full, 0, 1) - target
        print("mirror", day, f"{parent.weights(group) @ (error**2):.10f}")
    first = {}
    for c in cases:
        first.setdefault(c.a.key, c.b.key)
    for label, keep in [("first", lambda c: c.b.key == first[c.a.key]),
                        ("fine A", lambda c: c.a.fine),
                        ("buffer P", lambda c: c.b.start - c.p.end >= 30),
                        ("P after A", lambda c: c.p.start > c.a.end)]:
        parent.report(label, cases, losses, keep)
        for day in (parent.JUL1, parent.JUL5):
            parent.report(label+" "+day, cases, losses, lambda c: c.b.day == day and keep(c))


def refit(train, test, readings, roles, rate, details):
    def change(b, role):
        if role not in roles and rate == "original":
            return b
        m = readings[b.key]
        maximum = {"original": b.rate, "cap": min(b.rate, m.maximum), "full": m.maximum}[rate]
        return replace(b, peaks=m.peaks if role in roles else b.peaks, rate=maximum)

    def revise(cases):
        return [replace(c, p=change(c.p, "P"), a=change(c.a, "A")) for c in cases]

    print("counts", roles or "original", "maximum", rate, "cases", len(test))
    training, cases = revise(train), revise(test)
    models = [parent.fit(training, n) for n in (10, 20, 21)]
    parent.report("train", training, parent.predict(training, models, details))
    losses = parent.predict(cases, models, details)
    parent.breakdown(cases, losses)
    parent.report("test", cases, losses)
    if rate == "original":
        parent.rotations(cases, models[-1], losses)
        if roles == "AP":
            challenge(cases, models, losses)


def replay(records, readings, details):
    groups = [parent.select(records, day, details=details)
              for day in (parent.TRAIN, parent.JUL1, parent.JUL5)]
    train, test = groups[0], groups[1] + groups[2]
    print("original T-119")
    models = [parent.fit(train, n) for n in (10, 20, 21)]
    parent.report("parent", test, parent.predict(test, models, details))
    train, common = shared(train, readings), shared(test, readings)
    usage(train + common, readings)
    for rate in ("original", "cap", "full"):
        for roles in ("", "AP"):
            refit(train, common, readings, roles, rate, details)
    for roles in ("A", "P"):
        refit(train, common, readings, roles, "original", details)
    refit(train, test, readings, "A", "original", details)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--details", action="store_true", help="List checks, exclusions and case errors")
    parser.add_argument("--audit-only", action="store_true", help="Stop before forecasting")
    args = parser.parse_args()
    records = parent.read(args.archive, test=True)
    readings = audit(args.archive, args.details)
    if not args.audit_only:
        replay(records, readings, args.details)
