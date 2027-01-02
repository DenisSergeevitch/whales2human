"""Reconstruct S19A links and solve each slot reassignment by enumeration.

Inputs and clock idea from T-297 (pair_range.py), adapted to S19A only.
No role is used to align tags. No response or return is scored here.
Run from the checkout: python3 -IB experiments/third-entry/crosscheck.py "$D"
"""
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from fractions import Fraction as Q
from hashlib import sha256
from itertools import combinations, permutations, product
from pathlib import Path
import sys

MS = Q(1, 1000)
SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"


@dataclass(frozen=True)
class Mark:
    line: int
    block: tuple
    slot: int
    other: bool
    n: int
    start: Q
    gaps: tuple


def read(root):
    path = root / "S19A" / "dswp-2014-2016-retagged-maor-2025.csv"
    if sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Unexpected S19A table")
    tags = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as src:
        for line, r in enumerate(csv.DictReader(src), 2):
            n = int(r["nClicks"])
            gaps = []
            for j in range(1, min(n, 41)):
                gap = Q(r[f"ICI{j}"].strip() or "0")
                if gap <= 0:
                    break
                gaps.append(gap)
            tags[r["Tag"]].append(Mark(
                line, (r["REC"], int(r["Bout"])), int(r["Whale"]),
                r["Focal"].strip() == "0.0", n, Q(r["TsTo"]), tuple(gaps)))
    return tags


def collisions(tags):
    """Keep first marks and every known prefix, even for incomplete rows."""
    close = defaultdict(list)
    for rows in tags.values():
        clicks = []
        for r in rows:
            t = r.start
            clicks.append((t, r.line))
            for g in r.gaps:
                t += g
                clicks.append((t, r.line))
        clicks.sort()
        for i, (t, a) in enumerate(clicks):
            for k in range(i + 1, len(clicks)):
                u, b = clicks[k]
                if u - t > 2 * MS:
                    break
                if a != b:
                    close[tuple(sorted((a, b)))].append(u - t)
    print("within-tag row pairs at 2 ms, 0.1 ms, exact, two or more at 2 ms",
          len(close), sum(min(v) <= MS / 10 for v in close.values()),
          sum(min(v) == 0 for v in close.values()), sum(len(v) >= 2 for v in close.values()))
    return {i for pair in close for i in pair}


def matches(a, b, tol):
    return (a.n == b.n >= 3 and len(a.gaps) == len(b.gaps) == a.n - 1
            and all(abs(x - y) < tol for x, y in zip(a.gaps, b.gaps)))


def anchor(pairs):
    bins = Counter(round(b.start - a.start) for a, b in pairs).most_common(2)
    if bins and bins[0][1] >= 5 and (len(bins) == 1 or bins[1][1] < bins[0][1]):
        return bins[0][0]
    return None


def window(a, b, offset):
    return abs(b.start - a.start - offset) <= Q(3, 2)


def external_fit(raw, strict, x, y):
    """Drop either focal block. Fit b.start = slope * a.start + intercept."""
    def external(a, b):
        return a.block != x.block and b.block != y.block

    c = anchor([(a, b) for a, b in raw if external(a, b)])
    if c is None:
        return None
    train = [(a.start, b.start) for a, b in strict if external(a, b) and window(a, b, c)]
    n = len(train)
    if n < 5:
        return None
    u = sum(t for t, _ in train) / n
    v = sum(t for _, t in train) / n
    ss = sum((t - u) ** 2 for t, _ in train)
    if not ss:
        return None
    slope = sum((t - u) * (s - v) for t, s in train) / ss
    return abs(y.start - v - slope * (x.start - u)) <= 50 * MS


def loss(edges):
    """Each pair of blocks can have its own one-to-one map, even for slot 1."""
    counts = Counter(edges)
    left = sorted({x for x, _ in counts})
    right = sorted({y for _, y in counts})
    right.extend([None] * max(0, len(left) - len(right)))
    retained = max(sum(counts[x, y] for x, y in zip(left, order))
                   for order in permutations(right, len(left)))
    return len(edges) - retained


def report(name, links, fork):
    blocks = defaultdict(list)
    for a, b in links:
        blocks[a.block, b.block].append((a.slot, b.slot))
    losses = [loss(edges) for edges in blocks.values()]
    print(name, "links blocks inconsistent losses", len(links), len(blocks),
          sum(v > 0 for v in losses), sum(losses))
    if fork:
        print("FORK nonfocal to PINCHY slot 1", sum(a.slot == 1 for a, _ in links))
        for (pin, f), edges in sorted(blocks.items(), key=lambda item: item[0][1][1]):
            slots = Counter(y for x, y in edges if x == 1)
            if len(slots) > 1:
                print("FORK bout, PINCHY bout, FORK slot counts",
                      f[1], pin[1], sorted(slots.items()))


def run(root):
    tags = read(root)
    print("rows incomplete", sum(map(len, tags.values())),
          sum(len(r.gaps) != r.n - 1 for rs in tags.values() for r in rs))
    bad = collisions(tags)
    print("rows near another row", len(bad))
    for t, u in combinations(sorted(tags), 2):
        if t[:-1] != u[:-1]:  # same three-digit day code in this pinned table
            continue
        raw = [(a, b) for a, b in product(tags[t], tags[u]) if matches(a, b, 2 * MS)]
        c = anchor(raw)
        print(t, u, "raw, mode", len(raw), c)
        if c is None:
            continue
        mult = Counter(r.line for pair in raw for r in pair)
        clean = [(a, b) for a, b in raw
                 if all(mult[r.line] == 1 and r.line not in bad for r in (a, b))]
        strict = [(a, b) for a, b in clean if a.n >= 5 and matches(a, b, MS)]
        base = [(a, b) for a, b in raw if window(a, b, c)]
        assert len({r.line for pair in base for r in pair}) == 2 * len(base)
        tested = [(a, b) for a, b in strict if window(a, b, c)]
        checks = [external_fit(raw, strict, a, b) for a, b in tested]
        print("strict external clock passed failed unavailable",
              checks.count(True), checks.count(False), checks.count(None))
        for label, links in [
                ("base", base),
                ("unique", [(a, b) for a, b in clean if window(a, b, c)]),
                ("strict", tested),
                ("external", [p for p, ok in zip(tested, checks) if ok])]:
            report(label, links, False)
            if (t, u) == ("sw090a", "sw090b"):
                report(label + " FORK nonfocal", [(a, b) for a, b in links if b.other], True)


if __name__ == "__main__":
    run(Path(sys.argv[1]))
