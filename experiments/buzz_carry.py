"""T-181. Screen within-event runs and cross-check the other S23 tags."""
import csv
import hashlib
import io
import math
import sys
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

MINUTE = 60000
TRIO = {"sw05_199a", "sw05_199b", "sw05_199c"}


def ms(r, field="sfromtot"):
    return round(1000 * float(r[field]))


def read(minutes, events):
    if hashlib.sha256(minutes.read_bytes()).hexdigest() != (
            "a799d02b8ef790b66005969f33911f926817a714216d50e3bd691a710e8e6797"):
        raise ValueError("Expected S23 CSV")
    if hashlib.sha256(events.read_bytes()).hexdigest() != (
            "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5"):
        raise ValueError("Expected S101B ZIP")
    bins, marks, rates = defaultdict(dict), defaultdict(list), defaultdict(list)
    with minutes.open(newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            seq = bins[r["tagid"]]
            assert ms(r) not in seq and r["buzz"] in ("0", "1")
            seq[ms(r)] = (i, int(r["buzz"]), r["experiment"] == "Baseline")
    with zipfile.ZipFile(events) as z:
        for name, dest in (("btab", marks), ("ltab", rates)):
            with z.open("IsojunnoMiller_2018_"+name+".csv") as raw:
                for r in csv.DictReader(io.TextIOWrapper(raw)):
                    k = r["ind"]
                    if k not in bins:
                        continue
                    t = ms(r)
                    rate = r.get("clickrate", "NA")
                    dest[k].append((t, t+ms(r, "duration"), r[""],
                                    math.nan if rate == "NA" else float(rate)))
    return bins, marks, rates


def screen(t, event, rates):
    start, end, _, _ = event
    prev_end = None
    segment = []
    possible = 0
    hits = []
    for x, y, loc, hz in rates:
        if not start <= x < end:
            continue
        if prev_end is None or abs(prev_end-x) > 1:
            segment = []
        prev_end = y
        if not (0 < y-x <= 510 and y <= end and math.isfinite(hz)):
            segment = []
            continue
        segment.append((x, loc, hz > 5))
        if len(segment) < 6 or not t <= segment[-2][0] < t+MINUTE:
            continue
        possible += 1
        fast = [r[2] for r in segment]
        if fast[-4:] == [False, False, True, True] and any(
                a and b for a, b in zip(fast[:-5], fast[1:-4])):
            hits.append(segment[-2][:2])
    return possible, hits


def audit(bins, marks, rates):
    screens = defaultdict(Counter)
    summaries = defaultdict(Counter)
    for k, series in sorted(bins.items()):
        events = sorted(marks[k])
        local = sorted(rates[k])
        first, last = events[0][0], events[-1][0]
        starts = {t: int(any(t <= x < t+MINUTE for x, *_ in events)) for t in series}
        totals = defaultdict(Counter)
        for t, (i, flag, base) in sorted(series.items()):
            overlap = [r for r in events if r[0] < t+MINUTE and r[1] > t]
            for label, include in (("all", True), ("baseline", base),
                                   ("span", first <= t and t+MINUTE <= last)):
                if not include:
                    continue
                c = totals[label]
                c["n"] += 1
                c["flag only"] += flag > starts[t]
                c["start only"] += flag < starts[t]
                c["overlap errors"] += flag != bool(overlap)
                if t-MINUTE in starts and t+MINUTE in starts:
                    c["interior"] += 1
                    for offset in (-1, 0, 1):
                        c[offset] += flag != starts[t+offset*MINUTE]
            group = "trio" if k in TRIO else "other"
            if flag and not overlap:
                print("no overlap", k, i, t)
            if overlap and not starts[t]:
                assert len(overlap) == 1
                n, hits = screen(t, overlap[0], local)
                for kind in (group, k):
                    screens[kind][flag, "hit" if hits else "miss" if n else "unscored"] += 1
                    if n >= 27:
                        screens[kind][flag, "long"] += 1
                        screens[kind][flag, "long hit"] += int(bool(hits))
                print("carry", k, i, flag, overlap[0][2], n, hits)
        for label, c in totals.items():
            summaries[group, label].update(c)
            print("bins", k, label, dict(c))
    for key, counts in summaries.items():
        print("total", *key, dict(counts))
    for key, counts in screens.items():
        print("screen", key, dict(counts))


if __name__ == "__main__":
    audit(*read(Path(sys.argv[1]), Path(sys.argv[2])))
