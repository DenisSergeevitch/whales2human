"""Exact packet frontier. Each bit in an integer represents (ones, switches)."""
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction as Q
from itertools import product
from math import lcm

from roster import DELAY, changes, excess


def choices(times, pending, delay):
    """Emit any row that can precede the earliest remaining deadline."""
    first = (pending & -pending).bit_length()-1
    yield first
    pending &= pending-1
    while pending:
        i = (pending & -pending).bit_length()-1
        if times[i]-times[first] >= delay:
            break
        yield i
        pending &= pending-1


def layers(block, delay, cap, limit):
    n = len(block)
    width = n+cap*min(n-1, limit)+1
    # Value at cost k is a pair of integers by final bit. Initial states
    # permit either first bit without a switch.
    current = {(1 << n)-1: [(1, 1)]}
    yield current, width
    for t in range(n-1):
        after = {}
        for pending, rows in current.items():
            first, *later = choices(block.times, pending, delay)
            destinations = []
            for j in (first, *later):
                mask = pending ^ (1 << j)
                if mask not in after:
                    after[mask] = [(0, 0)]*(min(limit, t+1)+1)
                destinations.append(after[mask])
            bit = block.word[first]
            for k, (a, b) in enumerate(rows):
                if not a and not b:
                    continue
                # Append bit 0 or 1. The ones count is the fast coordinate.
                x, y = a | (b << width), (b | (a << width)) << 1
                left, right = destinations[0][k]
                destinations[0][k] = (left, right | y) if bit else (left | x, right)
                if k == limit:
                    continue
                for _ in range(cap):
                    x, y = x | (y << width), (y | (x << width)) << 1
                for dest in destinations:
                    left, right = dest[k+1]
                    dest[k+1] = left | x, right | y
        current = after
        yield current, width


def minimum(mask, width, n):
    """At each switch count choose the reachable number of ones nearest half."""
    center = n//2
    up_to = (1 << (center+1))-1
    row = (1 << width)-1
    center_loss = 2*center*(n-center)
    best = None
    switches = 0
    while mask:
        if best and n*switches-center_loss >= best[0]:
            break
        current = mask & row
        below, above = current & up_to, current & ~up_to
        if below:
            b = below.bit_length()-1
            candidate = n*switches-2*b*(n-b), b, switches
            if best is None or candidate < best:
                best = candidate
        if above:
            b = (above & -above).bit_length()-1
            candidate = n*switches-2*b*(n-b), b, switches
            if best is None or candidate < best:
                best = candidate
        mask >>= width
        switches += 1
    assert best is not None
    return Q(best[0], n), best[1], best[2]


def frontier(block, delay=DELAY, cap=1):
    """For every budget 0,...,n return an attainable lower envelope."""
    n = len(block)
    for final, width in layers(block, delay, cap, n):
        pass
    out = {}
    for pending, rows in final.items():
        assert pending.bit_count() == 1
        j = pending.bit_length()-1
        x = block.word[j]
        for k, (a, b) in enumerate(rows):
            if not a and not b:
                continue
            for y in (0, 1):
                mask = ((b | (a << width)) << 1) if y else (a | (b << width))
                cost = k+int(x != y)
                score, ones, s = minimum(mask, width, n+k*cap)
                candidate = score, j, y, ones, s
                if cost not in out or candidate < out[cost]:
                    out[cost] = candidate
    assert out[0][0] == excess(block.word)
    return out


