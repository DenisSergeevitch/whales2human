"""T-150. Predict the position of the fastest half-second in a feeding buzz."""

import argparse
import csv
import hashlib
import io
from bisect import bisect_left
from collections import Counter, defaultdict
from dataclasses import dataclass
from math import isfinite
from pathlib import Path
from statistics import fmean
from zipfile import ZipFile

SHA = "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5"


def clock(hms):
    h, m, s = map(int, hms.split(":"))
    return 1000 * (3600 * h + 60 * m + s)


# UTC on the attachment date, counting past midnight. See S101T.
ATTACH = dict(zip(("sw17_182a", "sw17_182b", "sw17_186a", "sw17_186b"),
                  map(clock, ("17:00:35", "17:17:16", "17:03:51", "23:08:53"))))
# Recording origins from the minute-table audit in #148 (S148M, S101C).
RECORDING = ATTACH | {"sw17_182a": clock("16:55:53"),
                      "sw17_186b": clock("23:08:58")}
WINDOWS = {
    "182": [("17:36:00", "22:18:00"), ("22:58:01", "24:54:00"),
            ("25:34:01", "27:28:00"), ("28:08:19", "29:39:00")],
    "186": [("23:40:00", "28:12:00"), ("28:52:01", "32:32:00"),
            ("33:12:01", "34:33:00")],
}


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected unmodified Isojunno & Miller Data Sheet 1")
    tables = []
    with ZipFile(path) as archive:
        for table in ("btab", "ltab"):
            groups = defaultdict(list)
            with archive.open(f"IsojunnoMiller_2018_{table}.csv") as f:
                for r in csv.DictReader(io.TextIOWrapper(f, encoding="utf-8-sig")):
                    if r["ind"] in ATTACH:
                        t = round(1000 * float(r["sfromtot"]))
                        end = t + round(1000 * float(r["duration"]))
                        groups[r["ind"]].append((t, end, r))
            for rows in groups.values():
                rows.sort(key=lambda x: x[0])
                assert all(x[0] < y[0] for x, y in zip(rows, rows[1:]))
            tables.append(groups)
    return tables


def position(start, end, row, bins, last, strict):
    if row["filtBool1"] != "TRUE":
        return None, "buzz_quality"
    if (not bins or bins[0][0] != start or bins[-1][1] != end + 10
            or any(a[1] != b[0] for a, b in zip(bins, bins[1:]))):
        return None, "coverage"
    accepted = []
    for t, stop, r in bins:
        if stop - t != 500:
            continue
        if r["filtBool1"] != "TRUE":
            if strict:
                return None, "bin_quality"
            continue
        rate = float(r["clickrate"])
        if not isfinite(rate):
            return None, "bad_rate"
        accepted.append((rate, t))
    if len(accepted) < 4:
        return None, "too_short"
    peak = max(rate for rate, _ in accepted)
    if peak <= 0:
        return None, "nonpositive"
    times = [t for rate, t in accepted if rate == peak]
    t = times[-1] if last else times[0]
    return (t + 250 - start) / (end - start), "usable"


@dataclass(frozen=True)
class Buzz:
    key: str
    tag: str
    start: int
    end: int
    depth: float
    frac: float | None
    reason: str


def align(tables, origins=RECORDING, shift=0, last=False, strict=False):
    audits, levels = tables
    records = defaultdict(list)
    for tag, on in origins.items():
        if tag.endswith("b"):
            on += shift
        starts = [t for t, _, _ in levels[tag]]
        for start, end, r in audits[tag]:
            i, j = bisect_left(starts, start), bisect_left(starts, end)
            frac, why = position(start, end, r, levels[tag][i:j], last, strict)
            depth = float(r["depth_mean"]) if r["depth_mean"] != "NA" else float("nan")
            records[tag].append(Buzz(r[""], tag, on + start, on + end, depth, frac, why))
    return records


@dataclass(frozen=True)
class Case:
    window: int
    older: Buzz
    recent: Buzz
    donor: Buzz
    target: Buzz

    @property
    def base(self):
        return (self.older.frac + self.recent.frac) / 2

    def error(self, prediction):
        return 100 * abs(self.target.frac - min(1., max(0., prediction)))

    def adjust(self, source):
        return self.base + (source - self.base) / 4

    def errors(self):
        p = self.adjust(self.donor.frac)
        return (self.error(self.base), self.error(p), self.error(self.recent.frac),
                self.error(2 * self.base - p), self.error(self.adjust(.5)))


def forecast(records, pair, baseline_only=False):
    cases, tally = [], Counter()
    tags = [f"sw17_{pair}{letter}" for letter in "ab"]
    windows = WINDOWS[pair][:1] if baseline_only else WINDOWS[pair]
    for a, b in (tags, tags[::-1]):
        tally["audited"] += len(records[b])
        for w, (lo, hi) in enumerate(windows, 1):
            start, stop = clock(lo), clock(hi)
            for target in records[b]:
                t = target.start
                if not start <= t < stop:
                    continue
                tally["starts"] += 1
                # No filter on target quality, duration or depth before assignment.
                history = [v for v in records[b] if v.start >= start and
                           0 <= t - v.end <= 1_800_000 and v.frac is not None]
                if len(history) < 2:
                    tally["short_history"] += 1
                    continue
                donors = [v for v in records[a] if v.start >= start and
                          30_000 <= t - v.end <= 600_000 and v.frac is not None]
                if not donors:
                    tally["no_donor"] += 1
                    continue
                donor = max(donors, key=lambda v: v.end)
                c = Case(w, *history[-2:], donor, target)
                reason = "crosses_stop" if target.end >= stop else target.reason
                tally[reason] += 1
                cases.append((c, reason))
    tally["outside"] = tally["audited"] - tally["starts"]
    return sorted(cases, key=lambda x: x[0].target.start), tally


