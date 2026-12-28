"""Partition a file's Boolean choices into boxes with constant observations.

A leaf covers all masks on | subset(free). A zero peak bit means mandatory.
A roster is sorted by centre, independent of the order of disjoint wins.
"""
from collections import defaultdict
from typing import NamedTuple

from release import UNIT


class Leaf(NamedTuple):
    on: int
    free: int
    roster: tuple


def difference(word):
    return (word >> 12).bit_count() - (word & 4095).bit_count()


def score(roster, splits):
    before = sum((w & 4095).bit_count() for _, row in roster for w in row)
    after = sum((w >> 12).bit_count() for _, row in roster for w in row)
    return len(splits) * len(roster), after - before


def distance(a, b):
    return abs((a - b + 180) % 360 - 180)


def bands(f):
    members = defaultdict(list)
    for t, z, bit in zip(f.times.tolist(), f.angles.tolist(), f.bits()):
        base, frac = divmod(z, UNIT)
        # Strictly inside the cone. Exactly integral angles hit 11 centres.
        for c in range(base - 5, base + 6 + bool(frac)):
            members[(c + 180) % 360 - 180].append((t, bit))
    return {c: v for c, v in members.items() if len(v) >= 30}


def assess(peaks, on, free, splits):
    """Give one split bit, or prove gap status and all scored bins fixed."""
    previous, gaps, floating = None, 0, 0
    known, possible = defaultdict(int), defaultdict(int)
    for t, bit in peaks:
        if not bit or bit & on:
            gaps += int(previous is not None and 0.25 < t - previous < 1.6)
            previous = t
            known[int(t / 5)] += 1
        elif bit & free:
            floating |= bit
            possible[int(t / 5)] |= bit

    # Each insertion can remove at most one qualifying gap and add two.
    m = floating.bit_count()
    if gaps + 2 * m < 20:
        return 0, None
    if gaps - m < 20:
        assert floating
        return floating, None
    words = []
    for i in splits:
        word = 0
        for j in range(i - 12, i + 12):
            if known[j] >= 2:
                word |= 1 << (j - i + 12)
            elif known[j] + possible[j].bit_count() >= 2:
                return possible[j], None
        words.append(word)
    return 0, tuple(words)


def partition(f):
    members = bands(f)
    fixed = {c: sum(not b for _, b in v) for c, v in members.items()}
    bits = {c: sum(b for _, b in v) for c, v in members.items()}
    neighbours = {c: {k for k in members if distance(c, k) < 13} for c in members}

    def inspect(on, free):
        low = {c: fixed[c] + (on & bits[c]).bit_count() for c in members}
        live = {c for c in members if low[c] + (free & bits[c]).bit_count() >= 30}
        accepted = []
        while live:
            c = max(live, key=lambda j: (low[j], -j))
            if low[c] < 30:
                return bits[c] & free, None
            # A higher-count distant centre cannot suppress c. For each
            # neighbour maximize its lead by adding ONLY its exclusive peaks.
            # If none can outrank c, c must win eventually, so remove it now.
            for j in sorted(live & neighbours[c]):
                extra = free & bits[j] & ~bits[c]
                if (low[j] + extra.bit_count(), -j) > (low[c], -c):
                    return extra, None
            undecided, row = assess(members[c], on, free, f.splits)
            if undecided:
                return undecided, None
            if row is not None:
                accepted.append((c, row))
            live -= neighbours[c]        # suppress even on gap failure
        return 0, tuple(sorted(accepted))

    def visit(on, free):
        change, roster = inspect(on, free)
        if roster is not None:
            yield Leaf(on, free, roster)
            return
        bit = change & -change
        assert bit and bit & free
        yield from visit(on, free ^ bit)
        yield from visit(on | bit, free ^ bit)

    return visit(0, f.full)
