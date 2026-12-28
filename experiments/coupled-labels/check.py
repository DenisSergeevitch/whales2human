"""Independent exact boundary audit. Output private tab-separated case records."""
import argparse
from collections import Counter, defaultdict
import csv
from fractions import Fraction
from hashlib import sha256
from itertools import accumulate, product
from pathlib import Path

PINS = (
    "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
    "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee",
)


def read(path, pin):
    if sha256(path.read_bytes()).hexdigest() != pin:
        raise ValueError(f"unexpected file content in {path}")
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        return dict(enumerate(csv.DictReader(stream), 2))


def series(row):
    gaps = []
    for i in range(1, int(row["nClicks"])):
        raw = row.get(f"ICI{i}")
        if not raw or Fraction(raw) <= 0:
            return ()
        gaps.append(Fraction(raw))
    return tuple(accumulate(gaps, initial=Fraction(row["TsTo"])))


def bounds(tags):
    out = {}
    for row in tags.values():
        label = row["tag"]
        key = label[:2] + label[5:]
        if key in out:
            raise ValueError("ambiguous deployment")
        out[key] = (Fraction(row["on_whale_s"]), Fraction(row["off_whale_s"]))
    return out


def match(r, d, rtimes, dtimes, run):
    """Index complete D pieces by length and a coarse start-time bucket."""
    eps = Fraction(20 if run == "20" else 100, 10**6)
    group = {i: row["REC"] if run == "rec" else row["REC"][:6] for i, row in r.items()}
    index = defaultdict(list)
    for j, seq in dtimes.items():
        if len(seq) < 2 or d[j]["Whale"] != "1":
            continue
        rec = d[j]["REC"]
        key = rec if run == "rec" else rec[:6]
        index[key, len(seq), seq[0] // eps].append(j)

    def pieces(label, part):
        bucket = part[0] // eps
        for k in (bucket-1, bucket, bucket+1):
            for j in index.get((label, len(part), k), ()):
                if all(abs(a-b) <= eps for a, b in zip(part, dtimes[j], strict=True)):
                    yield j

    found, claimed = defaultdict(list), defaultdict(set)
    for i, seq in rtimes.items():
        if r[i]["Focal"] != "1.0" or r[i]["Whale"] != "1":
            continue
        for size in range(2, len(seq)-1):
            left = pieces(group[i], seq[:size])
            right = pieces(group[i], seq[size:])
            for j, k in product(left, right):
                if j != k:
                    found[i].append((j, k, size))
                    claimed[j].add(i)
                    claimed[k].add(i)
    # A competing match on an ambiguous R row also consumes both D rows.
    return {i: m[0] for i, m in found.items() if len(m) == 1
            and all(claimed[j] == {i} for j in m[0][:2])}


def eligible(r, rtimes, limits):
    """Select cues once. The raw click list is invariant under a split."""
    starts = {i: Fraction(row["TsTo"]) for i, row in r.items()}
    times = Counter((row["Tag"], starts[i]) for i, row in r.items())
    blocks = defaultdict(list)
    for i, row in r.items():
        if row["Tag"] != row["REC"][:6]:
            raise ValueError("tag mismatch")
        blocks[row["Tag"], row["REC"], row["Bout"]].append(i)
    for (tag, rec, bout), lines in blocks.items():
        calls = {i: rtimes[i] for i in lines if r[i]["Focal"] == "1.0"}
        if not calls or not all(calls.values()):
            continue
        lo, hi = limits[tag]
        marks = [x for seq in calls.values() for x in seq]
        cues = {}
        for i in lines:
            t = starts[i]
            if (r[i]["Focal"] == "0.0" and times[tag, t] == 1
                    and lo <= t-7 and t+4 < hi and any(t-7 < x < t for x in marks)):
                cues[i] = t
        if cues:
            yield calls, cues


def bits(parts, queries):
    """A call supplies two masks, indexed by cue, in its current interpretation."""
    x = y = 0
    for j, t in enumerate(queries):
        for segment in parts:
            if segment[0] < t < segment[-1]:
                x |= 1 << j
            if t < segment[0] <= t+4:
                y |= 1 << j
    return x, y


def combine(a, b):
    return a[0] | b[0], a[1] | b[1]


def table(pair, n):
    x, y = pair
    return (n-(x | y).bit_count(), (y & ~x).bit_count(),
            (x & ~y).bit_count(), (x & y).bit_count())


def solve(calls, cues, cut):
    """Collapse equivalent full-block assignments before forming tables."""
    rows = []
    labels = list(cues.values())
    for i, seq in calls.items():
        intact = bits([seq], labels)
        k = cut.get(i)
        divided = bits([seq[:k], seq[k:]], labels) if k else intact
        rows.append((i, intact, divided))
    prefix = [(0, 0)]
    states = {(0, 0)}
    divided = (0, 0)
    for i, a, b in rows:
        prefix.append(combine(prefix[-1], a))
        divided = combine(divided, b)
        states = {combine(old, q) for old in states for q in {a, b}}
    intact = prefix[-1]
    changed = [[] for t in labels]
    suffix = (0, 0)
    for j in reversed(range(len(rows))):
        i, a, b = rows[j]
        if a != b:
            lone = combine(combine(prefix[j], b), suffix)
            diff = (intact[0] ^ lone[0]) | (intact[1] ^ lone[1])
            for h in range(len(labels)):
                if (diff >> h) & 1:
                    changed[h].append(i)
        suffix = combine(suffix, a)

    def flags(state, j):
        return "".join(str((mask >> j) & 1) for mask in state)

    report = [(i, flags(intact, j), flags(divided, j),
               ",".join(map(str, sorted(changed[j]))) or "-") for j, i in enumerate(cues)]
    return report, {table(s, len(labels)) for s in states}


def synthetic():
    # A split of row 2 can change the two labels together.
    a = {2: (0, 1, 3, 4)}
    cut = {2: 2}
    rows, tables = solve(a, {3: 2}, cut)
    assert rows == [(3, "10", "01", "2")]
    assert tables == {(0, 0, 1, 0), (0, 1, 0, 0)}
    # A second series starting at t+4 already supplies Y.
    rows, _ = solve({**a, 5: (6, 7)}, {3: 2}, cut)
    assert rows == [(3, "11", "01", "2")]
    # Two cues cannot choose different boundaries for the same source row.
    _, tables = solve(a, {3: 2, 4: Fraction(5, 2)}, cut)
    assert tables == {(0, 0, 2, 0), (0, 2, 0, 0)}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("R", "D", "B"):
        p.add_argument(key, type=Path)
    args = p.parse_args()
    synthetic()
    r, d, tags = [read(path, pin) for path, pin in zip((args.R, args.D, args.B), PINS)]
    rtimes = {i: series(row) for i, row in r.items()}
    dtimes = {i: series(row) for i, row in d.items()}
    blocks = list(eligible(r, rtimes, bounds(tags)))
    for run in ("100", "20", "rec"):
        paired = match(r, d, rtimes, dtimes, run)
        for i in sorted(paired):
            print(run, "pair", i, *paired[i], sep="\t")
        cut = {i: record[2] for i, record in paired.items()}
        totals = {(0, 0, 0, 0)}
        reports = []
        for calls, cues in blocks:
            rows, local = solve(calls, cues, cut)
            reports.extend(rows)
            totals = {tuple(x+y for x, y in zip(a, b)) for a in totals for b in local}
        for row in sorted(reports):
            print(run, "cue", *row, sep="\t")
        for row in sorted(totals):
            print(run, "table", *row, sep="\t")


if __name__ == "__main__":
    main()
