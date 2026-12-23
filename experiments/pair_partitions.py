"""Order controls for the returning-partner study. See pair-partitions-plan.md."""
import argparse
import csv
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
from itertools import combinations, groupby
from pathlib import Path
from statistics import mean
from typing import NamedTuple

SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DEV = "sw106a sw114b sw119a sw061b sw078a sw085a sw090a".split()
LATER = "sw091b sw097a sw100b sw103a sw115b sw133b sw134a".split()


class Start(NamedTuple):
    line: int
    role: int
    time: int
    pulse: Decimal | None


def read(path):
    if sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected the pinned S19A table")
    data = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for i, row in enumerate(csv.DictReader(stream), 2):
            key = row["Tag"], row["REC"], row["Bout"]
            if key[0] not in DEV + LATER:
                continue
            lo, mid, hi = sorted(Decimal(row[f"IPI{j}"]) for j in (1, 2, 3))
            good = lo > 0 and hi < 65535 and hi-lo <= Decimal(".10")
            t = round(Decimal(row["TsTo"]) * 1_000_000)
            data[key].append(Start(i, int(row["Whale"]), t, mid if good else None))
    return data


def runs(rows):
    current = []
    ordered = sorted(rows, key=lambda x: x.time)
    for t, same in groupby(ordered, key=lambda x: x.time):
        batch = list(same)
        if len(batch) != 1 or (current and t-current[-1].time > 4_000_000):
            if current:
                yield current
            current = []
        if len(batch) == 1:
            current.append(batch[0])
    if current:
        yield current


def blocks(seq):
    # Closed excursions between visits to the same sender. An immediate
    # repeat of that sender separates chains rather than creating a follower.
    for a in sorted(set(x.role for x in seq)):
        visits = [i for i, x in enumerate(seq) if x.role == a]
        steps = list(zip(visits, visits[1:]))
        for nonempty, subset in groupby(steps, key=lambda pair: pair[1]-pair[0] > 1):
            segment = list(subset)
            if nonempty and len(segment) >= 3:
                followers = [seq[i+1].role for i, _ in segment]
                counts = Counter(followers)
                n = len(followers)
                same = sum(x == y for x, y in zip(followers, followers[1:]))
                expected = Fraction(sum(k*(k-1) for k in counts.values()), n)
                yield (a, seq[segment[0][0]].line, seq[segment[-1][1]].line,
                       len(counts) > 1, n-1, same, expected, tuple(followers))


def fits(word):
    # Keep one representative for each unordered partition of the four roles.
    roles = set(word)
    total = 0
    for mate in roles - {word[0]}:
        pair = {word[0], mate}
        positions = [[i for i, x in enumerate(word) if (x in pair) == side]
                     for side in (True, False)]
        if positions[0][-1] <= positions[1][0]:
            continue
        if all(all(word[i] != word[j] for i, j in zip(v, v[1:])) for v in positions):
            total += 1
    return total


@lru_cache(maxsize=None)
def control(word):
    # Tail extension by a distinct next label counts each word once,
    # even when the same directed edge appears twice.
    counts = Counter(zip(word, word[1:]))

    def orders(prefix):
        if len(prefix) == len(word):
            if prefix[-1] == word[-1]:
                yield prefix
            return
        for edge in counts:
            x, y = edge
            if x == prefix[-1] and counts[edge]:
                counts[edge] -= 1
                yield from orders(prefix+(y,))
                counts[edge] += 1

    values = [fits(candidate) == 1 for candidate in orders(word[:1])]
    return sum(values), len(values)


def pulse_check(window):
    if any(x.pulse is None for x in window):
        return "unstable"
    pairs = list(combinations(window, 2))
    if any(abs(x.pulse-y.pulse) > Decimal(".10") for x, y in pairs if x.role == y.role):
        return "within"
    if any(abs(x.pulse-y.pulse) < Decimal(".25") for x, y in pairs if x.role != y.role):
        return "between"
    return "pass"


def quartets(seq):
    first_free = 0
    for i in range(len(seq)-7):
        window = seq[i:i+8]
        word = tuple(x.role for x in window)
        if sorted(Counter(word).values()) != [2]*4:
            continue
        fresh = i >= first_free
        if fresh:
            first_free = i+8
        yield (tuple(x.line for x in window), word, fits(word),
               control(word), fresh, pulse_check(window))