def rotations(cases):
    # Each distinct donor gets each other donor's mark once across nonzero
    # cyclic shifts. All reuses of a donor receive the same replacement.
    groups = defaultdict(dict)
    for c in cases:
        groups[c.window, c.donor.tag][c.donor.key] = c.donor.frac
    errors, movable = [], 0
    for c in cases:
        group = groups[c.window, c.donor.tag]
        others = [x for k, x in group.items() if k != c.donor.key]
        movable += bool(others)
        errors.append(fmean(c.error(c.adjust(x)) for x in others or [c.donor.frac]))
    return fmean(errors), movable


def fmt(values):
    return " ".join(f"{v:.4f}" for v in values)


def gains(cases):
    return [e[0] - e[1] for e in (c.errors() for c in cases)]


def report(name, cases):
    if not cases:
        print(name, "unscorable")
        return None
    delta = gains(cases)
    wins = sum(x > 1e-10 for x in delta)
    lost = sum(x < -1e-10 for x in delta)
    scores = list(map(fmean, zip(*(c.errors() for c in cases))))
    null, movable = rotations(cases)
    donors = {c.donor.key for c in cases}
    print(name, len(cases), len(donors), wins, len(cases)-wins-lost, lost,
          movable, fmt([*scores, null, fmean(delta)]))
    return fmean(delta)


def assignments(linked, scored_only=False):
    return {c.target.key: (c.window, c.older.key, c.recent.key, c.donor.key, reason)
            for c, reason in linked if not scored_only or reason == "usable"}


def compare_clocks(original, corrected, details):
    for scored_only in (False, True):
        old = assignments(original, scored_only)
        new = assignments(corrected, scored_only)
        common = old.keys() & new.keys()
        same = sum(old[key] == new[key] for key in common)
        histories = sum(old[key][:3] != new[key][:3] for key in common)
        donors = sum(old[key][3] != new[key][3] for key in common)
        print("clock comparison", "scored" if scored_only else "issued",
              "old", len(old), "same", same, "changed", len(common) - same,
              "history/window", histories, "donor", donors,
              "lost", len(old.keys() - new.keys()), "added", len(new.keys() - old.keys()),
              "corrected", len(new))
    if details:
        print("clock changes target old(window older recent donor status)",
              "corrected(window older recent donor status)")
        old, new = assignments(original), assignments(corrected)
        for key in sorted(old.keys() | new.keys()):
            if old.get(key) != new.get(key):
                print("clock", key, old.get(key), new.get(key))


def run(tables, label, origins=RECORDING, details=False, near=False,
        baseline_only=False, **options):
    records = align(tables, origins, **options)
    if label == "main":
        latest = {v.key: v.frac for group in align(tables, origins, last=True).values()
                  for v in group}
        original = align(tables, ATTACH) if origins == RECORDING else None
    results, drops = [], []
    for pair in WINDOWS:
        linked, counts = forecast(records, pair, baseline_only)
        rows = [c for c, reason in linked if reason == "usable"
                and (not near or abs(c.recent.depth - c.donor.depth) <= 100)]
        if label == "main":
            print(pair, dict(counts), "target peak ties",
                  sum(c.target.frac != latest[c.target.key] for c in rows))
            if original is not None:
                original_cases, _ = forecast(original, pair)
                compare_clocks(original_cases, linked, details)
            if details:
                print("window older recent donor target lag_s history% adjusted%",
                      "observed% errors(history adjusted last opposite midpoint)")
                for c, reason in linked:
                    print(c.window, c.older.key, c.recent.key, c.donor.key, c.target.key,
                          (c.target.start - c.donor.end) / 1000,
                          fmt([100*c.base, 100*c.adjust(c.donor.frac)]),
                          fmt([100*c.target.frac, *c.errors()]) if reason == "usable" else reason)
        gain = report(f"{label}-{pair}", rows)
        if gain is None:
            continue
        results.append(gain)
        if label == "main":
            for letter in "ab":
                report("receiver-" + pair + letter,
                       [c for c in rows if c.target.tag.endswith(letter)])
            leave = []
            for donor in sorted({c.donor.key for c in rows}):
                kept = [c for c in rows if c.donor.key != donor]
                if kept:
                    leave.append((fmean(gains(kept)), donor))
            if leave:
                print(pair, "omit donor min/max", min(leave), max(leave))
            drops.extend(g - gain for g, _ in leave)
    if len(results) == 2:
        gain = fmean(results)
        print(label, "equal-pair gain", fmt([gain]))
        if drops:
            print("equal-pair omission range", fmt([gain + min(drops)/2, gain + max(drops)/2]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("zip", type=Path)
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--attachment-clock", action="store_true",
                        help="replay the original analysis with attachment times")
    args = parser.parse_args()
    tables = read(args.zip)
    origins = ATTACH if args.attachment_clock else RECORDING
    print("Clock", "attachment" if args.attachment_clock else "recording")
    print("Group scores donors wins ties losses movable MAE percentage points",
          "(history adjusted last opposite midpoint rotation) gain")
    run(tables, "main", origins, details=args.details)
    run(tables, "latest-tie", origins, last=True)
    run(tables, "all-full-bins-pass", origins, strict=True)
    run(tables, "b-10s", origins, shift=-10000)
    run(tables, "b+10s", origins, shift=10000)
    run(tables, "within-100m", origins, near=True)
    run(tables, "before-runs", origins, baseline_only=True)


if __name__ == "__main__":
    main()