def reconstruct(block, budget, record, delay, cap):
    """Rebuild one feasible path, independently verify cost, order and score."""
    score, j, last, ones, switches = record
    n = len(block)
    if not budget:
        packets = [(i, (v,)) for i, v in enumerate(block.word)]
    else:
        history = list(layers(block, delay, cap, budget))
        path = []
        mask = 0
        left = budget
        for t in reversed(range(n)):
            before, width = history[t]
            found = False
            for pending, rows in before.items():
                if mask & pending != mask:
                    continue
                i = (mask ^ pending).bit_length()-1
                if t == n-1 and i != j:
                    continue
                if i not in choices(block.times, pending, delay):
                    continue
                must = pending & ((1 << i)-1) != 0
                for charge in range(int(must), min(left, 1)+1):
                    if left-charge >= len(rows):
                        continue
                    length = 1+cap*charge*(t < n-1)
                    for prefix in product(range(2), repeat=length-1):
                        emitted = prefix+(last,)
                        flip = emitted[0] != block.word[i]
                        if (not charge and flip) or (t == n-1 and charge != flip):
                            continue
                        b = ones-sum(emitted)
                        if b < 0:
                            continue
                        for z, bits in enumerate(rows[left-charge]):
                            s = switches-changes((z,)+emitted)
                            if s < 0 or not (bits >> (width*s+b)) & 1:
                                continue
                            path.append((i, emitted))
                            mask, last, ones, switches = pending, z, b, s
                            left -= charge
                            found = True
                            break
                        if found:
                            break
                    if found:
                        break
                if found:
                    break
            assert found
        assert left == ones == switches == 0
        packets = list(reversed(path))
    assert sorted(i for i, _ in packets) == list(range(n))
    assert len(packets[-1][1]) == 1
    data = Counter()
    epsilon = delay
    truth = []
    for pos, (i, seq) in enumerate(packets):
        crossed = [j for j, _ in packets[pos+1:] if j < i]
        for j in crossed:
            epsilon = min(epsilon, delay-block.times[i]+block.times[j])
        assert 1 <= len(seq) <= cap+1
        flags = (int(seq[0] != block.word[i]), int(bool(crossed)), int(len(seq) > 1))
        data.update(wrong=flags[0], overtaking=flags[1], missing=len(seq)-1,
                    affected=int(any(flags)), double=int(sum(flags) == 2),
                    triple=int(sum(flags) == 3))
        truth.extend(seq)
    assert epsilon > 0 or delay == 0
    next_time = None
    for i, seq in reversed(packets):
        t = block.times[i]
        chosen = t if next_time is None else min(t, next_time-epsilon/(n+1))
        assert t-delay <= chosen <= t and (next_time is None or chosen < next_time)
        if len(seq) > 1:
            step = (next_time-chosen)/len(seq)
            assert all(chosen < chosen+j*step < next_time for j in range(1, len(seq)))
        next_time = chosen
    assert data['affected'] == budget and excess(truth) == score
    data.update(switches=changes(truth), length=len(truth))
    return data


@dataclass
class Crossing:
    size: int
    original: Q
    k: int
    before: Q
    score: Q
    costs: list


def allocate(entries):
    """Exact common denominator and backward solution for the first erasure."""
    size = sum(len(p) for p, _ in entries)
    base = sum(opts[0][0] for _, opts in entries)
    den = lcm(*(x[0].denominator for _, opts in entries for x in opts.values()))
    costs = []
    for _, opts in entries:
        steps = []
        lowest = None
        for k in sorted(opts):
            q = opts[k][0]
            if lowest is None or q < lowest:
                steps.append((k, q.numerator*(den//q.denominator)))
                lowest = q
        costs.append(steps)
    limit = min(64, size)
    while True:
        best = [0]+[None]*limit
        history = []
        for options in costs:
            now, where = [None]*(limit+1), [None]*(limit+1)
            for spent, score in options:
                for i in range(spent, limit+1):
                    if best[i-spent] is None:
                        continue
                    v = best[i-spent]+score
                    if now[i] is None or v < now[i]:
                        now[i], where[i] = v, spent
            best = now
            history.append(where)
        k = next((i for i, x in enumerate(best) if x is not None and x <= 0), None)
        if k is not None:
            break
        if limit == size:
            raise ValueError('No erasure')
        limit = min(size, 2*limit)
    assert k > 0
    remaining, picked = k, []
    for row in reversed(history):
        picked.append(row[remaining])
        remaining -= picked[-1]
    assert not remaining
    prior = Q(min(x for x in best[:k] if x is not None), den)
    return Crossing(size, base, k, prior, Q(best[k], den), list(reversed(picked)))
