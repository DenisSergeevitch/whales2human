"""F05. Audit the source join and replay the original shallow listener rule."""
import argparse
import csv
import sys
from collections import Counter
from dataclasses import dataclass, replace
from decimal import Decimal
from hashlib import sha256
from itertools import accumulate
from pathlib import Path
from statistics import median

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
import listener as f05

TAGS = [views[0] for views in f05.VIEWS]
MS = f05.SECOND // 1000
SAMPLE = f05.SECOND // 10


@dataclass(frozen=True)
class Call:
    row: int
    rec: str
    role: int
    start: int
    count: int
    gaps: tuple
    duration: int

    @property
    def valid(self):
        return self.count == len(self.gaps)+1 and all(x > 0 for x in self.gaps)

    @property
    def times(self):
        return tuple(accumulate(self.gaps, initial=self.start))


def read(root, retagged):
    if retagged:
        path = root / "dswp-2014-2016-retagged-maor-2025.csv"
        if sha256(path.read_bytes()).hexdigest() != (
                "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"):
            raise ValueError("Check S19A version")
    else:
        path = f05.checked(root, "S01/sperm-whale-dialogues.csv")

    def ticks(x):
        return round(Decimal(x) * f05.SECOND)

    calls = {}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for i, r in enumerate(csv.DictReader(stream), 2):
            rec = r["REC"]
            if rec[2:6] not in TAGS:
                continue
            n = int(Decimal(r["nClicks"]))
            role = int(r["Whale"])
            if retagged:
                if r["Tag"] != rec[:6] or r["Focal"] not in {"1.0", "0.0"}:
                    raise ValueError(f"Check attribution at {i}")
                role = 1 if r["Focal"] == "1.0" else 2
            slots = tuple(ticks(r[f"ICI{k}"]) for k in range(1, 41 if retagged else 29))
            c = Call(i, rec, role, ticks(r["TsTo"]), n, slots[:n-1], ticks(r["Duration"]))
            calls[i] = c
            flags = []
            if not c.valid:
                flags.append("invalid count/gaps")
            if any(slots[n-1:]):
                flags.append("nonzero tail")
            if abs(sum(c.gaps)-c.duration) > MS:
                flags.append("duration mismatch")
            if flags:
                print("S19A" if retagged else "S01", i, *flags, "declared", n,
                      "positive slots", sum(x > 0 for x in slots),
                      "residual ms", (sum(c.gaps)-c.duration)/MS)
    valid = [c for c in calls.values() if c.valid]
    # Sharma et al. report 120 kHz DTag audio. This tests the table's
    # resolution, not whether times were interpolated between samples.
    tiny = [(c.row, k) for c in valid for k, g in enumerate(c.gaps, 1)
            if g * 120_000 < f05.SECOND]
    print(path.name, len(calls), "invalid", len(calls)-len(valid),
          "sub-sample gaps", len(tiny), "in rows", len({i for i, _ in tiny}),
          "row and interval", tiny)
    return calls


def audit(a, b, details):
    # Require one neighbour in both directions, even for identical timestamps.
    edges = [(i, j) for i, x in a.items() for j, y in b.items()
             if x.rec[:6] == y.rec[:6] and abs(x.start-y.start) <= MS]
    left, right = Counter(i for i, _ in edges), Counter(j for _, j in edges)
    links = {i: j for i, j in edges if left[i] == right[j] == 1}
    for name, rows, counts, paired in [
        ("S01", a, left, set(links)), ("S19A", b, right, set(links.values()))
    ]:
        missing, ambiguous = sorted(rows.keys()-counts.keys()), sorted(counts.keys()-paired)
        print(name, "unique", len(links), "missing", len(missing), "ambiguous", len(ambiguous))
        if details:
            print("missing", missing, "ambiguous", ambiguous)

    counts = Counter()
    recs = Counter()
    for i, j in links.items():
        x, y = a[i], b[j]
        flags = []
        if x.rec != y.rec:
            recs[x.rec, y.rec] += 1
        if x.start != y.start:
            flags.append("start")
        if (x.role == 1) != (y.role == 1):
            flags.append("focal")
        if x.count != y.count:
            flags.append("length")
        if x.valid and y.valid:
            counts["valid links"] += 1
            if any(abs(u-v) > MS for u, v in zip(x.gaps, y.gaps)):
                flags.append("common gap")
            if min(x.count, y.count) >= 5:
                counts["both five"] += 1
                u, v = x.times[4], y.times[4]
                if u//SAMPLE != v//SAMPLE:
                    flags.append("sample")
                if (u-x.start < 500*MS) != (v-y.start < 500*MS):
                    flags.append("fast")
            elif max(x.count, y.count) >= 5:
                flags.append("five on one side")
        counts.update(flags)
        if flags and details:
            print("different", i, j, flags)
    print("differences", dict(counts), "REC changes", dict(recs))
    return links


def residuals(a, b, links, details):
    counts = Counter()
    by_tag = Counter()
    for i, j in links.items():
        x, y = a[i], b[j]
        if not (x.valid and y.valid and y.count > x.count):
            continue
        counts["longer"] += 1
        extra = [g for g in y.gaps if g <= f05.MS2]
        if tuple(g for g in y.gaps if g > f05.MS2) != x.gaps:
            continue
        counts["exact sequence"] += 1
        if sum(extra) == x.duration - sum(x.gaps):
            counts["exact residual"] += 1
            counts["extra marks"] += len(extra)
            by_tag[x.rec[:6]] += 1
            if details:
                print("residual", i, j, "extra us", [g * 1000/MS for g in extra])
    print("residual test", dict(counts), "rows by tag", dict(by_tag))


