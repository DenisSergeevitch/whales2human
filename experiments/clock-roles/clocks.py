"""Set of possible emitters, with exact continuous bounded drift."""

from dataclasses import dataclass
from fractions import Fraction as F
from itertools import combinations
from math import lcm

A, B, AMBIGUOUS, EMPTY = 1, -1, 0, 2


@dataclass(frozen=True)
class Model:
    c: int = 1500
    slack: int = 30
    ppm: int = 50
    centre: int = 43200
    bias: F = F(1)


@dataclass(frozen=True)
class Row:
    key: int
    time: int
    lower: int  # a is possible when correction >= lower
    upper: int  # b is possible when correction <= upper


def integer_domain(starts, model):
    """Use an exact common denominator, never a clock grid."""
    constraints = []
    unit = F(model.bias).denominator
    for s in starts:
        radius = (s.b - model.centre) * F(model.ppm, 10**6)
        floor = (s.gap - model.slack) / model.c
        lower, upper = floor - s.delay, -floor - s.delay
        unit = lcm(unit, radius.denominator, lower.denominator, upper.denominator)
        constraints.append((s.key, radius, lower, upper))
    data = [Row(k, int(t * unit), int(lo * unit), int(hi * unit)) for k, t, lo, hi in constraints]
    if len({r.key for r in data}) != len(data):
        raise ValueError("duplicate observation key")
    return data, int(unit * model.bias), unit


def implication_graph(rows, bias):
    """a(i) and b(j) cannot coexist if their one-sided bands are too far apart."""
    successors = []
    mandatory, forbidden = 0, 0
    for i, r in enumerate(rows):
        if r.upper < -bias - abs(r.time):
            mandatory |= 1 << i
        if r.lower > bias + abs(r.time):
            forbidden |= 1 << i
        successors.append(
            sum(
                1 << j
                for j, s in enumerate(rows)
                if i != j and r.lower > s.upper + abs(r.time - s.time)
            )
        )
    return successors, mandatory, forbidden


def reach(graph, seeds, omit=0):
    todo = seen = seeds & ~omit
    while todo:
        i = (todo & -todo).bit_length() - 1
        todo ^= 1 << i
        add = graph[i] & ~(seen | omit)
        todo |= add
        seen |= add
    return seen


def reverse_graph(graph):
    return [sum(1 << i for i, n in enumerate(graph) if n & (1 << j)) for j in range(len(graph))]


def closure(rows, bias, omit=0):
    """The two extremal feasible namings, or no naming."""
    graph, yes, no = implication_graph(rows, bias)
    left = reach(graph, yes, omit)
    right = reach(reverse_graph(graph), no, omit)
    if left & right:
        return None
    all_bits = ((1 << len(rows)) - 1) & ~omit
    return left, all_bits & ~right


def roles(rows, bias):
    pair = closure(rows, bias)
    if pair is None:
        return {r.key: EMPTY for r in rows}
    low, high = pair
    return {
        r.key: (A if low & (1 << i) else B if not high & (1 << i) else AMBIGUOUS)
        for i, r in enumerate(rows)
    }


def query(rows, bias, key, lose_one=False):
    """Allow any one *other* anchor to be absent. The queried link stays."""
    (j,) = [i for i, r in enumerate(rows) if r.key == key]
    edges, yes, no = implication_graph(rows, bias)
    mask = 1 << j
    can_a = can_b = False
    omissions = [0] + ([1 << i for i in range(len(rows)) if i != j] if lose_one else [])
    for omit in omissions:
        can_a |= not bool(reach(edges, yes | mask, omit) & no)
        can_b |= not bool(reach(edges, yes, omit) & (no | mask))
        if can_a and can_b:
            return AMBIGUOUS
    return A if can_a else B if can_b else EMPTY


def envelope(rows, bias, bits):
    """Construct one compatible continuous clock by upper cones from lower bounds."""
    supports = [(0, -bias)] + [(r.time, r.lower) for i, r in enumerate(rows) if bits & (1 << i)]

    def value(x):
        return max(lo - abs(x - t) for t, lo in supports)

    if not -bias <= value(0) <= bias:
        raise ValueError("bias")
    for i, r in enumerate(rows):
        if value(r.time) < r.lower if bits & (1 << i) else value(r.time) > r.upper:
            raise ValueError("impossible roles")
    return [value(r.time) for r in rows]


def union(parts):
    result = []
    for x, y in sorted(parts):
        if x > y:
            continue
        if not result or result[-1][1] < x:
            result.append((x, y))
        elif result[-1][1] < y:
            result[-1] = (result[-1][0], y)
    return result


def scores(rows, bias, reward):
    """All attainable additive scores for ONE clock and ONE set of names.

    Intervals use integer endpoints but include every real between the endpoints.
    The point at time zero imposes the fixed bias even between two observations.
    """
    events = sorted([*rows, Row(None, 0, -bias, bias)], key=lambda r: r.time)
    m = bias + max(abs(r.time) for r in events)
    previous = events[0].time
    states = {(0, 0): [(-m, m)]}
    for r in events:
        step = r.time - previous
        previous = r.time
        if r.key is None:
            actions = [(-bias, bias, (0, 0))]
        else:
            actions = [(r.lower, m, reward(r.key, A)), (-m, r.upper, reward(r.key, B))]
        next_states = {}
        for (n, g), feasible in states.items():
            for x, y in feasible:
                for lo, hi, (count, points) in actions:
                    first, last = max(x - step, lo), min(y + step, hi)
                    if first <= last:
                        next_states.setdefault((n + count, g + points), []).append((first, last))
        states = {key: union(cells) for key, cells in next_states.items()}
    return set(states)


def affine(rows, bias, labels):
    """Bound agreement over all offset and slope choices, including isolated vertices."""
    lines = {(0, -bias), (0, bias)}
    for r in rows:
        lines.update(((r.time, r.lower), (r.time, r.upper)))
    # Point is (offset numerator, slope numerator, common positive denominator).
    corners = {(y - t * s, s, 1) for t, y in lines for s in (-1, 1)}
    for (t, y), (u, z) in combinations(sorted(lines), 2):
        if u != t and abs(z - y) <= u - t:
            corners.add((y * u - t * z, z - y, u - t))
    minima = [len(rows) + 1] * len(labels)
    maxima = [-1] * len(labels)
    can_a, can_b = 0, 0
    for e, s, d in corners:
        if abs(e) > bias * d:
            continue
        a, b = 0, 0
        for i, r in enumerate(rows):
            v = e + s * r.time
            if v >= r.lower * d:
                a |= 1 << i
            if v <= r.upper * d:
                b |= 1 << i
            if not ((a | b) & (1 << i)):
                break
        else:
            can_a |= a
            can_b |= b
            for j, target in enumerate(labels):
                yes, no = target
                minima[j] = min(minima[j], (yes & ~b).bit_count() + (no & ~a).bit_count())
                maxima[j] = max(maxima[j], (yes & a).bit_count() + (no & b).bit_count())
    if not (can_a | can_b):
        return None
    return {
        "agreements": [list(z) for z in zip(minima, maxima)],
        "ambiguous": (can_a & can_b).bit_count(),
        "a_only": (can_a & ~can_b).bit_count(),
        "b_only": (can_b & ~can_a).bit_count(),
    }


def masks(rows, names):
    return tuple(sum(1 << i for i, r in enumerate(rows) if names.get(r.key) == k) for k in (A, B))
