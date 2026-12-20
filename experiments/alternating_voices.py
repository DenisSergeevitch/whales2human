"""Retrospective pulse-interval check for the 144 scored windows in PR #24."""
import argparse
import csv
import hashlib
import math
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal as D
from itertools import accumulate
from pathlib import Path
from statistics import mean, median

S01 = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
S19A = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
WINDOWS = "985dcf4f103ed2815475af9726ba799135ff06539b3f1c42df35befb9940d149"
DAYS = {"sw106a": "2014-04-16", "sw114a": "2014-04-24", "sw119a": "2014-04-29",
        "sw061b": "2015-03-02", "sw078a": "2015-03-19", "sw085a": "2015-03-26",
        "sw090a": "2015-03-31"}
PARTITIONS = {"ABAB": (0, 2, 1, 3), "AABB": (0, 1, 2, 3), "ABBA": (0, 3, 1, 2)}
FAILURES = ("missing", "multiple", "count", "intervals", "insufficient IPI")


def rows(path, sha):
    if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
        raise ValueError(f"Wrong release for {path.name}, see SOURCES.md")
    with path.open(newline="", encoding="utf-8-sig") as f:
        for n, r in enumerate(csv.DictReader(f), 1):
            if r["REC"][:6] in DAYS:
                yield n, r


def intervals(row):
    return tuple(D(row[f"ICI{k}"]) for k in range(1, int(row["nClicks"])))


@dataclass(frozen=True)
class Call:
    row: int
    role: int
    start: D
    gaps: tuple


@dataclass(frozen=True)
class Window:
    rec: str
    calls: tuple
    errors: tuple

    @property
    def day(self):
        return DAYS[self.rec[:6]]

    @property
    def ids(self):
        return tuple(c.row for c in self.calls)


def selected(path):
    """Rebuild the corrected #24 sample from S01 only. Never import a PR branch."""
    groups = defaultdict(list)
    for n, r in rows(path, S01):
        groups[r["REC"]].append(Call(n, int(r["Whale"]), D(r["TsTo"]), intervals(r)))
    result = []
    for rec, group in groups.items():
        seq = sorted(group, key=lambda c: (c.start, c.row))
        counts = Counter(c.start for c in seq)
        for i in range(len(seq) - 3):
            calls = tuple(seq[i:i+4])
            old, b, a, target = calls
            if not (old.role == a.role != b.role and min(a.role, b.role) > 0):
                continue
            if not a.gaps or a.start - old.start > 16:
                continue
            t = a.start + a.gaps[0]
            if any(counts[c.start] != 1 for c in (old, b, a)):
                continue
            if not all(visible(c, nxt.start, t) for c, nxt in ((old, b), (b, a))):
                continue
            if target.start <= t:
                continue
            # Score only the immediate, measurable B within the original horizon.
            if (target.role != b.role or counts[target.start] != 1 or not target.gaps
                    or target.start - t > 5):
                continue
            errors = tuple(abs(math.log(float(b.gaps[0]*c.gaps[0]/target.gaps[0]**2)))/2
                           for c in (b, a, old))
            result.append(Window(rec, calls, errors))
    result.sort(key=lambda w: w.ids)
    ids = "".join(",".join(map(str, w.ids)) + "\n" for w in result)
    if len(result) != 144 or hashlib.sha256(ids.encode()).hexdigest() != WINDOWS:
        raise ValueError("Scored row IDs differ from the pinned #24 sample")
    return result


def visible(call, successor, t):
    marks = [x for x in accumulate(call.gaps, initial=call.start) if x <= t]
    return len(marks) >= 2 and marks[-1] < successor


def measure(row):
    """Two summaries in ms. Do not fill a missing early pulse with a later one."""
    pulses = [D(row[f"IPI{i}"] or "0") for i in range(1, 41)]
    good = [x for x in pulses if x.is_finite() and x > 0 and x != 65535]
    full = median(good) if len(good) >= 3 else None
    first = pulses[:3]
    clean = (all(x.is_finite() and 1 <= x <= 7 for x in first)
             and max(first)-min(first) <= D("0.30"))
    return full, median(first) if clean else None


def link(w, index):
    hits = [index.get((w.rec, c.start), []) for c in w.calls]
    if any(not h for h in hits):
        return "missing", None, None
    if any(len(h) != 1 for h in hits):
        return "multiple", None, None
    pairs = list(zip(w.calls, (h[0] for h in hits)))
    if any(int(r["nClicks"]) != 1 + len(c.gaps) for c, r in pairs):
        return "count", None, None
    if any(intervals(r) != c.gaps for c, r in pairs):
        return "intervals", None, None
    full, early = zip(*(measure(r) for c, r in pairs))
    if None in full:
        return "insufficient IPI", None, None
    return "linked", full, early if None not in early else None


def partition(values):
    """At most one of the three partitions can satisfy the separation rule."""
    for name, order in PARTITIONS.items():
        x, y, u, v = (values[k] for k in order)
        if (max(abs(x-y), abs(u-v)) <= D("0.05")
                and min(abs(i-j) for i in (x, y) for j in (u, v)) > D("0.10")):
            return name
    return "none"


def repeats(values):
    return abs(values[0]-values[2]), abs(values[1]-values[3])


def label(values):
    if partition(values) == "ABAB":
        return "supported"
    return "discordant" if max(repeats(values)) > D("0.10") else "unresolved"


