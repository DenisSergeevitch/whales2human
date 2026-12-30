"""T-5016. Construct the examples and recover the designs from scratch."""
from collections import Counter
from csv import DictReader
from fractions import Fraction as F
from functools import cache, lru_cache
from io import StringIO
from itertools import combinations, pairwise
from math import lcm
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from proof import check, SPLIT, S01

MAX = (1 << 32) - 1
ORIGINAL = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
REGISTER = "16a38e8f5d8e0ef949f0e34f414115845ad055e6be3b91fde8ac12c2fe9fea21"
MARCH = "sw061b"


def read(tags, path, pin):
    raw = list(DictReader(StringIO(check(path, pin))))
    chunks, windows, sizes = [], [], []
    for tag in tags:
        seq = sorted((F(r["TsTo"]), r["REC"], r["Focal"]) for r in raw if r["Tag"] == tag)
        count = Counter(t for t, _, _ in seq)
        prev, n = None, 0
        for t, rec, v in seq:
            if tag == "sw106a" and t >= 30625:
                break
            if count[t] > 1 or not v or F(v) not in (0, 1):
                prev = None
                continue
            if prev is None or prev[1] != rec or t-prev[0] > 20:
                chunks.append((tag, [""]))
            elif t-prev[0] > 10:
                chunks[-1][1].append("")
                if tag == MARCH:
                    windows.append((t-10, prev[0]+10))
            chunks[-1][1][-1] += str(int(F(v)))
            n += 1
            prev = (t, rec)
        sizes.append(n)
    assert len(windows) == 32
    print("starts", sum(sizes), "by date", *sizes)
    return [(tag, tuple(blocks)) for tag, blocks in chunks], windows