def diagnostics(chains):
    """Post-score checks. Rows store group, follower sequence and expected hits."""
    varying = [r for r in chains if len(set(r[1])) < len(r[1])]
    print("Mixed excluding all-distinct chains", len(varying), "comparisons",
          sum(len(r[1])-1 for r in varying), "mean pp", block_gain(varying))
    pooled = Counter()
    local = []
    for tag in sorted({key[0] for key, _, _ in chains}):
        same = Counter()
        for key, v, _ in chains:
            if key[0] == tag:
                same.update((b == c, a == c) for a, b, c in zip(v, v[1:], v[2:]))
        pooled.update(same)
        one = same[True, False]+same[True, True]
        two = same[False, True]+same[True, True]
        print("  earlier control", tag, "N", same.total(), "recent / earlier", one, two)
        local.append(Fraction(100*(one-two), same.total()))
    print("  match (recent, earlier)", dict(pooled), "mean pp",
          round(float(mean(local)), 4) if local else "NA")
    keys = sorted({key for key, _, _ in chains})
    losses, effects = [], []
    for key in keys:
        left = [r for r in chains if r[0] != key]
        if len({r[0][0] for r in left}) < len(local):
            losses.append(key)
        else:
            effects.append((block_gain(left), key))
    print("  omit one group", len(keys), "losses", losses,
          "range", (min(effects), max(effects)) if effects else "NA")


def block_gain(chains):
    gains = []
    for tag in {key[0] for key, _, _ in chains}:
        total = excess = 0
        for key, v, expected in chains:
            if key[0] == tag:
                total += len(v)-1
                excess += sum(x == y for x, y in zip(v, v[1:]))-expected
        gains.append(100*excess/total)
    return round(float(mean(gains)), 4) if gains else "NA"


def summary(tags, data, cases):
    gains = {}
    all_windows = []
    mixed_groups = []
    total_blocks = Counter()
    for tag in tags:
        raw = {k: v for k, v in data.items() if k[0] == tag}
        streams, chains = [], []
        for key, v in raw.items():
            for seq in runs(v):
                streams.append(seq)
                for row in blocks(seq):
                    chains.append(row)
                    if row[3]:
                        mixed_groups.append((key, row[7], row[6]))
        windows = [row for s in streams for row in quartets(s)]
        all_windows.extend(windows)
        tied = sum(map(len, raw.values()))-sum(map(len, streams))
        print(tag, "ties removed", tied, "runs", len(streams),
              "eight-start windows", sum(max(0, len(v)-7) for v in streams),
              "quartets", len(windows))
        for mixed in (False, True):
            rows = [r for r in chains if r[3] == mixed]
            n, same, expected = [sum(r[i] for r in rows) for i in (4, 5, 6)]
            total_blocks[mixed, "chains"] += len(rows)
            total_blocks[mixed, "n"] += n
            total_blocks[mixed, "hits"] += same
            total_blocks[mixed, "expected"] += expected
            if n:
                print("  mixed" if mixed else "  fixed", len(rows), "chains",
                      n, "comparisons", same, "hits vs", str(expected), "expected",
                      "gain pp", round(float(100*(same-expected)/n), 4))
                if mixed:
                    gains[tag] = 100*(same-expected)/n
        if cases:
            for row in chains:
                print("  block", tag, *row)
            for row in windows:
                print("  quartet", tag, *row)
    print("Totals", dict(total_blocks))
    diagnostics(mixed_groups)
    if gains:
        print("Equal-day mixed gain pp", round(float(mean(gains.values())), 4))
        if len(gains) > 1:
            print("  without each", {t: round(float((sum(gains.values())-g)/(len(gains)-1)), 4)
                                      for t, g in gains.items()})
    for subset in (all_windows, [w for w in all_windows if w[4]]):
        print("Quartets", len(subset), "fit counts", dict(Counter(w[2] for w in subset)),
              "unique expected", sum(Fraction(*w[3]) for w in subset),
              "fixed by edges", sum(w[3][0] in (0, w[3][1]) for w in subset),
              "pulses", dict(Counter(w[5] for w in subset)),
              "unique and pulses", sum(w[2] == 1 and w[5] == "pass" for w in subset))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("table", type=Path)
    p.add_argument("--cases", action="store_true")
    args = p.parse_args()
    recordings = read(args.table)
    for split in (DEV, LATER):
        print("Development" if split == DEV else "Separate replay")
        summary(split, recordings, args.cases)