def collapse(calls):
    # No look-ahead. Keep the original arrival times, including after a close mark.
    out = {}
    for i, c in calls.items():
        if not c.valid:
            continue
        kept = [c.start]
        for t in c.times[1:]:
            if t - kept[-1] > f05.MS2:
                kept.append(t)
        gaps = tuple(v-u for u, v in zip(kept, kept[1:]))
        out[i] = replace(c, gaps=gaps, count=len(kept))
    return out


def joined(a, b):
    out = a.copy()
    for group, j in [((400, 401, 402), 396), ((902, 903), 892)]:
        first = a[group[0]]
        if not all((a[i].rec, a[i].role) == (first.rec, first.role) for i in group):
            raise ValueError(group)
        times = [t for i in group for t in out.pop(i).times]
        # Compare the occupied cells only, without accepting an impossible count.
        other = accumulate((g for g in b[j].gaps if g), initial=b[j].start)
        error = max(abs(x-y) for x, y in zip(times, other, strict=True))
        print("join", group, j, "clicks", len(times), "max us", error*1000/MS)
        if error > MS or (first.role == 1) != (b[j].role == 1):
            raise ValueError(j)
        gaps = tuple(y-x for x, y in zip(times, times[1:]))
        out[first.row] = replace(first, count=len(times), gaps=gaps, duration=sum(gaps))
    return out


def check_sensors(root, a, b):
    for tag in TAGS:
        year = "14" if tag.startswith("1") else "15"
        path = f05.checked(root, f"S06/sw{year}_{tag}prh10.mat")
        data = loadmat(path, squeeze_me=True, variable_names=["fs", "p", "pitch"])
        if data["fs"] != 10 or data["p"].shape != data["pitch"].shape:
            raise ValueError(tag)
        length = len(data["p"])
        if not all(np.isfinite(data[key]).all() for key in ("p", "pitch")):
            raise ValueError(f"Nonfinite raw samples on {tag}")
        if tag == "061b":
            # Direct check at the published misses and the +1 s replacement.
            for i in (420, 904, 930):
                for shift in (0, 1, 10):
                    k = a[i].times[4]//SAMPLE + shift
                    pitch = np.degrees(data["pitch"][k-9:k+1].mean())
                    delta = median(data["p"][k+196:k+201]) - median(data["p"][k-4:k+1])
                    print("S01 check", i, "sample", k, "shift", shift,
                          f"pitch {pitch:.5f} delta {delta:.5f}")
        for name, calls in [("S01", a), ("S19A", b)]:
            starts = [c.start for c in calls.values() if c.rec[2:6] == tag]
            print(name, tag, "samples", length, "starts outside file",
                  sum(not 0 <= t//SAMPLE < length for t in starts),
                  "at/after buffer", sum(t >= (f05.FLAGS[tag]-30)*f05.SECOND for t in starts))


def run(root, name, calls, details, shift=0, keep_start=False):
    print("==", name)
    events = {}
    for tag in TAGS:
        rows = []
        for c in calls.values():
            if c.rec[2:6] != tag or (not c.valid and not keep_start):
                continue
            times = c.times if c.valid else [c.start]
            rows.append((c.row, c.role, [t+shift*SAMPLE for t in times]))
        selected = f05.select(root, tag, rows, False, details, False)
        events.update((e.row, e) for e in selected)
    f05.score(list(events.values()), details)
    return events


def compare(original, test, links, shifted=False):
    common = {i: links[i] for i in original if links.get(i) in test}
    print("lost original", sorted(original.keys()-common.keys()),
          "added test", sorted(test.keys()-set(common.values())))
    changes = Counter()
    for i, j in common.items():
        x, y = original[i], test[j]
        if x.fast != y.fast:
            print("changed fast", i, j)
        if (x.delta >= 3) != (y.delta >= 3):
            print("changed outcome", i, j)
        if x.features[-2:] != y.features[-2:]:
            print("history change", i, j, x.features[-2:], y.features[-2:])
        if x.fifth//SAMPLE != y.fifth//SAMPLE and not shifted:
            print("sample change", i, j, x.fifth//SAMPLE, y.fifth//SAMPLE)
        changes["sample"] += x.fifth//SAMPLE != y.fifth//SAMPLE
        changes["history"] += x.features[-2:] != y.features[-2:]
        changes["fast"] += x.fast != y.fast
        changes["target"] += int((x.delta >= 3) != (y.delta >= 3))
    print("common", len(common), "changes", dict(changes))


def main(root, details):
    a, b = read(root, False), read(root, True)
    links = audit(a, b, details)
    merged = joined(a, b)
    check_sensors(root, a, b)
    if any(not c.valid for c in a.values()):
        raise ValueError("Unexpected missing S01 slots")
    original = run(root, "S01", a, details)
    for keep in (False, True):
        name = "S19A" + (" retaining invalid starts" if keep else "")
        test = run(root, name, b, details, keep_start=keep)
        compare(original, test, links)

    same = {i: i for i in a}
    compare(original, run(root, "S01 two joins", merged, details), same)
    c = a[3514]
    if sum(c.gaps[:4]) != c.duration:
        raise ValueError(c.row)
    trimmed = a | {3514: replace(c, count=5, gaps=c.gaps[:4])}
    compare(original, run(root, "S01 trim 3514", trimmed, details), same)
    for shift in (-10, -1, 1, 10):
        test = run(root, f"S01 shift {shift:+d} samples", a, details, shift=shift)
        compare(original, test, same, shifted=True)

    residuals(a, b, links, details)
    for name, source, mapping in [("S01", a, same), ("S19A", b, links)]:
        test = run(root, name + " collapse", collapse(source), details)
        compare(original, test, mapping)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    main(args.root, args.details)