def segment(parts, unit, cap):
    """All gaps between parts are joined. Use imbalance = ones minus zeros."""
    s = "".join(parts)
    changes = sum(x != y for x, y in pairwise(s))
    joins = [(x[-1], y[0]) for x, y in pairwise(parts)]
    optional = [p for a in parts for p in pairwise(a)]
    diff = 2*s.count("1") - len(s)
    lo = diff + sum(-1 if "0" in p else 1 for p in joins)
    hi = diff + sum(1 if "1" in p else -1 for p in joins)
    minus = sum("0" in p for p in optional)
    plus = sum("1" in p for p in optional)
    for k in range(min(cap-len(joins), len(optional))+1):
        n = len(s) + len(joins) + k
        a = lo + k - 2*min(k, minus)
        b = hi - k + 2*min(k, plus)
        e = max(a, -b, n % 2)
        assert a <= b and (n-e) % 2 == 0 and unit % n == 0
        h = changes*unit - ((n*n-e*e)//2)*(unit//n)
        yield len(joins)+k, h << 32


def envelope(options):
    # At most a budget. A cheaper option with at most this score suffices.
    v = {}
    for k, h in options:
        if k not in v or h < v[k]:
            v[k] = h
    row = []
    for k in sorted(v):
        if not row or v[k] < row[-1][1]:
            row.append((k, v[k]))
    return row


def combine(a, b, cap):
    # Low 32 bits hold the selected March ranks. Disjoint parts cannot carry.
    return envelope((i+j, x+y) for i, x in a for j, y in b if i+j <= cap)


def local(blocks, unit, cap, offset):
    """For each availability mask, form the best local insertion curve."""
    b = len(blocks)-1
    assert b <= 6
    rows = []
    for joined in range(1 << b):
        start = 0
        row = [(0, 0 if offset is None else joined << offset)]
        for i in range(b+1):
            if joined >> i & 1:
                continue
            costs = list(segment(blocks[start:i+1], unit, cap))
            row = combine(row, costs, cap)
            start = i+1
        rows.append(row)
    if offset is None:
        return envelope(item for row in rows for item in row)
    for j in range(b):
        for m in range(1 << b):
            if m >> j & 1:
                rows[m] = envelope(rows[m] + rows[m ^ (1 << j)])
    return ((1 << b)-1) << offset, lambda avail: rows[avail >> offset]


def group(a, b, cap):
    A, left = a
    B, right = b

    @lru_cache(maxsize=64)
    def get(available):
        return combine(left(A & available), right(B & available), cap)
    return A | B, get


def oracle(chunks, cap):
    n = max(sum(map(len, blocks)) for _, blocks in chunks)
    unit = lcm(*range(1, 2*n))
    base, parts, offset = [(0, 0)], [], 0
    for tag, z in chunks:
        if tag == MARCH and len(z)>1:
            parts.append(local(z, unit, cap, offset))
            offset += len(z)-1
        else:
            base = combine(base, local(z, unit, cap, None), cap)
    assert offset == 32
    fixed = [min(x for i, x in base if i <= j) for j in range(cap+1)]
    while len(parts) > 1:
        parts.append(group(parts.pop(0), parts.pop(0), cap))
    universe, variable = parts[0]
    assert universe == MAX

    @cache
    def get(available):
        val = min(x + fixed[cap-i] for i, x in variable(available))
        return F(val >> 32, unit), val & MAX
    return get

def bits(mask):
    while mask:
        b = mask & -mask
        yield b
        mask -= b


def ranks(mask):
    return tuple(i.bit_length() for i in bits(mask))


def search(W, probes):
    # First four objectives were planned. The six-window compromise came later.
    targets = [(1, False, 32), (1, True, 32), (2, False, 32),
               (2, True, 32), (1, True, 6)]
    supports = []

    @cache
    def cost(mask, duration):
        t = sum(W[i.bit_length()-1][1]-W[i.bit_length()-1][0] for i in bits(mask))
        n = mask.bit_count()
        return (t, n, ranks(mask)) if duration else (n, t, ranks(mask))

    def cheapest(hits, duration, cap):
        order = sorted(supports, key=lambda m: (m.bit_count(), m))
        winner = None
        seen = set()

        def visit(mask):
            nonlocal winner
            if mask in seen or mask.bit_count() > cap:
                return
            if winner is not None and cost(mask, duration) >= cost(winner, duration):
                return
            seen.add(mask)
            for example in order:
                need = hits - (mask & example).bit_count()
                if need > 0:
                    for extra in combinations(bits(example & ~mask), need):
                        visit(mask | sum(extra))
                    return
            winner = mask
        visit(0)
        return winner

    def violation(checks, hits):
        losses = list(bits(checks)) if hits == 2 and checks else [0]
        for probe in probes:
            for lost in losses:
                value, example = probe((MAX ^ checks) | lost)
                if value <= 0:
                    # Keep only actual March bridges, then try deleting each.
                    for b in bits(example):
                        if example & b:
                            h, smaller = probe(example ^ b)
                            if h <= 0:
                                example = smaller
                    assert example and example not in supports
                    return example

    winners = []
    for target in targets:
        while True:
            m = cheapest(*target)
            example = violation(m, target[0])
            if example is None:
                winners.append(m)
                break
            supports.append(example)
        n, t, rr = cost(m, False)
        print("losses", target[0]-1, "size", n, "seconds", f"{float(t):.4f}", "ranks", *rr)
        for q in probes:
            h, loss = min((q((MAX ^ m) | b)[0], ranks(b))
                          for b in (bits(m) if target[0] == 2 else [0]))
            print("worst H", f"{float(h):.9f}", "lost", *loss)
    print("examples generated", len(supports))
    for edge in supports.copy():
        supports.remove(edge)
        if any(cheapest(*t) != m for t, m in zip(targets, winners)):
            supports.append(edge)
    return sorted(map(ranks, supports), key=lambda s: (len(s), s))


def main(original, register, split, s01, *options):
    rows = DictReader(StringIO(check(register, REGISTER)))
    tags = []
    for row in sorted(rows, key=lambda d: d["date"]):
        views = [v[5:] for v in row["views"].split() if v.startswith("S19A:")]
        if views:
            tags.append("sw" + views[0])
    assert len(set(tags)) == len(tags) == 14 and tags[3] == MARCH
    first, W = read(tags, original, ORIGINAL)
    second, W2 = read(tags, split, SPLIT)
    alt, W3 = read(tags, s01, S01)
    assert W == W2 == W3 and second == alt
    cert = search(W, [oracle(first, 306), oracle(second, 303)])
    stored = [tuple(map(int, x.split())) for x in (HERE/"supports.txt").read_text().splitlines()]
    assert cert == stored
    print("examples kept", len(cert), "identical to supports.txt")
    if options == ("--windows",):
        print("Private replay only. Rank and exact start limits, seconds on sw061b")
        for i, (a, b) in enumerate(W, 1):
            print(i, a, b)
    elif options:
        raise ValueError("unexpected arguments")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    main(*sys.argv[1:])
