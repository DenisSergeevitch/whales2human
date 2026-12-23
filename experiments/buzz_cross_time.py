"""T-884. Retrospective onset reconstruction. See buzz-cross-time-plan.md."""
import argparse
import csv
import hashlib
import io
import zipfile
from bisect import bisect_left
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path
from statistics import mean, median

import numpy as np
import rdata

STEP = 60000


def ms(x):
    return round(Decimal(str(x))*1000)


@dataclass
class Estimate:
    tag: str
    row: int
    edge: int
    estimate: int
    crossing: bool
    end_utc: int
    count: int = 0
    target: int | None = None
    line: int | None = None
    rotated: float | None = None

    @property
    def day(self):
        return self.tag[:-1]

    def hit(self, guess, tolerance=1000):
        return int(self.target is not None and abs(guess-self.target) <= tolerance)


def candidates(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != (
            "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"):
        raise ValueError("Expected S148M")
    m = rdata.read_rda(path)["mtab"]
    counts = defaultdict(Counter)
    estimates = []
    assert m.index.is_unique and m.Tag_ID.nunique() == 28
    for tag, g in m.groupby("Tag_ID", observed=True):
        totals = counts[period(tag)]
        offsets, raw_n, raw_b = g[["sfromtot", "nBUZZ", "BUZZ_prop"]].to_numpy(
            dtype=float, na_value=np.nan).T
        edges = list(map(ms, offsets))
        assert all(y-x == STEP for x, y in zip(edges, edges[1:]))
        valid = (np.isfinite(raw_n) & (raw_n >= 0)
                 & (raw_n == np.floor(np.where(np.isfinite(raw_n), raw_n, 0)))
                 & np.isfinite(raw_b) & (raw_b >= 0) & (raw_b <= 60))
        totals["all"] += len(g)
        totals["known single"] += int(sum(raw_n == 1))
        totals["edge"] += 2
        for j in range(1, len(g)-1):
            if not valid[j-1:j+2].all():
                totals["invalid"] += 1
            elif tuple(raw_n[j-1:j+2]) != (0, 1, 0):
                totals["other counts"] += 1
            elif ms(raw_b[j-1]) or not 0 < ms(raw_b[j]) < STEP:
                totals["other time"] += 1
            else:
                cross = ms(raw_b[j+1]) > 0
                totals["cross" if cross else "contained"] += 1
                estimates.append(Estimate(tag, int(g.index[j]), edges[j],
                                          STEP-ms(raw_b[j]), cross,
                                          ms(g.Start_UTC.iloc[j+1])+STEP))
    for year, count in sorted(counts.items()):
        print("selection", year, dict(count))
    return estimates


def period(tag):
    return max(0, int(tag[2:4])-15)  # 0 before 2016, 1 in 2016, 2 in 2017


def attach(rows, path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != (
            "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5"):
        raise ValueError("Expected S101B Data Sheet 1")
    starts = defaultdict(list)
    with zipfile.ZipFile(path) as archive, archive.open("IsojunnoMiller_2018_btab.csv") as f:
        for line, r in enumerate(csv.DictReader(io.TextIOWrapper(f, newline="")), 2):
            if r["ind"] not in ("", "NA"):
                starts[r["ind"]].append((ms(r["sfromtot"]), line))
    for events in starts.values():
        events.sort()
    for q in rows:
        events = starts[q.tag]
        lo = bisect_left(events, (q.edge,))
        hi = bisect_left(events, (q.edge+STEP,))
        q.count = hi-lo
        if q.count == 1:
            t, q.line = events[lo]
            q.target = t-q.edge


def assess(label, rows, typical):
    if not rows:
        print(label, "empty")
        return
    days = sorted({q.day for q in rows})
    tags = {q.tag for q in rows}
    errors = [abs(q.estimate-q.target) for q in rows if q.count == 1]
    print(label, "n days tags missing multiple", len(rows), len(days), len(tags),
          sum(q.count == 0 for q in rows), sum(q.count > 1 for q in rows),
          "hits 100 1000 2000 ms", *(sum(q.hit(q.estimate, t) for q in rows)
                                    for t in (100, 1000, 2000)),
          "median midpoint hits", sum(q.hit(typical) for q in rows),
          sum(q.hit(STEP//2) for q in rows),
          "matched mean median ms", *([round(mean(errors), 3), median(errors)] if errors else []))
    print("exact", sum(q.hit(q.estimate, 0) for q in rows))
    if label == "contained" and errors:
        bad = max((q for q in rows if q.count == 1), key=lambda q: abs(q.estimate-q.target))
        print("control worst tag row line guess actual ms",
              bad.tag, bad.row, bad.line, bad.estimate, bad.target)
    if label == "contained":
        return
    spaced, last = [], {}
    by_tag = defaultdict(list)
    for q in rows:
        by_tag[q.tag].append(q)
        if q.tag not in last or q.edge-last[q.tag] >= 3*STEP:
            spaced.append(q)
            last[q.tag] = q.edge
    for pool in by_tag.values():
        if len(pool) > 1:
            # Each other estimate occurs once at this target over all nonzero shifts.
            for q in pool:
                q.rotated = sum(q.hit(v.estimate) for v in pool if v is not q)/(len(pool)-1)
    rot = [q for q in rows if q.rotated is not None]
    print("rotation n actual expected", len(rot), sum(q.hit(q.estimate) for q in rot),
          round(sum(q.rotated for q in rot), 6), "spaced n hits", len(spaced),
          sum(q.hit(q.estimate) for q in spaced))
    rates = []
    for day in days:
        here = [q for q in rows if q.day == day]
        rest = [q for q in rows if q.day != day]
        print(day, "n hits", len(here), sum(q.hit(q.estimate) for q in here))
        if rest:
            rates.append(mean(q.hit(q.estimate) for q in rest))
    if rates:
        print("delete range", min(rates), max(rates))
    if errors:
        worst = max((q for q in rows if q.count == 1), key=lambda q: abs(q.estimate-q.target))
        print("worst matched tag row line guess actual ms",
              worst.tag, worst.row, worst.line, worst.estimate, worst.target)


def overlap(rows, path):
    """Read only primary keys, clocks and line locators from T-878."""
    events = {(q.tag, q.row): q for q in rows if q.crossing}
    seen = set()
    counts = defaultdict(Counter)
    with path.open() as f:
        if f.readline().strip() != "guard shift ms 60000 0":
            raise ValueError("Expected original T-878 --details output")
        for line in f:
            if line.startswith("guard shift"):
                break
            if not line.startswith("row 1"):
                continue
            _, a, b, t, index, _, source, *_ = line.split()
            key = "sw17_"+a, int(index)
            assert key not in seen and a[:3] == b[:3] and a != b
            seen.add(key)
            tally = counts[a[:3]]
            tally["cases"] += 1
            if key in events:
                q = events[key]
                tally["crossings"] += 1
                tally["by t"] += int(q.end_utc <= int(t))
                tally["same line"] += int(q.line == int(source))
    if len(seen) != 190:
        raise ValueError("Need all 190 primary T-878 test rows")
    for day in sorted(counts):
        print("T-878", day, dict(counts[day]))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("minutes", type=Path)
    ap.add_argument("buzz", type=Path)
    ap.add_argument("--details", action="store_true")
    ap.add_argument("--depth", type=Path, help="Optional original T-878 --details output")
    args = ap.parse_args()
    rows = candidates(args.minutes)
    attach(rows, args.buzz)
    train = [q.target for q in rows if q.crossing and period(q.tag) == 0 and q.count == 1]
    typical = median(train)
    print("training targets and median ms", len(train), typical)
    for year in (0, 1, 2):
        sample = [q for q in rows if period(q.tag) == year]
        print("period", year)
        assess("cross", [q for q in sample if q.crossing], typical)
        assess("contained", [q for q in sample if not q.crossing], typical)
    if args.depth:
        overlap(rows, args.depth)
    if args.details:
        print("row tag R_row crossing guess_ms target_ms csv_line n_targets shifted_hit")
        for q in rows:
            print("row", q.tag, q.row, int(q.crossing), q.estimate,
                  q.target, q.line, q.count, q.rotated)


if __name__ == "__main__":
    main()
