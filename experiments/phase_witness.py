"""T02 #303. Pair on B alone, then ask whether the same A cue is observable."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from itertools import accumulate
from pathlib import Path
from statistics import mean, median

MS = 1_000_000
SECOND = MS*1000
# Right tag, left minus right offset in ns (#217), drift magnitude
# in tenths of a millisecond per hour (#295, a stress test only).
CLOCK = {"sw119a": ("sw119b", 1870160800000, 488),
         "sw078a": ("sw078c", 2466837950000, 3356),
         "sw090a": ("sw090b", 1449713750000, 203)}
PIN = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"


def log(*args):
    print(*args, file=sys.stderr)


def ns(x):
    return round(Decimal(x)*SECOND)


@dataclass(frozen=True)
class Row:
    rec: str
    line: int
    role: int
    gaps: tuple
    times: tuple

    def target(self, k):
        return self.gaps[k-1] if len(self.gaps) >= k else None


def read(root):
    f = root/"S01/sperm-whale-dialogues.csv"
    if hashlib.sha256(f.read_bytes()).hexdigest() != PIN:
        raise ValueError("Expected the pinned S01 file")
    tags, events = defaultdict(list), defaultdict(list)
    keep = set(CLOCK) | {item[0] for item in CLOCK.values()}
    with f.open(encoding="utf-8-sig", newline="") as stream:
        for line, item in enumerate(csv.DictReader(stream), 2):
            rec = item["REC"]
            if rec[:6] not in keep:
                continue
            gaps = tuple(ns(item[f"ICI{j}"]) for j in range(1, int(item["nClicks"])))
            t = tuple(accumulate(gaps, initial=ns(item["TsTo"])))
            b = Row(rec, line, int(item["Whale"]), gaps, t)
            tags[rec[:6]].append(b)
            events[rec].extend((z, b, i) for i, z in enumerate(t))
    return tags, events


@dataclass(frozen=True)
class Cue:
    b: Row
    k: int
    a: Row
    j: int
    sign: int


def local(b, k, events):
    p, g = b.gaps[k-3:k-1]
    if min(p, g) < 30*MS or max(p, g) > 300*MS or 5*max(p, g) > 6*min(p, g):
        return "irregular"
    l, r = b.times[k-2:k]
    others = [(t, a, i) for t, a, i in events[b.rec] if a.line != b.line and l <= t <= r]
    if len(others) != 1:
        return "crowded" if others else "empty"
    (t, a, i), = others
    if min(t-l, r-t) <= 2*MS:
        return "edge"
    if a.role == b.role:
        return "same-role"
    if i == 0 or a.times[i-1] >= l or not 30*MS <= a.gaps[i-1] <= 300*MS:
        return "prior"
    return Cue(b, k, a, i+1, int(2*t > l+r)-int(2*t < l+r))


def first(rows, events):
    for b in rows:
        for k in range(3, len(b.times)+1):
            item = local(b, k, events)
            if isinstance(item, Cue):
                yield item
                break


def partner(left, k, tags, direction=0, pivot=0, shift=0):
    tag = left.rec[:6]
    other, lag, rate = CLOCK[tag]

    def fits(a, b):
        if min(len(a.times), len(b.times)) < k:
            return False
        # In either search direction the drift is a function of the left onset.
        change = direction*rate*(a.times[0]-pivot)/36_000_000
        if abs(a.times[0]-b.times[0]-lag-shift*SECOND-change) > 100*MS:
            return False
        return all(abs(x-y) <= MS for x, y in zip(a.gaps[:k-1], b.gaps[:k-1]))

    hits = [b for b in tags[other] if fits(left, b)]
    if len(hits) != 1:
        return "multiple" if hits else "none"
    if sum(fits(a, hits[0]) for a in tags[tag]) != 1:
        return "reverse"
    return hits[0]


@dataclass
class Pair:
    cue: Cue
    right: Row
    observed: Cue | str
    stage: str

    @property
    def linked(self):
        return self.stage in ("flip", "same")

    def fields(self):
        c, v = self.cue, self.observed
        obs = (v.a.line, v.j, v.sign) if isinstance(v, Cue) else (None,)*3
        return (c.b.line, self.right.line, c.k, c.a.line, c.j, c.sign, *obs,
                int(self.linked), int(self.stage == "same"), c.b.target(c.k), self.right.target(c.k))


def match(cues, tags, events, direction=0, pivot=0):
    assoc = [(c, partner(c.b, c.k, tags, direction, pivot)) for c in cues]
    uses = Counter(b.line for _, b in assoc if isinstance(b, Row))
    kept, misses = [], Counter()
    for c, b in assoc:
        if isinstance(b, str):
            misses[b] += 1
            continue
        if uses[b.line] > 1:
            misses["reused"] += 1
            continue
        v = local(b, c.k, events)
        if isinstance(v, str):
            stage = v
        elif c.j != v.j:
            stage = "index"
        elif partner(c.a, c.j, tags, direction, pivot) != v.a:
            stage = "prefix"
        else:
            stage = "same" if c.sign == v.sign else "flip"
        kept.append(Pair(c, b, v, stage))
    return kept, dict(misses)


def summary(name, pairs):
    tally = Counter(p.stage for p in pairs)
    log(name, "B", len(pairs), "local", sum(isinstance(p.observed, Cue) for p in pairs),
        "A", sum(p.linked for p in pairs), "full", tally["same"], dict(tally))


def challenge(pairs, tags):
    by_rec = defaultdict(list)
    decoy = Counter()
    for p in pairs:
        c, v = p.cue, p.observed
        by_rec[c.b.rec].append(p)
        for shift in range(-10, 11):
            if shift and isinstance(v, Cue) and v.j == c.j:
                decoy[shift] += partner(c.a, c.j, tags, shift=shift) == v.a
    n = real = moved = 0
    for rec, group in sorted(by_rec.items()):
        summary(rec, group)
        group.sort(key=lambda p: (p.cue.b.times[p.cue.k-1], p.cue.b.line))
        if len(group) >= 2:
            n += len(group)
            for i, p in enumerate(group):
                real += p.stage == "same"
                moved += p.linked and group[i-1].cue.sign == p.observed.sign
    log("rotation n real moved", n, real, moved, "displaced A matches", dict(decoy))
    return n, real, moved


def errors(pairs):
    left, right = [], []
    for pair in pairs:
        c = pair.cue
        y, z = c.b.target(c.k), pair.right.target(c.k)
        if y is None or z is None:
            continue
        p, g = c.b.gaps[c.k-3:c.k-1]
        m = (p+g)/2
        estimates = m, g, m+5*MS*c.sign, m-5*MS*c.sign
        for target, group in ((y, left), (z, right)):
            group.append([abs(e-target)/MS for e in estimates])
    return len(left), [mean(col) for group in (left, right) for col in zip(*group)]


def labels(pairs):
    return {(p.cue.b.line, p.right.line, p.stage) for p in pairs}


def main(root):
    tags, events = read(root)
    all_pairs, losses, rotations = [], [], []
    for tag in CLOCK:
        rows = tags[tag]
        cues = list(first(rows, events))
        pairs, misses = match(cues, tags, events)
        log(tag, "rows", len(rows), "decisions", len(cues), "B misses", misses)
        summary(tag, pairs)
        all_pairs.extend(pairs)
        for p in pairs:
            if p.stage != "same":
                log("failure", p.cue.b.line, p.right.line, p.stage)
            if p.stage in ("prefix", "flip"):
                # After the decision, inspect the two observed A rows.
                c, v = p.cue, p.observed
                da = abs(c.a.times[0]-v.a.times[0]-CLOCK[tag][1])/MS
                dg = max(abs(a-b) for a, b in zip(c.a.gaps[:c.j-1], v.a.gaps[:v.j-1]))/MS
                mids = [(q.a.times[q.j-1]-mean(q.b.times[q.k-2:q.k]))/MS for q in (c,v)]
                log("A diagnostic", c.b.line, "start, max gap, midpoint offsets ms", da, dg, *mids)
        pivot = median(p.cue.b.times[0] for p in pairs)
        for d in (-1, 1):
            new, missing = match(cues, tags, events, d, pivot)
            summary(f"{tag} drift {d:+d}", new)
            log("changed (B pair, stage)", sorted(labels(pairs) ^ labels(new)), "B misses", missing)
        rotations.append(challenge(pairs, tags))
        n, mae = errors(pairs)
        log(tag, "scored", n, "missing either", len(pairs)-n, "MAE", *mae)
        if n:
            losses.append(mae)
    summary("pooled", all_pairs)
    log("rotation totals", *(sum(col) for col in zip(*rotations)))
    log("equal date MAE (M G phase reverse) for left then right", *(mean(col) for col in zip(*losses)))
    largest = Counter(p.cue.b.rec[:6] for p in all_pairs).most_common(1)[0][0]
    selected = [p for p in all_pairs if p.cue.b.rec.startswith(largest)]
    for rec in sorted({p.cue.b.rec for p in selected}):
        summary("omit "+rec, [p for p in selected if p.cue.b.rec != rec])
    for pair in sorted(all_pairs, key=lambda p: p.cue.b.line):
        print(*("NA" if v is None else v for v in pair.fields()), sep="\t")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
