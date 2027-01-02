"""Exact common-template test. A row is a tuple of positions from 0 to 1."""

from fractions import Fraction as F

D = F(1, 200)
WIDTHS = (F(1, 100), F(1, 50), F(1, 20))


def possible_lengths(rows, mode="J"):
    lo, hi = min(map(len, rows)), max(map(len, rows))
    if mode == "N":
        return [hi] if hi == lo else []
    if mode == "E":
        return [hi + 1] if hi == lo else []
    return range(hi, lo + 2)


def offsets(closure):
    """Implications on complementary literals 2i, 2i+1. Return a true set."""
    for j, outgoing in enumerate(closure):
        bit = 1 << j
        for i, row in enumerate(closure):
            if row & bit:
                closure[i] |= outgoing
    true = 0
    for j in range(0, len(closure), 2):
        if true & (3 << j):
            continue
        if closure[j] >> (j + 1) & 1:
            if closure[j + 1] >> j & 1:
                return None
            true |= closure[j + 1]
        else:
            true |= closure[j]
    return true


def template(rows, width, size):
    """Solve for fixed length. None as a literal means always selected."""
    bounds = [[] for _ in range(size)]
    bounds[0].append((F(0), F(0), None))
    end = 1 - (size - 1) * D
    bounds[-1].append((end, end, None))
    closure = []
    starts = []
    for row in rows:
        short = len(row) < size
        starts.append(len(closure) if short else None)
        for i, y in enumerate(row[1:-1], 1):
            base = len(closure)
            if short:
                closure.extend((1 << base, 2 << base))
                if i > 1:  # Offset 1 must persist.
                    closure[base - 1] |= 2 << base
                    closure[base] |= 1 << (base - 2)
            for j in range(i, i + 1 + short):
                z = y - j * D
                bounds[j].append((z - width, z + width, base + j - i if short else None))

    earlier = []
    for at_j in bounds:
        earlier.extend(at_j)
        for _, high, b in at_j:
            for low, _, a in earlier:
                if low <= high:
                    continue
                if a is None and b is None:
                    return None
                if a is None:
                    closure[b] |= 1 << (b ^ 1)
                elif b is None:
                    closure[a] |= 1 << (a ^ 1)
                else:
                    closure[a] |= 1 << (b ^ 1)
                    closure[b] |= 1 << (a ^ 1)
    truth = offsets(closure)
    if truth is None:
        return None
    # Earliest possible shifted coordinates and actual omitted indices.
    q, latest = [], F(0)
    for j, group in enumerate(bounds):
        for low, _, literal in group:
            if literal is None or (truth >> literal) & 1:
                latest = max(latest, low)
        q.append(latest + j * D)
    omitted = []
    for row, base in zip(rows, starts):
        if base is None:
            omitted.append(None)
        else:
            shifted = sum((truth >> i) & 1 for i in range(base + 1, base + 2 * (len(row) - 2), 2))
            omitted.append(len(row) - 1 - shifted)
    assert q[0] == 0 and q[-1] == 1
    assert all(b - a >= D for a, b in zip(q, q[1:]))
    for row, hole in zip(rows, omitted):
        kept = [v for j, v in enumerate(q) if j != hole]
        assert len(kept) == len(row)
        assert all(abs(y - v) <= width for y, v in zip(row, kept))
    return q, omitted


def witness(rows, width, mode="J"):
    for length in possible_lengths(rows, mode):
        path = template(rows, width, length)
        if path is not None:
            return path
    return None


def edge(longer, shorter, width):
    """Feasible span interval if the last click of the shorter row is lost."""
    n = len(shorter)
    assert len(longer) == n + 1
    left, right = (n - 1) * D, 1 - D
    # At coordinate j each bound is a constant plus c times a slope.
    earlier = []
    for j, y in enumerate(longer):
        radius = width if 0 < j < n else 0
        lower = [(y - radius - j * D, 0)]
        upper = [(y + radius - j * D, 0)]
        if j < n:
            radius = width if 0 < j < n - 1 else 0
            lower.append((-j * D, shorter[j] - radius))
            upper.append((-j * D, shorter[j] + radius))
        earlier.extend(lower)
        for v, b in upper:
            for u, a in earlier:
                if a > b:
                    right = min(right, (v - u) / (a - b))
                elif a < b:
                    left = max(left, (v - u) / (a - b))
                elif u > v:
                    return None
        if left > right:
            return None
    return left, right


def mirror(row):
    return tuple(1 - y for y in reversed(row))


def partition(block, feasible):
    """End indices (exclusive) for a minimum segmentation."""
    cuts = []
    start = 0
    for j in range(1, len(block)):
        if not feasible(block[start:j + 1]):
            cuts.append(j)
            start = j
    return cuts


def count(block, width):
    """One block. Record nested minima and one-click ablations."""
    pairs = {}

    def pair(a, b):
        if (a, b) not in pairs:
            pairs[a, b] = witness((a, b), width) is not None
        return pairs[a, b]

    def cuts(xs, mode):
        if mode == "P":
            # All older pairs have already passed.
            return partition(xs, lambda ys: all(pair(y, ys[-1]) for y in ys[:-1]))
        return partition(xs, lambda ys: witness(ys, width, mode) is not None)

    stats = {}
    for mode in "PJNE":
        stats[mode] = len(cuts(block, mode))
        assert stats[mode] == len(cuts(block[::-1], mode))
    stats.update(B=0, jumps=0, interior_fail=0, all_fail=0)
    for a, b in zip(block, block[1:]):
        fits = pair(a, b)
        stats["B"] += not fits
        if abs(len(a) - len(b)) == 1:
            stats["jumps"] += 1
            if not fits:
                stats["interior_fail"] += 1
                y, x = sorted((a, b), key=len)
                stats["all_fail"] += (edge(x, y, width) is None and
                                      edge(mirror(x), mirror(y), width) is None)
    assert stats["B"] <= stats["P"] <= stats["J"] <= min(stats["N"], stats["E"])
    return stats