def by_date(items):
    days = defaultdict(list)
    for w, v in items:
        days[w.day].append(v)
    return sorted(days.items())


def deletion(values):
    if len(values) < 2:
        return "NA"
    loo = [mean(values[:i]+values[i+1:]) for i in range(len(values))]
    return f"{min(loo):.6f} to {max(loo):.6f}"


def compare(title, items):
    print("\n" + title, len(items), "windows,", len({w.rec for w, _ in items}), "REC,",
          len({i for w, _ in items for i in w.ids}), "distinct calls")
    print("date n ABAB AABB ABBA discordant unresolved")
    rates = []
    for day, vv in by_date(items):
        counts = Counter(map(partition, vv))
        labels = Counter(map(label, vv))
        print(day, len(vv), *(counts[p] for p in PARTITIONS),
              labels["discordant"], labels["unresolved"])
        rates.append([counts[p]/len(vv) for p in PARTITIONS])
    print("Partitions", dict(Counter(partition(v) for w, v in items)),
          "labels", dict(Counter(label(v) for w, v in items)))
    for j, role in enumerate("AB"):
        delta = [repeats(v)[j] for w, v in items]
        print(role, "within 0.05 / above 0.10", sum(d <= D(".05") for d in delta),
              sum(d > D(".10") for d in delta))
    discordant = {(w.ids[j], w.ids[j+2]) for w, v in items
                  for j, delta in enumerate(repeats(v)) if delta > D(".10")}
    print("Distinct discordant repeats", len(discordant))
    print("Equal-date support", *(f"{mean(x):.6f}" for x in zip(*rates)))
    if rates:
        for j, key in enumerate(PARTITIONS):
            if j:
                gains = [r[0]-r[j] for r in rates]
                print("Gain vs", key, f"{mean(gains):.6f}", "delete one", deletion(gains))


def losses(name, windows):
    means = []
    for day, vals in by_date((w, w.errors) for w in windows):
        means.append(tuple(map(mean, zip(*vals))))
        if name == "Supported":
            print(name, day, len(vals), *(f"{x:.6f}" for x in means[-1]))
    print(name, len(windows), "windows,", len(means), "dates, errors B/current/previous",
          *(f"{mean(x):.6f}" for x in zip(*means)))
    for j, model in ((1, "current"), (2, "previous")):
        gain = [m[j]-m[0] for m in means]
        print("B gain vs", model, "delete one", deletion(gain))


def run(dialogues, retagged, details):
    windows = selected(dialogues)
    index = defaultdict(list)
    for _, r in rows(retagged, S19A):
        index[r["REC"], D(r["TsTo"])].append(r)
    linked, common, early, excluded = [], [], [], []
    reasons = Counter()
    for w in sorted(windows, key=lambda w: w.ids[2]):
        why, full, first = link(w, index)
        reasons[why] += 1
        if full is None:
            excluded.append(w)
        else:
            linked.append((w, full))
            if first is not None:
                common.append((w, full))
                early.append((w, first))
        if details:
            print("cue", w.ids[2], why, *(f"{partition(v)}/{label(v)}" if v else "-"
                                         for v in (full, first)))
    print("Window exclusions", {k: reasons[k] for k in FAILURES})
    print("Unlinked by date", dict(sorted(Counter(w.day for w in excluded).items())))
    compare("All measured", linked)
    compare("Common, full", common)
    compare("Common, first three", early)
    print("Label transitions", dict(Counter((label(a), label(b)) for (_, a), (_, b)
                                            in zip(common, early, strict=True))))
    for group in ("supported", "discordant"):
        example = next(((w.ids, tuple(map(str, v))) for w, v in linked if label(v) == group), None)
        print("Example", group, example)
    losses("All", windows)
    losses("Linked", [w for w, _ in linked])
    losses("Unlinked", excluded)
    supported = [w for w, v in linked if label(v) == "supported"]
    print("Supported REC, unique calls and B wins",
          len({w.rec for w in supported}), len({i for w in supported for i in w.ids}),
          sum(w.errors[0] < w.errors[1] for w in supported))
    losses("Supported", supported)

    # Post hoc check for shared calls. Order uses cue time, never the IPI scores.
    seen, disjoint = set(), []
    for w, v in sorted(linked, key=lambda pair: (pair[0].rec, pair[0].calls[2].start)):
        if seen.isdisjoint(w.ids):
            seen.update(w.ids)
            disjoint.append((w, v))
    compare("Post hoc, no call reused", disjoint)

    # A candidate pair might require one source to produce overlapping calls.
    # For this post hoc diagnostic only, inspect full durations after scoring.
    clean = []
    blocked = Counter()
    for w, values in linked:
        ends = [c.start + sum(c.gaps) for c in w.calls]
        if all(ends[i] < w.calls[i+1].start for i in range(3)):
            clean.append((w, values))
        for key, (a, b, c, d) in PARTITIONS.items():
            if ends[a] >= w.calls[b].start or ends[c] >= w.calls[d].start:
                blocked[key] += 1
    print("Within-pair overlaps", {k: blocked[k] for k in PARTITIONS})
    compare("Post hoc, all four calls separate", clean)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("dialogues", type=Path)
    p.add_argument("retagged", type=Path)
    p.add_argument("--details", action="store_true")
    args = p.parse_args()
    run(args.dialogues, args.retagged, args.details)
